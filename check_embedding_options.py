"""
Alternative: Use OpenAI's native embeddings without Azure.
This requires an OpenAI API key (not Azure).

If you don't have one, get it from: https://platform.openai.com/account/api-keys
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Check if we have an OpenAI API key in env
openai_key = os.getenv("OPENAI_API_KEY")
azure_key = os.getenv("AZURE_OPENAI_API_KEY")

print("=" * 70)
print("EMBEDDING SOLUTION CHECK")
print("=" * 70)
print()

if openai_key:
    print("[OK] OPENAI_API_KEY found in .env")
    print("     This can be used for embeddings!")
    print()
    print("     You can use OpenAI embeddings by:")
    print("     1. Update config.py to use OPENAI_API_KEY")
    print("     2. Use OpenAIEmbeddings() instead of AzureOpenAIEmbeddings()")
else:
    print("[MISSING] OPENAI_API_KEY not found in .env")
    print()
    print("Two options to fix embedding issue:")
    print()
    print("Option 1: Get OpenAI API key")
    print("  - Go to: https://platform.openai.com/account/api-keys")
    print("  - Create a new API key")
    print("  - Add to .env: OPENAI_API_KEY=sk-...")
    print()
    print("Option 2: Deploy text-embedding-ada-002 in Azure")
    print("  - Go to Azure Portal")
    print("  - Navigate to your OpenAI resource")
    print("  - Click 'Deployments'")
    print("  - Deploy new model 'text-embedding-ada-002'")
    print("  - This may take 5-10 minutes")
    print()

if azure_key:
    print(f"[INFO] Azure key found: {azure_key[:20]}***")
