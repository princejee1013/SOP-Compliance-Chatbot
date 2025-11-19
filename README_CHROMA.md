# ChromaDB Setup Guide

## Overview

This project uses **ChromaDB** as the vector store instead of Qdrant. ChromaDB is a lightweight, file-based vector database that requires **no Docker** and works great for local development and small-to-medium deployments.

**Why ChromaDB?**
- ✅ No Docker required (file-based)
- ✅ Easy installation (just pip)
- ✅ Fast for local development
- ✅ Automatic persistence to disk
- ✅ Works with Azure OpenAI embeddings

---

## Installation

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

This installs:
- `chromadb` - Vector database
- `langchain-chroma` - LangChain integration
- `langchain-openai` - Azure OpenAI integration
- Other required packages

### 2. Set Up Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# .env file
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini

# ChromaDB Settings
CHROMA_COLLECTION_NAME=sop_documents
CHROMA_PERSIST_DIR=data/chroma_store
```

---

## How ChromaDB Works

### Directory Structure

ChromaDB stores data as local files:

```
data/
├── chroma_store/
│   └── sop_documents/           # Your collection
│       ├── data.parquet         # Embeddings and metadata
│       ├── index.pkl            # Index file
│       └── ...
└── sop_documents/               # Your PDF files
    ├── HR_Policy.pdf
    └── Security_SOP.pdf
```

### No Server Required

Unlike Qdrant (which needs Docker), ChromaDB is completely local:

```python
# Just initialize ChromaDB in your code
from langchain_chroma import Chroma

vector_store = Chroma(
    collection_name="sop_documents",
    embedding_function=embeddings,
    persist_directory="data/chroma_store"
)
```

---

## Loading SOPs

### Method 1: Use Admin Script (Recommended)

```powershell
# Navigate to project directory
cd D:\Lanchain-Project\SOP Compliance Chatbot

# Copy your PDFs to the data folder
copy "C:\Your\SOPs\*.pdf" "data\sop_documents\"

# Load them into ChromaDB
python load_sops.py
```

**Output:**
```
======================================================================
🏢 SOP Compliance Chatbot - Admin PDF Loader
======================================================================

📁 Found 3 PDF file(s):
   • HR_Policy.pdf
   • Security_SOP.pdf
   • Data_Privacy.pdf

🎯 Target ChromaDB:
   Path: data/chroma_store
   Collection: sop_documents

======================================================================
✅ SUCCESS! SOPs loaded into ChromaDB
======================================================================

📊 ChromaDB Collection Statistics:
   Name: sop_documents
   Vectors: 156
   Location: data/chroma_store
```

### Method 2: Force Recreate (Delete & Reload)

```powershell
# Delete existing collection and reload from scratch
python load_sops.py --force

# Confirm when prompted
Are you sure? (yes/no): yes
```

---

## Verify Installation

### Check if Collections Exist

```powershell
# List contents of ChromaDB store
dir data\chroma_store\sop_documents\
```

You should see:
- `data.parquet` - Contains embeddings
- `index.pkl` - Index structure

### Check Collection Count

```python
# In Python
from src.utils import DocumentProcessor

processor = DocumentProcessor()
stats = processor.get_collection_stats()

print(f"Vectors: {stats['vectors_count']}")
print(f"Location: {stats['persist_directory']}")
```

---

## Running the Application

### Start the Chatbot

```powershell
streamlit run app.py
```

Opens at: `http://localhost:8501`

### Ask Questions

```
Question: What is the data retention policy?

Answer: According to HR_Policy.pdf (Page 5), employee data must be 
retained for a minimum of 7 years after termination...

Sources: HR_Policy.pdf (Page 5)
```

---

## Configuration

### Key Settings (in `.env`)

```env
# ChromaDB Persistence
CHROMA_COLLECTION_NAME=sop_documents      # Collection name
CHROMA_PERSIST_DIR=data/chroma_store      # Local directory for storage

# Retrieval Settings
RETRIEVAL_ALGORITHM=mmr                   # MMR recommended
SIMILARITY_TOP_K=3                        # Top 3 results

# Chain Type
CHAIN_TYPE=stuff                          # Single prompt (recommended)

# Azure OpenAI
TEMPERATURE=0.1                           # Low for factual answers
```

### Advanced Options

**Retrieve More Chunks:**
```env
SIMILARITY_TOP_K=5  # Instead of 3
```

**Change Retrieval Algorithm:**
```env
# Options: similarity, mmr, similarity_score_threshold, compression
RETRIEVAL_ALGORITHM=similarity  # Fastest
```

