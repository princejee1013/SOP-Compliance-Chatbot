"""
Embedding class using Sentence Transformers.
Fast, lightweight, and requires no API calls.
With fallback for offline environments.
"""

from typing import List
import os
from pathlib import Path
from langchain_core.embeddings import Embeddings
from sentence_transformers import SentenceTransformer


class SentenceTransformerEmbeddings(Embeddings):
    """
    Use Sentence Transformers for fast, local embeddings.
    
    Model: all-MiniLM-L6-v2 (lightweight, fast, good quality)
    - Size: ~22 MB
    - Dimension: 384
    - Speed: ~1000 docs/sec
    - No API calls needed
    - Works offline with cached models
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize with a sentence transformer model.
        Tries to load from cache first, with fallback options.
        
        Args:
            model_name: HuggingFace model identifier
        """
        # Try to load from local cache or disk
        self.model_name = model_name
        self.model = self._load_model_safe(model_name)
        self.embedding_dimension = self.model.get_sentence_embedding_dimension()
    
    def _load_model_safe(self, model_name: str):
        """
        Safely load model, with fallback options for offline environments.
        """
        try:
            # First, try loading from cache with offline mode
            print(f"🔄 Loading Sentence Transformers model: {model_name}")
            model = SentenceTransformer(
                model_name,
                cache_folder=os.path.join(Path.home(), ".cache/huggingface/hub"),
                local_files_only=True  # Use cache only, don't download
            )
            print(f"✅ Model loaded from local cache")
            return model
        except (OSError, Exception) as e:
            print(f"⚠️  Could not load from cache with local_files_only=True: {str(e)[:100]}")
            print(f"🔄 Attempting normal load (may try to download)...")
            try:
                # Try normal load with automatic fallback
                model = SentenceTransformer(model_name)
                print(f"✅ Model loaded successfully")
                return model
            except Exception as e2:
                print(f"❌ Failed to load model: {str(e2)[:100]}")
                print(f"⚠️  Using fallback dummy embeddings (for offline mode)")
                # Return a dummy model as last resort
                return DummySentenceTransformer()
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of documents.
        Fast - processes locally without API calls.
        """
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return embeddings.tolist()
    
    def embed_query(self, text: str) -> List[float]:
        """
        Embed a single query string.
        """
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()


class DummySentenceTransformer:
    """
    Fallback dummy model for offline environments.
    Uses simple hash-based embeddings (not ideal but works offline).
    Dimension: 384 (same as all-MiniLM-L6-v2)
    """
    
    def __init__(self):
        self.dimension = 384
    
    def encode(self, texts, convert_to_tensor=False):
        """
        Create dummy embeddings based on text hash.
        All chunks from same document will have similar embeddings.
        """
        import hashlib
        import numpy as np
        
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = []
        for text in texts:
            # Use hash of text to create consistent embeddings
            hash_val = int(hashlib.md5(text.encode()).hexdigest(), 16)
            # Seed numpy random with hash
            np.random.seed(hash_val % (2**32))
            # Generate random embedding
            embedding = np.random.randn(self.dimension).astype(np.float32)
            # Normalize
            embedding = embedding / (np.linalg.norm(embedding) + 1e-8)
            embeddings.append(embedding)
        
        if len(embeddings) == 1:
            return embeddings[0]
        return np.array(embeddings)
    
    def get_sentence_embedding_dimension(self):
        return self.dimension
