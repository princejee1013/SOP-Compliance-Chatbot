# 🏢 SOP Compliance Chatbot

An intelligent chatbot for Standard Operating Procedure (SOP) compliance using **LangChain**, **ChromaDB**, **Azure OpenAI**, and **Streamlit**.

## 🌟 Features

- 📄 **PDF Document Processing**: Process and vectorize SOP PDF documents with intelligent caching
- 🔍 **Advanced Retrieval**: MMR, Similarity Search, Score Threshold, and Contextual Compression
- 💬 **Conversational AI**: Context-aware chatbot with conversation memory
- ✅ **Compliance Checking**: Validate actions against SOP requirements
- 📚 **Source Citations**: Shows which SOP sections and pages were used
- 🎯 **Azure OpenAI Integration**: Powered by GPT-4o-mini and text-embedding-ada-002
- 💾 **Intelligent Caching**: Incremental PDF loading with SHA256-based change detection
- 🗂️ **ChromaDB Vector Store**: Local, file-based vector database (no Docker required)
- 🔄 **Multiple Chain Types**: STUFF, Map-Reduce, Refine, and Map-Rerank strategies

## 🏗️ Project Structure

```
SOP Compliance Chatbot/
│
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies (frozen)
├── .env.example                    # Environment variables template
├── .env                           # Your Azure credentials (gitignored)
├── .gitignore
├── README.md                       # This file
│
├── src/
│   ├── __init__.py
│   ├── config.py                  # Azure OpenAI configuration
│   ├── utils.py                   # Document processing & vector store
│   └── rag_chain.py               # RAG chain with conversation memory
│
├── data/
│   ├── sop_documents/             # Upload your PDF files here
│   └── chroma_store/              # ChromaDB vector store (auto-generated)
│
├── tests/                          # Unit tests (future)
└── docs/                           # Documentation (future)
```

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8 - 3.11 (recommended: 3.10)
- Azure OpenAI API access
- Git (optional)

### 2. Installation

**Clone or download this repository:**
```powershell
cd "D:\Lanchain-Project\SOP Compliance Chatbot"
```

**Create and activate virtual environment:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you get execution policy error:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Install dependencies:**
```powershell
pip install -r requirements.txt
```

### 3. Configuration

**Copy the environment template:**
```powershell
Copy-Item .env.example .env
```

**Edit `.env` with your Azure OpenAI credentials:**
```env
AZURE_OPENAI_API_KEY=your_actual_api_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini
AZURE_OPENAI_MODEL_NAME=gpt-4o-mini
```

### 4. Add SOP Documents

Place your SOP PDF files in:
```
data/sop_documents/
```

Example:
```
data/sop_documents/
├── employee_handbook.pdf
├── security_policy.pdf
└── data_privacy_sop.pdf
```

### 5. Run the Application

```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Initial Setup (First Run)

1. **Upload Documents** (Sidebar):
   - Click "📁 Upload SOP PDF Documents"
   - Select one or more PDF files
   - Click "🔄 Process Documents"
   - Wait for vector store creation

2. **Start Chatting**:
   - Ask questions about your SOPs
   - Check compliance of proposed actions
   - Request specific policy information

### Example Questions

```
❓ What is the password policy according to the security SOP?

❓ Can I work from home without approval?

❓ What are the steps to report a data breach?

❓ Is it okay to share client data via email?
```

### Features

**📌 Conversation History**
- View all previous messages
- Clear history with one click

**📚 Source Documents**
- See which SOP sections were used
- Verify answers against original documents

**⚙️ Settings** (Sidebar)
- Adjust number of retrieved chunks
- Control response temperature
- Rebuild vector store if needed

## 🔧 Configuration Options

Edit `src/config.py` or `.env` to customize:

| Setting | Description | Default |
|---------|-------------|---------|
| `CHUNK_SIZE` | Text chunk size for splitting | 800 |
| `CHUNK_OVERLAP` | Overlap between chunks | 200 |
| `TEMPERATURE` | LLM creativity (0-1) | 0.1 |
| `SIMILARITY_TOP_K` | Number of chunks to retrieve | 3 |

## 🛠️ Development

### Running Tests

```powershell
pytest tests/
```

### Code Structure

**`src/config.py`** - Configuration management
- Azure OpenAI credentials
- Model settings
- Path configurations

**`src/utils.py`** - Document processing
- `DocumentProcessor` class
- PDF loading with PyPDF
- Text chunking with LangChain
- ChromaDB vector store creation

**`src/rag_chain.py`** - RAG implementation
- `SOPChatbot` class (with memory)
- `SimpleSOPBot` class (stateless)
- Prompt templates
- Retrieval chain setup

**`app.py`** - Streamlit UI
- Chat interface
- File upload
- Session state management
- Message display

## 🏗️ Architecture

### RAG Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                     USER QUESTION                            │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              1. QUERY EMBEDDING                              │
│   Azure OpenAI (text-embedding-ada-002)                     │
│   Converts question to 1536-dim vector                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              2. RETRIEVAL (4 algorithms)                     │
│   • Similarity: Cosine similarity (fastest)                 │
│   • MMR: Maximal Marginal Relevance (diverse) ⭐            │
│   • Score Threshold: Quality filtering                      │
│   • Compression: LLM-based extraction                       │
│                                                              │
│   ChromaDB Vector Store (Local, file-based)                │
│   Returns top-k chunks (default k=3)                        │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              3. DOCUMENT COMBINATION (4 chain types)         │
│   • STUFF: Single prompt (fastest) ⭐                        │
│   • Map-Reduce: Parallel processing (large contexts)        │
│   • Refine: Iterative refinement (sequential)               │
│   • Map-Rerank: Score and rank (best answer)                │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              4. LLM GENERATION                               │
│   Azure OpenAI (GPT-4o-mini)                                │
│   Context: 128K tokens (96K words)                          │
│   Temperature: 0.1 (factual answers)                        │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              5. ANSWER + SOURCES                             │
│   • Final answer with SOP citations                         │
│   • Source documents with metadata                          │
│   • PDF name + page number for traceability                 │
└─────────────────────────────────────────────────────────────┘
```

