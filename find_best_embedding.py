"""
Find the best embedding model available in your Azure OpenAI resource.
Analyzes available models and ranks them by embedding quality.
"""
import os
from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2025-01-01-preview"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)

print("=" * 80)
print("ANALYZING AVAILABLE EMBEDDING MODELS IN AZURE")
print("=" * 80)
print()

# Get all available models
models = client.models.list()
all_models = [m.id for m in models.data]

# Embedding models available in order of quality
embedding_candidates = [
    # Newer, better embeddings
    ("text-embedding-3-large", "OpenAI 3-Large - Best quality, 3072 dimensions"),
    ("text-embedding-3-small", "OpenAI 3-Small - Good quality, 1536 dimensions"),
    ("text-embedding-ada-002", "OpenAI Ada-002 - Standard quality, 1536 dimensions"),
    ("text-similarity-davinci-001", "Davinci Similarity - Older model"),
    ("text-search-davinci-doc-001", "Davinci Search Doc - Older model"),
    ("text-search-davinci-query-001", "Davinci Search Query - Older model"),
    ("text-similarity-curie-001", "Curie Similarity - Legacy"),
    ("text-search-curie-doc-001", "Curie Search Doc - Legacy"),
    ("text-search-curie-query-001", "Curie Search Query - Legacy"),
    ("text-similarity-babbage-001", "Babbage Similarity - Legacy"),
    ("text-similarity-ada-001", "Ada Similarity - Legacy"),
]

print("CHECKING AVAILABILITY OF EMBEDDING MODELS:")
print("-" * 80)

available_embeddings = []

for model_name, description in embedding_candidates:
    if model_name in all_models:
        available_embeddings.append((model_name, description))
        print(f"✓ {model_name:40} {description}")
    else:
        print(f"✗ {model_name:40} (not available)")

print()
print("=" * 80)

if available_embeddings:
    print("RECOMMENDATION:")
    print("-" * 80)
    best_model, best_desc = available_embeddings[0]
    print(f"Best available: {best_model}")
    print(f"Description: {best_desc}")
    print()
    print("Testing it now...")
    print()
    
    # Test the best model
    try:
        response = client.embeddings.create(
            model=best_model,
            input="Hello world, this is a test embedding",
            encoding_format="float"
        )
        vector_size = len(response.data[0].embedding)
        print(f"✓ SUCCESS! Model works!")
        print(f"  - Vector dimension: {vector_size}")
        print(f"  - Tokens used: {response.usage.total_tokens}")
        print()
        print(f"You should update config.py to use: {best_model}")
        
    except Exception as e:
        print(f"✗ Failed to test model: {e}")
        print()
        print("Trying next best alternative...")
        
        if len(available_embeddings) > 1:
            for alt_model, alt_desc in available_embeddings[1:]:
                try:
                    response = client.embeddings.create(
                        model=alt_model,
                        input="Hello world",
                        encoding_format="float"
                    )
                    vector_size = len(response.data[0].embedding)
                    print(f"✓ Alternative works: {alt_model}")
                    print(f"  - Vector dimension: {vector_size}")
                    print(f"  - Description: {alt_desc}")
                    break
                except:
                    continue
else:
    print("NO EMBEDDING MODELS FOUND!")
    print()
    print("Available models in your Azure OpenAI:")
    for model in sorted(all_models):
        print(f"  - {model}")