**Use Different Chain Type:**
```env
# Options: stuff, map_reduce, refine, map_rerank
CHAIN_TYPE=map_reduce  # For large contexts
```

---

## Troubleshooting

### "Collection does not exist"

**Problem:** ChromaDB collection not found

**Solution:**
```powershell
# 1. Ensure PDFs are in data/sop_documents/
ls data/sop_documents/

# 2. Run loader
python load_sops.py

# 3. Restart app
streamlit run app.py
```

### "No vectors in collection"

**Problem:** Collection is empty

**Solution:**
```powershell
# Clear and reload
python load_sops.py --force
```

### "Embedding API error"

**Problem:** Azure OpenAI credentials invalid

**Solution:**
```powershell
# Check .env file
cat .env

# Verify credentials:
# - AZURE_OPENAI_API_KEY is set
# - AZURE_OPENAI_ENDPOINT includes https://
# - AZURE_OPENAI_API_VERSION is correct
```

### "ImportError: chromadb not found"

**Problem:** ChromaDB package not installed

**Solution:**
```powershell
pip install chromadb langchain-chroma
```

---

## Performance Notes

### Embedding Cache

ChromaDB + embedding cache work together for efficiency:

1. **First Load**: All PDFs are embedded (slow)
2. **Subsequent Loads**: Cached embeddings used (fast)
3. **Add New PDF**: Only new PDF is embedded

```python
# Automatic caching in src/embedding_cache.py
cache = EmbeddingCache()
cached_chunks = cache.get_cached_chunks(pdf_path)

if cached_chunks:
    print("✅ Loaded from cache (fast)")
else:
    print("🔄 Embedding PDF (slow, first time)")
```

### Storage

ChromaDB stores data locally as `.parquet` files:

```
data/chroma_store/sop_documents/
├── data.parquet        # ~1-2 MB per 100 documents
├── index.pkl           # Small index file
└── metadata.json       # Collection metadata
```

**Typical sizes:**
- 10 PDFs (50 chunks): ~5 MB
- 50 PDFs (250 chunks): ~25 MB
- 100 PDFs (500 chunks): ~50 MB

---

## Advanced: Direct API Usage

### Load Vector Store in Code

```python
from src.utils import DocumentProcessor

processor = DocumentProcessor()
vector_store = processor.load_vector_store()

# Search
docs = vector_store.similarity_search("data retention policy", k=3)
for doc in docs:
    print(doc.page_content)
```

### Add More PDFs Later

```python
# Add new PDFs to data/sop_documents/
# Then run:
processor = DocumentProcessor()
vector_store = processor.process_documents_incremental()

# Only NEW/CHANGED PDFs are embedded!
# Existing cached embeddings reused
```

### Get Collection Statistics

```python
processor = DocumentProcessor()
stats = processor.get_collection_stats()

print(f"Total vectors: {stats['vectors_count']}")
print(f"Collection: {stats['name']}")
print(f"Storage: {stats['persist_directory']}")
```

---

## Migration from Qdrant

If you previously used Qdrant:

1. **Delete old Qdrant data**
   ```powershell
   # Remove Qdrant containers (if using Docker)
   docker stop qdrant
   docker rm qdrant
   ```

2. **Install ChromaDB packages**
   ```powershell
   pip install chromadb langchain-chroma
   ```

3. **Update configuration**
   ```env
   # In .env, add:
   CHROMA_COLLECTION_NAME=sop_documents
   CHROMA_PERSIST_DIR=data/chroma_store
   
   # Remove:
   # QDRANT_URL=
   # QDRANT_COLLECTION_NAME=
   # QDRANT_API_KEY=
   ```

4. **Reload SOPs**
   ```powershell
   python load_sops.py
   ```

---

## Resources

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [LangChain ChromaDB Integration](https://python.langchain.com/docs/integrations/vectorstores/chroma)
- [Project README](README.md)
- [Retrieval Algorithms Guide](docs/RETRIEVAL_ALGORITHMS.md)
- [Chain Types Guide](docs/CHAIN_TYPES.md)

---

## Support

For issues:
1. Check `.env` file is configured correctly
2. Run `python load_sops.py` to verify setup
3. Check `data/chroma_store/` exists with collections
4. Review error messages in console output

**ChromaDB is working correctly if you see:**
- ✅ `data/chroma_store/sop_documents/` directory created
- ✅ Vectors stored successfully in load_sops.py output
- ✅ Chatbot retrieves documents correctly
