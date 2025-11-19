#!/usr/bin/env python3
"""Direct test of Azure OpenAI embedding with a simple string."""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from config import Config
from logger import get_logger

logger = get_logger(__name__)

def test_single_embedding():
    """Test embedding a single simple string."""
    config = Config
    
    # Import only after config is loaded
    from langchain_openai import AzureOpenAIEmbeddings
    
    logger.info("Testing Azure OpenAI embedding...")
    logger.info(f"Endpoint: {config.AZURE_OPENAI_ENDPOINT}")
    logger.info(f"Deployment (from config): {config.AZURE_OPENAI_DEPLOYMENT_NAME}")
    logger.info(f"Embedding Model: {config.EMBEDDING_MODEL}")
    
    # Try different possible deployment names
    possible_deployments = [
        "gpt-4o",  # The deployment mentioned in original endpoint
        "text-embedding-ada-002",
        "embedding",
        "embeddings",
        "ada",
        config.AZURE_OPENAI_DEPLOYMENT_NAME,  # fallback to config
    ]
    
    for deployment_name in possible_deployments:
        logger.info(f"\nTrying deployment: {deployment_name}")
        try:
            embeddings = AzureOpenAIEmbeddings(
                model=config.EMBEDDING_MODEL,
                api_key=config.AZURE_OPENAI_API_KEY,
                azure_endpoint=config.AZURE_OPENAI_ENDPOINT,
                azure_deployment=deployment_name,
                api_version=config.AZURE_OPENAI_API_VERSION,
            )
            
            # Test with simple string
            test_str = "Hello world"
            logger.info(f"Embedding '{test_str}'...")
            result = embeddings.embed_query(test_str)
            logger.info(f"SUCCESS! Got embedding vector of {len(result)} dimensions")
            logger.info(f"[SUCCESS] Correct deployment name: {deployment_name}")
            return True
        
        except Exception as e:
            logger.warning(f"Deployment '{deployment_name}' failed: {type(e).__name__}: {str(e)[:100]}")
            continue
    
    logger.error("No embedding deployment found!")
    return False

if __name__ == "__main__":
    success = test_single_embedding()
    sys.exit(0 if success else 1)
