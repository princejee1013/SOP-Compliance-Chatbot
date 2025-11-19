"""
Check what deployments are available in your Azure OpenAI resource.
This helps identify the correct deployment name for embeddings.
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

print("[INFO] Checking Azure OpenAI deployments...")
print(f"Endpoint: {os.getenv('AZURE_OPENAI_ENDPOINT')}")
print(f"API Version: {os.getenv('AZURE_OPENAI_API_VERSION')}")
print()

# Try to list models (available deployments)
try:
    models = client.models.list()
    print("[OK] Available deployments/models:")
    for model in models.data:
        print(f"  - {model.id}")
except Exception as e:
    print(f"[ERROR] Could not list deployments: {e}")
    print("\nTrying alternative approach...")
    
    # Try to use chat with current deployment to verify it exists
    try:
        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o-mini"),
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        print(f"[OK] Deployment '{os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')}' exists and works")
    except Exception as e2:
        print(f"[ERROR] {e2}")
