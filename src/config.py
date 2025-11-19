"""
Configuration file for SOP Compliance Agent
This file stores all settings and constants used throughout the application.
Configured for Azure OpenAI.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Configuration class that holds all application settings.
    
    Why use a class?
    - Organizes settings in one place
    - Easy to access from anywhere: Config.AZURE_OPENAI_API_KEY
    - Type hints help prevent errors
    """
    
    # ===== AZURE OPENAI API KEYS =====
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
    # Try common deployment names in order
    _DEPLOYMENT_ATTEMPTS = [
        os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
        "gpt-4-turbo",
        "gpt-4-32k",
        "gpt-4",
        "gpt-35-turbo",
        "gpt-35-turbo-16k"
    ]
    AZURE_OPENAI_DEPLOYMENT_NAME = next((d for d in _DEPLOYMENT_ATTEMPTS if d), "gpt-4-turbo")
    AZURE_OPENAI_MODEL_NAME = os.getenv("AZURE_OPENAI_MODEL_NAME", AZURE_OPENAI_DEPLOYMENT_NAME)
    
    # ===== MODEL SETTINGS =====
    # Which embedding model (converts text to numbers for searching)
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-ada-002")
    # Which Azure deployment to use for embeddings (must match actual deployment name)
    EMBEDDING_DEPLOYMENT_NAME = os.getenv("EMBEDDING_DEPLOYMENT_NAME", "text-embedding-ada-002")
    
    # Temperature controls randomness (0 = focused, 1 = creative)
    TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))
    
    # ===== DOCUMENT PROCESSING =====
    # How many characters per chunk when splitting documents
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
    
    # How much chunks overlap (helps maintain context)
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
    
    # ===== RETRIEVAL SETTINGS =====
    # How many relevant chunks to retrieve
    SIMILARITY_TOP_K = 3
    
    # Advanced retrieval algorithm
    # Options: "similarity", "mmr", "similarity_score_threshold"
    RETRIEVAL_ALGORITHM = os.getenv("RETRIEVAL_ALGORITHM", "mmr")
    
    # MMR (Maximal Marginal Relevance) settings
    # Balances relevance vs diversity (0 = max diversity, 1 = max relevance)
    MMR_LAMBDA = float(os.getenv("MMR_LAMBDA", "0.5"))
    MMR_FETCH_K = int(os.getenv("MMR_FETCH_K", "20"))  # Fetch more, then filter
    
    # Score threshold for filtering (only for similarity_score_threshold)
    SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.7"))
    
    # ===== CHAIN TYPE SETTINGS =====
    # How to combine retrieved documents for LLM
    # Options: "stuff", "map_reduce", "refine", "map_rerank"
    CHAIN_TYPE = os.getenv("CHAIN_TYPE", "stuff")
    
    # For map_reduce: token limit per map call
    MAP_REDUCE_TOKEN_MAX = int(os.getenv("MAP_REDUCE_TOKEN_MAX", "3000"))
    
    # For refine: whether to return intermediate steps
    REFINE_VERBOSE = os.getenv("REFINE_VERBOSE", "false").lower() == "true"
    
    # ===== CHROMA SETTINGS =====
    # ChromaDB collection settings (local, file-based)
    CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "sop_documents")
    CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "data/chroma_store")
    
    # ===== PATHS =====
    # Where to store uploaded PDFs
    DOCS_DIR = "data/sop_documents"
    
    # Where to store the vector database (ChromaDB)
    VECTOR_STORE_DIR = "data/chroma_store"
    
    # ===== RETRY SETTINGS =====
    MAX_RETRIES = 3
    RETRY_DELAY = 2  # seconds
    
    # ===== UI SETTINGS =====
    PAGE_TITLE = "🏢 SOP Compliance Chatbot"
    PAGE_ICON = "🏢"
    LAYOUT = "wide"
    
    @staticmethod
    def validate():
        """
        Check if all required settings are present.
        Raises an error if something is missing.
        """
        if not Config.AZURE_OPENAI_API_KEY:
            raise ValueError(
                "[ERROR] AZURE_OPENAI_API_KEY not found! "
                "Please add it to your .env file"
            )
        if not Config.AZURE_OPENAI_ENDPOINT:
            raise ValueError(
                "[ERROR] AZURE_OPENAI_ENDPOINT not found! "
                "Please add it to your .env file"
            )
        
        print("[OK] Configuration loaded successfully!")
        print(f"   Azure Endpoint: {Config.AZURE_OPENAI_ENDPOINT}")
        print(f"   Deployment: {Config.AZURE_OPENAI_DEPLOYMENT_NAME}")
        print(f"   Model: {Config.AZURE_OPENAI_MODEL_NAME}")
        print(f"   Embedding Model: {Config.EMBEDDING_MODEL}")
        print(f"   ChromaDB Path: {Config.CHROMA_PERSIST_DIR}")
        print(f"   Collection: {Config.CHROMA_COLLECTION_NAME}")
        print(f"   Chunk Size: {Config.CHUNK_SIZE}")

# Validate configuration when this file is imported
if __name__ != "__main__":
    Config.validate()