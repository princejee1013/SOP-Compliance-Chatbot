"""
Utility functions for SOP document processing with ChromaDB vector store.
Configured for Azure OpenAI embeddings and local ChromaDB.
Includes intelligent caching for incremental PDF loading.
"""

import os
import hashlib
from typing import List, Optional, Dict, Any
from pathlib import Path

# LangChain imports
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain_core.documents import Document
from langchain_chroma import Chroma

from .config import Config
from .embedding_cache import EmbeddingCache
from .logger import get_logger
from .custom_embeddings import SentenceTransformerEmbeddings

logger = get_logger(__name__)

class DocumentProcessor:
    """
    Handles document loading, chunking, and ChromaDB vector store management.
    Uses Sentence Transformer embeddings and local ChromaDB.
    Includes smart caching to avoid re-embedding existing PDFs.
    """
    
    def __init__(self):
        self.config = Config
        
        # Lazy initialize embeddings (only when needed)
        self._embeddings = None
        
        # Ensure ChromaDB persist directory exists
        os.makedirs(Config.CHROMA_PERSIST_DIR, exist_ok=True)
        
        # Initialize embedding cache
        self.cache = EmbeddingCache()
        
        # Suppress print statements for faster startup
        # print(f"✅ ChromaDB initialized at: {Config.CHROMA_PERSIST_DIR}")
        # print(f"✅ Embedding cache initialized")
    
    @property
    def embeddings(self):
        """Lazy-load embeddings model only when needed."""
        if self._embeddings is None:
            self._embeddings = SentenceTransformerEmbeddings()
        return self._embeddings
    
    @staticmethod
    def _normalize_text(text: str, max_chars: int = 2000) -> str:
        """
        Normalize text for content deduplication.
        
        Args:
            text: Text to normalize
            max_chars: Maximum number of characters to consider
            
        Returns:
            Normalized text (lowercase, stripped, truncated)
        """
        return text.lower().strip()[:max_chars]
        
    def load_pdf_documents(self, directory: str = None) -> List[Document]:
        """
        Load all PDF files from a directory with rich metadata.
        
        Args:
            directory: Path to directory containing PDFs. Defaults to Config.DOCS_DIR
            
        Returns:
            List of Document objects with page content and metadata
        """
        if directory is None:
            directory = Config.DOCS_DIR
            
        # Ensure directory exists
        os.makedirs(directory, exist_ok=True)
        
        # Check if there are any PDFs
        pdf_files = list(Path(directory).glob("*.pdf"))
        if not pdf_files:
            print(f"⚠️  No PDF files found in {directory}")
            return []
        
        logger.info(f"Loading {len(pdf_files)} PDF file(s) from {directory}...")
        
        documents = []
        for pdf_path in pdf_files:
            try:
                loader = PyPDFLoader(str(pdf_path))
                pdf_docs = loader.load()
                
                # Enhance metadata
                for doc in pdf_docs:
                    doc.metadata['file_name'] = pdf_path.name
                    doc.metadata['file_path'] = str(pdf_path)
                    # page is already in metadata from PyPDFLoader
                    
                documents.extend(pdf_docs)
                logger.debug(f"Loaded {pdf_path.name}: {len(pdf_docs)} pages")
                
            except Exception as e:
                logger.error(f"Error loading {pdf_path.name}: {e}")
        
        logger.info(f"Successfully loaded {len(documents)} pages total from {len(pdf_files)} PDFs")
        return documents
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into smaller chunks for better retrieval.
        
        Args:
            documents: List of Document objects
            
        Returns:
            List of chunked Document objects
        """
        logger.info(f"Splitting {len(documents)} documents into chunks...")
        
        # Use fixed chunk_size=600 and chunk_overlap=120 for robust page-preserving chunking
        # Empty string separator removed to avoid over-splitting on whitespace
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=600,
            chunk_overlap=120,
            length_function=len,
            separators=["\n\n", "\n", ". ", " "]
        )
        
        chunks = text_splitter.split_documents(documents)
        
        # Add chunk metadata with page-preserving chunk IDs and ensure all content is valid
        valid_chunks = []
        # Track chunk indices per (file_name, page) combination
        chunk_indices = {}
        # Running counter to avoid recalculating content length for average
        total_length = 0
        
        for chunk in chunks:
            # Ensure page_content is a non-empty string
            if isinstance(chunk.page_content, str) and chunk.page_content.strip():
                # Extract file_name from metadata
                file_name = chunk.metadata.get('file_name', 'unknown')
                
                # Check if page key exists; use sentinel value if missing
                # This clearly distinguishes chunks from non-PDF or page-less documents
                if 'page' in chunk.metadata:
                    page = chunk.metadata.get('page')
                else:
                    # Non-PDF or missing-page documents are marked with -1 sentinel
                    # This indicates the source document did not have explicit page information
                    page = -1
                
                # Create key for tracking chunk indices per page
                key = (file_name, page)
                
                # Get and increment chunk index for this (file_name, page) pair
                chunk_idx = chunk_indices.get(key, 0)
                chunk_indices[key] = chunk_idx + 1
                
                # Generate descriptive chunk_id in format: "{file_name}::p{page}::c{chunk_idx}"
                # This preserves page information for easier reference and debugging
                # Note: page numbers are 0-indexed as provided by PyPDFLoader
                # Sentinel value -1 indicates non-PDF or page-less document sources
                chunk.metadata['chunk_id'] = f"{file_name}::p{page}::c{chunk_idx}"
                
                # Compute content length once and use it for both metadata and total
                content_len = len(chunk.page_content)
                chunk.metadata['chunk_size'] = str(content_len)
                total_length += content_len
                
                valid_chunks.append(chunk)
        
        # Use pre-computed total_length instead of recalculating with generator expression
        avg_length = total_length // max(len(valid_chunks), 1)
        logger.info(f"Successfully created {len(valid_chunks)} chunks (avg {avg_length} chars per chunk)")
        return valid_chunks
    
    
    def create_vector_store(
        self, 
        chunks: List[Document],
        force_recreate: bool = False
    ) -> Chroma:
        """
        Create ChromaDB vector store from document chunks with content deduplication.
        
        Args:
            chunks: List of document chunks
            force_recreate: If True, recreate the collection
            
        Returns:
            Chroma vector store instance
        """
        logger.info(f"Creating ChromaDB vector store with {len(chunks)} chunks...")
        
        # If force_recreate, delete existing collection
        if force_recreate:
            import shutil
            chroma_path = Path(Config.CHROMA_PERSIST_DIR) / Config.CHROMA_COLLECTION_NAME
            if chroma_path.exists():
                logger.info(f"Deleting existing ChromaDB collection...")
                shutil.rmtree(chroma_path)
        
        try:
            # Diagnostic: Inspect first chunk before processing
            if chunks:
                logger.debug(f"First chunk content type: {type(chunks[0].page_content)}")
                logger.debug(f"First chunk content length: {len(chunks[0].page_content) if chunks[0].page_content else 0}")
                logger.debug(f"First chunk metadata keys: {list(chunks[0].metadata.keys())}")
                
                for k, v in list(chunks[0].metadata.items())[:3]:
                    logger.debug(f"  Metadata [{k}]: type={type(v).__name__}, value_len={len(str(v))}")
            
            # Clean and validate all chunks
            valid_chunks = []
            for i, chunk in enumerate(chunks):
                # Ensure page_content is string and not empty
                if not chunk.page_content or not str(chunk.page_content).strip():
                    logger.warning(f"Skipping empty chunk {i}")
                    continue
                
                # Clean page content: remove non-ASCII characters
                chunk.page_content = str(chunk.page_content).strip()
                chunk.page_content = chunk.page_content.encode('ascii', 'ignore').decode('ascii').strip()
                
                if not chunk.page_content:
                    logger.warning(f"Skipping chunk {i} with empty content after ASCII cleaning")
                    continue
                
                # Convert all metadata values to safe ASCII strings ONLY
                # Remove ALL metadata with special characters to be safe
                cleaned_metadata = {}
                safe_keys = {'file_name', 'file_path', 'page', 'page_label', 'chunk_id', 'chunk_size'}
                
                for k, v in chunk.metadata.items():
                    # Only include safe keys
                    if k not in safe_keys:
                        continue
                    # Skip None values
                    if v is None:
                        continue
                    # Convert to string
                    v_str = str(v)
                    # Replace backslashes (Windows paths) with forward slashes
                    v_str = v_str.replace('\\', '/')
                    # Remove non-ASCII characters (®, ™, ©, etc.)
                    v_str = v_str.encode('ascii', 'ignore').decode('ascii')
                    # Skip if empty after cleaning
                    if v_str and len(v_str) < 500:  # Skip extremely long metadata
                        cleaned_metadata[k] = v_str
                
                chunk.metadata = cleaned_metadata
                valid_chunks.append(chunk)
            
            logger.info(f"Valid chunks after cleaning: {len(valid_chunks)}/{len(chunks)}")
            
            # Content-based deduplication using SHA256 hashing
            seen_hashes = set()
            unique_chunks = []
            
            for chunk in valid_chunks:
                # Normalize chunk content for hashing (lowercase, stripped, first 2000 chars)
                normalized_text = self._normalize_text(chunk.page_content, 2000)
                # Compute SHA256 hash of normalized text
                content_hash = hashlib.sha256(normalized_text.encode('utf-8')).hexdigest()
                
                # Only add chunk if we haven't seen this content hash before
                if content_hash not in seen_hashes:
                    seen_hashes.add(content_hash)
                    unique_chunks.append(chunk)
            
            duplicates_removed = len(valid_chunks) - len(unique_chunks)
            logger.info(f"Unique chunks after deduplication: {len(unique_chunks)}/{len(valid_chunks)} (removed {duplicates_removed} duplicates)")
            
            if not unique_chunks:
                raise ValueError("No unique chunks to embed!")
            
            # Create or update ChromaDB collection
            logger.info(f"Embedding {len(unique_chunks)} unique chunks into vector store...")
            
            # Debug: show first chunk content that will be embedded
            if unique_chunks:
                first_content = unique_chunks[0].page_content[:100].replace('\n', ' ')
                logger.debug(f"Sample chunk content: {first_content}...")
            
            try:
                vector_store = Chroma.from_documents(
                    documents=unique_chunks,
                    embedding=self.embeddings,
                    collection_name=Config.CHROMA_COLLECTION_NAME,
                    persist_directory=Config.CHROMA_PERSIST_DIR
                )
            except Exception as embed_error:
                logger.error(f"Embedding failed: {type(embed_error).__name__}: {str(embed_error)}")
                # Log first chunk that failed
                if unique_chunks:
                    logger.error(f"First chunk metadata: {unique_chunks[0].metadata}")
                    logger.error(f"First chunk content type: {type(unique_chunks[0].page_content)}")
                    logger.error(f"First chunk content length: {len(unique_chunks[0].page_content)}")
                raise
            
            logger.info(f"Vector store created successfully!")
            logger.info(f"Successfully persisted {len(unique_chunks)} vectors to ChromaDB")
            
            return vector_store
            
        except Exception as e:
            logger.error(f"Failed to create vector store: {e}", exc_info=True)
            raise
    
    
    def load_vector_store(self) -> Optional[Chroma]:
        """
        Load existing ChromaDB vector store.
        
        Returns:
            Chroma vector store instance or None if collection doesn't exist
        """
        collection_name = Config.CHROMA_COLLECTION_NAME
        persist_dir = Config.CHROMA_PERSIST_DIR
        
        try:
            # Check if persist directory exists
            if not Path(persist_dir).exists():
                print(f"⚠️  ChromaDB directory does not exist at {persist_dir}")
                return None
            
            print(f"📂 Loading vector store from ChromaDB: {collection_name}")
            
            # Load existing collection
            vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=self.embeddings,
                persist_directory=persist_dir
            )
            
            try:
                # Get collection count
                collection_count = vector_store._collection.count()
                
                if collection_count == 0:
                    print(f"⚠️  Collection '{collection_name}' is empty or doesn't exist")
                    return None
                
                print(f"✅ Vector store loaded successfully!")
                print(f"   📊 {collection_count} vectors in collection")
                
                return vector_store
            except Exception as collection_error:
                print(f"⚠️  Collection '{collection_name}' does not exist: {collection_error}")
                return None
            
        except Exception as e:
            print(f"❌ Error loading vector store: {e}")
            return None
    
    
    @staticmethod
    def search_similar_documents(
        vector_store: Optional[Chroma],
        query: str,
        k: int = 5,
        fetch_k: int = 20
    ) -> List[Document]:
        """
        Search for similar documents using Maximal Marginal Relevance (MMR) algorithm.
        Falls back to similarity search if MMR is not available.
        
        MMR balances relevance (similarity to query) and diversity (distance from already-selected docs)
        to avoid returning highly similar/redundant chunks.
        
        Args:
            vector_store: ChromaDB vector store instance
            query: Search query string
            k: Number of results to return
            fetch_k: Number of candidates to fetch before re-ranking (should be > k)
            
        Returns:
            List of distinct Document objects ranked by MMR score
        """
        if vector_store is None:
            logger.warning("Vector store is None, returning empty results")
            return []
        
        try:
            # Try to use MMR (Maximal Marginal Relevance) for diverse results
            # MMR avoids returning duplicate/similar chunks from same page
            logger.debug(f"Searching with MMR: query='{query[:50]}...', k={k}, fetch_k={fetch_k}")
            documents = vector_store.max_marginal_relevance_search(
                query,
                k=k,
                fetch_k=fetch_k
            )
            logger.debug(f"MMR search returned {len(documents)} documents")
            return documents
            
        except (AttributeError, NotImplementedError) as e:
            # Fallback to standard similarity search if MMR not available
            logger.debug(f"MMR not available ({type(e).__name__}), falling back to similarity search")
            try:
                documents = vector_store.similarity_search(query, k=k)
                logger.debug(f"Similarity search returned {len(documents)} documents")
                return documents
            except Exception as fallback_error:
                logger.error(f"Both MMR and similarity search failed: {fallback_error}")
                return []
        
        except Exception as e:
            logger.error(f"Unexpected error during search: {type(e).__name__}: {e}")
            return []
    
    def process_documents_incremental(
        self,
        directory: str = None,
        force_recreate: bool = False
    ) -> Chroma:
        """
        Smart incremental processing: Only process new/changed PDFs.
        Uses embedding cache to avoid re-processing existing files.
        
        Args:
            directory: Directory containing PDFs
            force_recreate: If True, ignore cache and reprocess everything
            
        Returns:
            Chroma vector store instance
        """
        print("=" * 70)
        print("🚀 Starting INCREMENTAL Document Processing Pipeline")
        print("=" * 70)
        
        if directory is None:
            directory = Config.DOCS_DIR
        
        pdf_dir = Path(directory)
        
        # Get cache statistics
        cache_stats = self.cache.get_cache_stats()
        print(f"\n📊 Cache Status:")
        print(f"   Cached files: {cache_stats['total_files']}")
        print(f"   Cached chunks: {cache_stats['total_chunks']}")
        print(f"   Cache size: {cache_stats['cache_size_mb']:.2f} MB")
        
        if force_recreate:
            print(f"\n⚠️  Force recreate mode: Clearing cache...")
            self.cache.clear_cache()
        
        # Separate new and existing files
        new_files, existing_files = self.cache.get_new_and_existing_files(pdf_dir)
        
        print(f"\n📁 PDF Analysis:")
        print(f"   New/Changed PDFs: {len(new_files)}")
        print(f"   Already Cached PDFs: {len(existing_files)}")
        
        all_chunks = []
        
        # Load cached chunks for existing files
        if existing_files and not force_recreate:
            print(f"\n📦 Loading {len(existing_files)} cached PDF(s)...")
            for pdf_path in existing_files:
                cached_chunks = self.cache.get_cached_chunks(pdf_path)
                if cached_chunks:
                    all_chunks.extend(cached_chunks)
                else:
                    # Cache miss, add to new_files
                    print(f"   ⚠️  Cache miss for {pdf_path.name}, will reprocess")
                    new_files.append(pdf_path)
        
        # Process new files
        if new_files:
            print(f"\n🆕 Processing {len(new_files)} new/changed PDF(s)...")
            
            for pdf_path in new_files:
                print(f"\n   Processing: {pdf_path.name}")
                
                # Load single PDF
                try:
                    loader = PyPDFLoader(str(pdf_path))
                    pdf_docs = loader.load()
                    
                    # Enhance metadata
                    for doc in pdf_docs:
                        doc.metadata['file_name'] = pdf_path.name
                        doc.metadata['file_path'] = str(pdf_path)
                    
                    # Split into chunks
                    pdf_chunks = self.split_documents(pdf_docs)
                    
                    # Cache the chunks
                    self.cache.cache_chunks(pdf_path, pdf_chunks)
                    
                    # Add to all chunks
                    all_chunks.extend(pdf_chunks)
                    
                    print(f"   ✅ {pdf_path.name}: {len(pdf_docs)} pages → {len(pdf_chunks)} chunks")
                    
                except Exception as e:
                    print(f"   ❌ Error processing {pdf_path.name}: {e}")
        else:
            print(f"\n✅ No new PDFs to process! All files are cached.")
        
        if not all_chunks:
            raise ValueError("No chunks to process!")
        
        print(f"\n📊 Total chunks to embed: {len(all_chunks)}")
        print(f"   From cache: {len(all_chunks) - sum(len(self.split_documents(PyPDFLoader(str(f)).load())) for f in new_files) if new_files else len(all_chunks)}")
        print(f"   Newly processed: {sum(len(self.cache.get_cached_chunks(f) or []) for f in new_files) if new_files else 0}")
        
        # Create/update vector store
        print(f"\n🔮 Updating ChromaDB vector store...")
        vector_store = self.create_vector_store(all_chunks, force_recreate=force_recreate)
        
        print("=" * 70)
        print("✅ INCREMENTAL Processing Complete!")
        print("=" * 70)
        
        # Show final cache stats
        final_stats = self.cache.get_cache_stats()
        print(f"\n📊 Final Cache Status:")
        print(f"   Total files cached: {final_stats['total_files']}")
        print(f"   Total chunks cached: {final_stats['total_chunks']}")
        print(f"   Cache size: {final_stats['cache_size_mb']:.2f} MB")
        
        return vector_store
    
    def process_documents_pipeline(
        self,
        directory: str = None,
        force_recreate: bool = False
    ) -> Chroma:
        """
        Complete pipeline: Load PDFs → Split → Create Vector Store
        
        Args:
            directory: Directory containing PDFs
            force_recreate: If True, recreate the collection
            
        Returns:
            Chroma vector store instance
        """
        print("=" * 60)
        print("🚀 Starting Document Processing Pipeline")
        print("=" * 60)
        
        # Step 1: Load documents
        documents = self.load_pdf_documents(directory)
        
        if not documents:
            raise ValueError("No documents loaded! Add PDF files to the directory.")
        
        # Step 2: Split into chunks
        chunks = self.split_documents(documents)
        
        # Step 3: Create vector store
        vector_store = self.create_vector_store(chunks, force_recreate=force_recreate)
        
        print("=" * 60)
        print("✅ Pipeline Complete!")
        print("=" * 60)
        
        return vector_store
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the ChromaDB collection.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            collection_name = Config.CHROMA_COLLECTION_NAME
            persist_dir = Config.CHROMA_PERSIST_DIR
            
            # Check if collection exists
            collection_dir = Path(persist_dir) / collection_name
            if not collection_dir.exists():
                return {"error": f"Collection '{collection_name}' does not exist"}
            
            # Load collection to get count
            vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=self.embeddings,
                persist_directory=persist_dir
            )
            
            count = vector_store._collection.count()
            
            return {
                "name": collection_name,
                "vectors_count": count,
                "persist_directory": persist_dir,
                "status": "ready"
            }
        except Exception as e:
            return {"error": str(e)}


def format_documents_for_display(documents: List[Document]) -> str:
    """
    Format source documents for beautiful display in Streamlit.
    
    Args:
        documents: List of retrieved documents
        
    Returns:
        Formatted markdown string with sources
    """
    if not documents:
        return "_No source documents available_"
    
    formatted = []
    
    for i, doc in enumerate(documents, 1):
        metadata = doc.metadata
        file_name = metadata.get('file_name', 'Unknown File')
        page = metadata.get('page', 'N/A')
        
        # Build source header
        source_header = f"**📄 Source {i}: {file_name}**"
        if page != 'N/A':
            source_header += f" - Page {int(page) + 1}"  # PyPDFLoader uses 0-indexed pages
        
        # Add content preview
        content_preview = doc.page_content[:300]
        if len(doc.page_content) > 300:
            content_preview += "..."
        
        formatted.append(f"{source_header}\n\n```\n{content_preview}\n```\n")
    
    return "\n".join(formatted)


def search_similar_documents(
    vector_store: Chroma,
    query: str,
    k: int = 5
) -> List[Document]:
    """
    Search for similar documents in the vector store.
    
    Args:
        vector_store: ChromaDB vector store
        query: Search query
        k: Number of results to return
        
    Returns:
        List of similar documents
    """
    return vector_store.similarity_search(query, k=k)
