#!/usr/bin/env python
"""
Quick test to verify ChromaDB collection is loaded correctly.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import DocumentProcessor
from src.config import Config

print("=" * 70)
print("TESTING CHROMADB COLLECTION LOADING")
print("=" * 70)

try:
    # Initialize processor
    print("\n1. Initializing DocumentProcessor...")
    processor = DocumentProcessor()
    print("   ✅ DocumentProcessor initialized")
    
    # Try to load vector store
    print("\n2. Loading vector store from ChromaDB...")
    vector_store = processor.load_vector_store()
    
    if vector_store is None:
        print("   ❌ FAILED: Vector store is None")
        sys.exit(1)
    
    # Check collection count
    print("\n3. Checking collection data...")
    count = vector_store._collection.count()
    print(f"   ✅ Collection has {count} vectors")
    
    if count == 0:
        print("   ❌ FAILED: Collection is empty!")
        sys.exit(1)
    
    # Try a simple search
    print("\n4. Testing similarity search...")
    query = "leave policy"
    results = vector_store.similarity_search(query, k=3)
    print(f"   ✅ Found {len(results)} similar documents for: '{query}'")
    
    if len(results) == 0:
        print("   ⚠️  WARNING: No results found!")
    else:
        for i, doc in enumerate(results, 1):
            filename = doc.metadata.get('file_name', 'Unknown')
            page = doc.metadata.get('page', '?')
            preview = doc.page_content[:50].replace('\n', ' ') + "..."
            print(f"      [{i}] {filename} (Page {page}): {preview}")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] ChromaDB is working correctly!")
    print("=" * 70)
    print(f"\nStatus:")
    print(f"  • ChromaDB Location: {Config.CHROMA_PERSIST_DIR}")
    print(f"  • Collection Name: {Config.CHROMA_COLLECTION_NAME}")
    print(f"  • Total Vectors: {count}")
    print(f"  • Ready to chat: YES ✅")
    print("\nYou can now run: streamlit run app.py")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