### Embedding Cache System

```
┌─────────────────────────────────────────────────────────────┐
│                   NEW PDF ADDED                              │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              1. SHA256 HASH CALCULATION                      │
│   Calculate file hash for change detection                  │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              2. CACHE CHECK                                  │
│   Compare with cached hash (cache_metadata.json)            │
│   • Same hash → Load from cache (instant)                   │
│   • Different/new → Process document                        │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              3. DOCUMENT PROCESSING (if needed)              │
│   • Extract text (PyPDF/PyMuPDF)                            │
│   • Split into chunks (800 chars, 200 overlap)              │
│   • Generate embeddings (Azure OpenAI)                      │
│   • Save to cache (pickle + metadata)                       │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              4. CHROMADB UPDATE                              │
│   Upsert all chunks (cached + new) to collection            │
└─────────────────────────────────────────────────────────────┘
```

### Configuration Options

**Retrieval Algorithms:**
- `RETRIEVAL_ALGORITHM=similarity` - Basic cosine similarity
- `RETRIEVAL_ALGORITHM=mmr` - Diverse results (recommended) ⭐
- `RETRIEVAL_ALGORITHM=similarity_score_threshold` - Quality filtering
- `RETRIEVAL_ALGORITHM=compression` - LLM extraction

**Chain Types:**
- `CHAIN_TYPE=stuff` - Single prompt (recommended for SOPs) ⭐
- `CHAIN_TYPE=map_reduce` - Parallel processing
- `CHAIN_TYPE=refine` - Iterative refinement
- `CHAIN_TYPE=map_rerank` - Score-based ranking

**Recommended Configuration:**
```env
RETRIEVAL_ALGORITHM=mmr    # Diverse retrieval
CHAIN_TYPE=stuff           # Fast combination
SIMILARITY_TOP_K=3         # 3 chunks
```

### Documentation

- 📖 **[Chain Types Guide](docs/CHAIN_TYPES.md)** - Detailed chain type comparison
- 📖 **[Retrieval Algorithms](docs/RETRIEVAL_ALGORITHMS.md)** - Retrieval strategies
- 📖 **[ChromaDB Setup](README_CHROMA.md)** - Vector store configuration

## 🐛 Troubleshooting

### Error: "AZURE_OPENAI_API_KEY not found"
- Make sure `.env` file exists in project root
- Check that `.env` contains `AZURE_OPENAI_API_KEY=your_key`
- Restart the Streamlit app

### Error: "No PDF files found"
- Add PDF files to `data/sop_documents/`
- Click "🔄 Process Documents" in sidebar

### Error: "Vector store not found"
- Process documents first using the sidebar
- Check `data/vector_store/` directory exists

### Slow responses
- Reduce `SIMILARITY_TOP_K` in settings
- Use smaller PDFs
- Check Azure OpenAI quota limits

### Import errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## 📦 Dependencies

Key packages (see `requirements.txt` for complete list):

- **streamlit** - Web UI framework
- **langchain** - LLM orchestration
- **langchain-openai** - Azure OpenAI integration
- **llama-index** - Document indexing (alternative approach)
- **faiss-cpu** - Vector similarity search
- **pypdf** / **PyMuPDF** - PDF processing
- **python-dotenv** - Environment variables

## 🔐 Security Notes

- **Never commit `.env`** - It's in `.gitignore` for safety
- **Protect your API keys** - Don't share them publicly
- **Review SOP content** - Ensure no sensitive data in public repos

## 📝 License

This project is for internal/educational use. Modify as needed.

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## 📞 Support

For issues or questions:
- Check the troubleshooting section above
- Review Azure OpenAI documentation
- Open an issue in the repository

---

**Built with ❤️ using LangChain, LlamaIndex, and Azure OpenAI**