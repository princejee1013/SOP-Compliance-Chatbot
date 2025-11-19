#!/usr/bin/env python
"""
Diagnostic script to check ChromaDB directly.
"""
import sqlite3
import os

chroma_db_path = r"d:\Lanchain-Project\SOP Compliance Chatbot\data\chroma_store\chroma.sqlite3"

print("=" * 70)
print("CHROMADB SQLite Inspection")
print("=" * 70)

if not os.path.exists(chroma_db_path):
    print(f"❌ Database file not found: {chroma_db_path}")
    exit(1)

print(f"\n✅ Found database: {chroma_db_path}")

try:
    conn = sqlite3.connect(chroma_db_path)
    cursor = conn.cursor()
    
    # Get all tables
    print("\nTables in ChromaDB:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    for table in tables:
        print(f"  • {table[0]}")
    
    # Check collections table
    print("\nCollections:")
    cursor.execute("SELECT name, id, metadata FROM collections;")
    collections = cursor.fetchall()
    
    if not collections:
        print("  ❌ No collections found!")
    else:
        for name, cid, metadata in collections:
            print(f"  • Name: {name}, ID: {cid}")
    
    # Check embeddings count
    print("\nEmbeddings:")
    cursor.execute("SELECT COUNT(*) FROM embeddings;")
    count = cursor.fetchone()[0]
    print(f"  • Total embeddings: {count}")
    
    conn.close()
    
    if count == 0:
        print("\n⚠️  WARNING: No embeddings in database!")
    else:
        print(f"\n✅ ChromaDB has {count} embeddings stored!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
