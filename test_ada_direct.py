"""
Try to test the text-embedding-ada-002 model directly.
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

print("[INFO] Testing embedding deployment...\n")

# Test direct embedding call
try:
    print("Testing with deployment: text-embedding-ada-002")
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input="Hello world"
    )
    print(f"[OK] SUCCESS! Got embedding vector of {len(response.data[0].embedding)} dimensions")
except Exception as e:
    print(f"[ERROR] text-embedding-ada-002: {e}\n")
    
# Try without specifying deployment
try:
    print("Testing with model only (no deployment)...")
    # This might work if langchain handles it differently
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input="Hello world"
    )
    print(f"[OK] SUCCESS!")
except Exception as e:
    print(f"[ERROR]: {e}")
