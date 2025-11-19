"""
Embedding cache manager for efficient incremental PDF loading.
Caches embeddings locally to avoid re-processing existing PDFs.
"""

import json
import hashlib
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from langchain_core.documents import Document


class EmbeddingCache:
    """
    Manages cached embeddings for PDF documents.
    Tracks which PDFs have been processed and their embeddings.
    """
    
    def __init__(self, cache_dir: str = "data/embedding_cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Cache metadata file
        self.metadata_file = self.cache_dir / "cache_metadata.json"
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load cache metadata from disk."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {
            "processed_files": {},  # file_hash -> metadata
            "last_updated": None,
            "total_chunks": 0
        }
    
    def _save_metadata(self):
        """Save cache metadata to disk."""
        self.metadata["last_updated"] = datetime.now().isoformat()
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def _get_file_hash(self, file_path: Path) -> str:
        """
        Calculate hash of PDF file for change detection.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            SHA256 hash of file content
        """
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            # Read in chunks for large files
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def is_file_processed(self, file_path: Path) -> bool:
        """
        Check if a PDF file has already been processed.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            True if file is in cache and unchanged
        """
        file_hash = self._get_file_hash(file_path)
        file_name = file_path.name
        
        # Check if file exists in cache
        if file_name in self.metadata["processed_files"]:
            cached_hash = self.metadata["processed_files"][file_name]["file_hash"]
            
            # File unchanged if hash matches
            if cached_hash == file_hash:
                return True
        
        return False
    
    def get_cached_chunks(self, file_path: Path) -> Optional[List[Document]]:
        """
        Retrieve cached chunks for a PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            List of Document chunks or None if not cached
        """
        if not self.is_file_processed(file_path):
            return None
        
        file_name = file_path.name
        chunk_cache_file = self.cache_dir / f"{file_name}.chunks.pkl"
        
        if not chunk_cache_file.exists():
            print(f"⚠️  Cache metadata exists but chunks file missing for {file_name}")
            return None
        
        try:
            with open(chunk_cache_file, 'rb') as f:
                chunks = pickle.load(f)
            
            print(f"✅ Loaded {len(chunks)} cached chunks for {file_name}")
            return chunks
            
        except Exception as e:
            print(f"❌ Error loading cached chunks for {file_name}: {e}")
            return None
    
    def cache_chunks(self, file_path: Path, chunks: List[Document]):
        """
        Cache document chunks for a PDF file.
        
        Args:
            file_path: Path to PDF file
            chunks: List of Document chunks to cache
        """
        file_name = file_path.name
        file_hash = self._get_file_hash(file_path)
        
        # Save chunks to pickle file
        chunk_cache_file = self.cache_dir / f"{file_name}.chunks.pkl"
        
        try:
            with open(chunk_cache_file, 'wb') as f:
                pickle.dump(chunks, f)
            
            # Update metadata
            self.metadata["processed_files"][file_name] = {
                "file_hash": file_hash,
                "file_path": str(file_path),
                "num_chunks": len(chunks),
                "processed_at": datetime.now().isoformat(),
                "file_size": file_path.stat().st_size
            }
            
            self.metadata["total_chunks"] = sum(
                meta["num_chunks"] 
                for meta in self.metadata["processed_files"].values()
            )
            
            self._save_metadata()
            
            print(f"💾 Cached {len(chunks)} chunks for {file_name}")
            
        except Exception as e:
            print(f"❌ Error caching chunks for {file_name}: {e}")
    
    def get_new_and_existing_files(
        self, 
        pdf_directory: Path
    ) -> tuple[List[Path], List[Path]]:
        """
        Separate PDF files into new (not cached) and existing (cached).
        
        Args:
            pdf_directory: Directory containing PDF files
            
        Returns:
            Tuple of (new_files, existing_files)
        """
        all_pdfs = list(pdf_directory.glob("*.pdf"))
        
        new_files = []
        existing_files = []
        
        for pdf_path in all_pdfs:
            if self.is_file_processed(pdf_path):
                existing_files.append(pdf_path)
            else:
                new_files.append(pdf_path)
        
        return new_files, existing_files
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the cache.
        
        Returns:
            Dictionary with cache statistics
        """
        return {
            "total_files": len(self.metadata["processed_files"]),
            "total_chunks": self.metadata["total_chunks"],
            "cache_size_mb": sum(
                f.stat().st_size 
                for f in self.cache_dir.glob("*.pkl")
            ) / (1024 * 1024),
            "last_updated": self.metadata.get("last_updated"),
            "files": list(self.metadata["processed_files"].keys())
        }
    
    def clear_cache(self):
        """Clear all cached data."""
        for cache_file in self.cache_dir.glob("*.pkl"):
            cache_file.unlink()
        
        self.metadata = {
            "processed_files": {},
            "last_updated": None,
            "total_chunks": 0
        }
        self._save_metadata()
        
        print("🗑️  Cache cleared!")
    
    def remove_file_from_cache(self, file_name: str):
        """
        Remove a specific file from cache.
        
        Args:
            file_name: Name of PDF file to remove
        """
        if file_name in self.metadata["processed_files"]:
            # Remove pickle file
            chunk_cache_file = self.cache_dir / f"{file_name}.chunks.pkl"
            if chunk_cache_file.exists():
                chunk_cache_file.unlink()
            
            # Remove from metadata
            del self.metadata["processed_files"][file_name]
            
            self.metadata["total_chunks"] = sum(
                meta["num_chunks"] 
                for meta in self.metadata["processed_files"].values()
            )
            
            self._save_metadata()
            
            print(f"🗑️  Removed {file_name} from cache")
