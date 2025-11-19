"""
Admin script to pre-load SOP PDFs into ChromaDB vector store.
Run this once to process all company SOPs before deploying the chatbot.

Usage:
    python load_sops.py
    
    # Or force recreate:
    python load_sops.py --force
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.utils import DocumentProcessor
from src.config import Config


def main():
    """Main function to load SOPs into ChromaDB."""
    print("=" * 70)
    print("[*] SOP Compliance Chatbot - Admin PDF Loader")
    print("=" * 70)
    
    # Check for force flag
    force_recreate = "--force" in sys.argv or "-f" in sys.argv
    
    if force_recreate:
        print("[WARN] Force recreate mode: Will delete existing collection!")
        confirm = input("Are you sure? (yes/no): ")
        if confirm.lower() != "yes":
            print("[ERROR] Aborted")
            return
    
    # Check if PDFs exist
    pdf_files = list(Path(Config.DOCS_DIR).glob("*.pdf"))
    
    if not pdf_files:
        print(f"\n[ERROR] No PDF files found in: {Config.DOCS_DIR}")
        print(f"\n[INFO] Please add your SOP PDF files to this directory first.")
        print(f"\nExample:")
        print(f"  {Config.DOCS_DIR}/")
        print(f"  ├── HR_Policy.pdf")
        print(f"  ├── Security_SOP.pdf")
        print(f"  └── Benefits_Handbook.pdf")
        return
    
    print(f"\n[INFO] Found {len(pdf_files)} PDF file(s):")
    for pdf in pdf_files:
        print(f"   • {pdf.name}")
    
    print(f"\n[INFO] Target ChromaDB:")
    print(f"   Path: {Config.CHROMA_PERSIST_DIR}")
    print(f"   Collection: {Config.CHROMA_COLLECTION_NAME}")
    
    # Initialize processor
    print(f"\n[INFO] Initializing document processor...")
    processor = DocumentProcessor()
    
    # Process documents
    try:
        # Use incremental processing for efficiency
        vector_store = processor.process_documents_incremental(
            force_recreate=force_recreate
        )
        
        print("\n" + "=" * 70)
        print("[OK] SUCCESS! SOPs loaded into ChromaDB")
        print("=" * 70)
        
        # Get stats
        stats = processor.get_collection_stats()
        cache_stats = processor.cache.get_cache_stats()
        
        print(f"\n[INFO] ChromaDB Collection Statistics:")
        print(f"   Name: {stats.get('name')}")
        print(f"   Vectors: {stats.get('vectors_count')}")
        print(f"   Location: {stats.get('persist_directory')}")
        
        print(f"\n[INFO] Embedding Cache Statistics:")
        print(f"   Cached files: {cache_stats['total_files']}")
        print(f"   Cached chunks: {cache_stats['total_chunks']}")
        print(f"   Cache size: {cache_stats['cache_size_mb']:.2f} MB")
        print(f"   Cache location: data/embedding_cache/")

        
        print(f"\n[INFO] Next Steps:")
        print(f"   1. Run: streamlit run app.py")
        print(f"   2. Click 'Load Existing Index' in sidebar")
        print(f"   3. Start asking questions!")
        
    except Exception as e:
        print(f"\n[ERROR] Error processing documents: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code or 0)
