"""
Test script to verify everything is set up correctly
Run this with: python test_setup.py
"""

print("🧪 Testing Setup...\n")

# Test 1: Import basic packages
print("1️ Testing basic imports...")
try:
    import streamlit
    import langchain
    import llama_index
    import openai
    import faiss
    print("   ✅ All packages imported successfully!")
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    exit(1)

# Test 2: Load configuration
print("\n2️⃣ Testing configuration...")
try:
    from src.config import Config
    print("   ✅ Configuration loaded!")
except Exception as e:
    print(f"   ❌ Configuration failed: {e}")
    exit(1)

# Test 3: Test OpenAI connection
print("\n3️⃣ Testing OpenAI API connection...")
try:
    from openai import OpenAI
    client = OpenAI(api_key=Config.OPENAI_API_KEY)
    
    # Make a simple test call
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Use cheaper model for testing
        messages=[{"role": "user", "content": "Say 'Hello!'"}],
        max_tokens=10
    )
    
    print(f"   ✅ OpenAI responded: {response.choices[0].message.content}")
except Exception as e:
    print(f"   ❌ OpenAI connection failed: {e}")
    exit(1)

# Test 4: Check directories exist
print("\n4️⃣ Checking directories...")
import os
dirs = [Config.DOCS_DIR, Config.VECTOR_STORE_DIR]
for dir_path in dirs:
    if os.path.exists(dir_path):
        print(f"   ✅ {dir_path} exists")
    else:
        print(f"   ⚠️  {dir_path} doesn't exist, creating...")
        os.makedirs(dir_path, exist_ok=True)

print("\n" + "="*50)
print("🎉 ALL TESTS PASSED! You're ready to build!")
print("="*50)