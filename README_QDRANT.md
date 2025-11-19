# 🏢 SOP Compliance Chatbot

An intelligent chatbot for Standard Operating Procedure (SOP) compliance using **LangChain**, **Qdrant**, **Azure OpenAI**, and **Streamlit**.

## 🌟 Features

- 📄 **Pre-loaded SOP Library**: Process 50+ company policy PDFs once, query forever
- 🔍 **Intelligent Search**: RAG (Retrieval-Augmented Generation) with Qdrant vector database
- 💬 **Conversational AI**: Context-aware chatbot with conversation memory
- ✅ **Compliance Checking**: Validate actions against SOP requirements
- 📚 **Document Traceability**: Shows exact PDF name, page number, and source text
- 🎯 **Azure OpenAI Integration**: Powered by GPT-4o-mini and text-embedding-ada-002
- 🚀 **Self-hosted Qdrant**: Fast, scalable vector search on your infrastructure

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│  ONE-TIME SETUP (Admin)                              │
│  50 SOPs → Chunks → Azure Embeddings → Qdrant       │
└─────────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────────┐
│  USER SESSION                                        │
│  Question → Embed → Qdrant Search → GPT Answer      │
└─────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### 1. Prerequisites

- **Python 3.10** (recommended) or 3.8-3.11
- **Docker Desktop** (for Qdrant)
- **Azure OpenAI API** access
- **Conda** (optional, recommended)

### 2. Start Qdrant Vector Database

```powershell
# Start Qdrant using Docker
.\start_qdrant.ps1

# Or manually:
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

Verify Qdrant is running:
- Dashboard: http://localhost:6333/dashboard
- API: http://localhost:6333

### 3. Install Dependencies

**Using Conda (recommended):**
```powershell
# Create environment
conda create -n sop-chatbot python=3.10 -y

# Activate
conda activate sop-chatbot

# Install packages
pip install -r requirements.txt
```

**Or using venv:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Configure Azure OpenAI

**Copy environment template:**
```powershell
Copy-Item .env.example .env
```

**Edit `.env` with your credentials:**
```env
AZURE_OPENAI_API_KEY=your_actual_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2025-01-01-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini
AZURE_OPENAI_MODEL_NAME=gpt-4o-mini

EMBEDDING_MODEL=text-embedding-ada-002
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION_NAME=sop_documents
```

### 5. Load SOP Documents (One-time Setup)

**Add your PDF files:**
```
data/sop_documents/
├── HR_Policy.pdf
├── Security_SOP.pdf
├── Benefits_Handbook.pdf
└── ... (add 47 more PDFs)
```

**Process and load into Qdrant:**
```powershell
python load_sops.py
```

This will:
- Load all PDFs from `data/sop_documents/`
- Split into 800-character chunks
- Create embeddings using Azure OpenAI
- Store in Qdrant collection
- Takes 2-5 minutes for 50 PDFs

**Force recreate if needed:**
```powershell
python load_sops.py --force
```

### 6. Run the Chatbot

```powershell
streamlit run app.py
```

Browser opens at: http://localhost:8501

## 📖 Usage Guide

### First Time Setup Flow

1. **Start Qdrant** → `.\start_qdrant.ps1`
2. **Activate environment** → `conda activate sop-chatbot`
3. **Load PDFs** → `python load_sops.py`
4. **Run app** → `streamlit run app.py`
5. **Click "Load Existing Index"** in sidebar
6. **Start chatting!**

### Daily Usage

1. **Start Qdrant** (if not running)
2. **Activate environment**
3. **Run app** → `streamlit run app.py`
4. **Click "Load Existing Index"**
5. **Ask questions!**

### Example Questions

```
❓ What is the password policy according to security SOP?

❓ Can I work from home without manager approval?

❓ What documents are needed for maternity leave?

❓ Is it okay to share client data via personal email?

❓ What is the process to report a data breach?
```

### Document Traceability

Every answer shows sources:

```
🤖 Answer: 
"Employees are entitled to 26 weeks of paid maternity leave..."

📚 Source Documents:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 Source 1: HR_Policy_2024.pdf - Page 15

"Female employees are eligible for 26 weeks of paid 
maternity leave as per the Maternity Benefit Act..."
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AZURE_OPENAI_API_KEY` | Your Azure API key | *Required* |
| `AZURE_OPENAI_ENDPOINT` | Azure endpoint URL | *Required* |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | GPT deployment name | gpt-4o-mini |
| `EMBEDDING_MODEL` | Embedding model | text-embedding-ada-002 |
| `QDRANT_URL` | Qdrant server URL | http://localhost:6333 |
| `QDRANT_COLLECTION_NAME` | Collection name | sop_documents |
| `CHUNK_SIZE` | Text chunk size | 800 |
| `CHUNK_OVERLAP` | Chunk overlap | 200 |
| `TEMPERATURE` | LLM creativity (0-1) | 0.1 |

### Qdrant Configuration

**Self-hosted (default):**
```env
QDRANT_URL=http://localhost:6333
```

**Cloud (Qdrant Cloud):**
```env
QDRANT_URL=https://your-cluster.cloud.qdrant.io
QDRANT_API_KEY=your_api_key
```

## 🛠️ Project Structure

```
SOP Compliance Chatbot/
│
├── app.py                          # Streamlit chatbot UI
├── load_sops.py                    # Admin script to load PDFs
├── start_qdrant.ps1                # Qdrant startup script
├── requirements.txt                # Python dependencies
├── .env                            # Your credentials (gitignored)
├── .env.example                    # Template
├── README.md                       # This file
│
├── src/
│   ├── config.py                   # Configuration (Azure + Qdrant)
│   ├── utils.py                    # Document processing + Qdrant
│   └── rag_chain.py                # RAG with conversation memory
│
├── data/
│   ├── sop_documents/              # Your 50+ PDF files
│   └── qdrant_storage/             # Qdrant data (auto-created)
│
└── docs/                           # Documentation
```

## 🐛 Troubleshooting

### "Connection refused" to Qdrant

**Problem:** Qdrant not running

**Solution:**
```powershell
# Check if Docker is running
docker ps

# Start Qdrant
.\start_qdrant.ps1

# Or manually
docker start qdrant
```

### "AZURE_OPENAI_API_KEY not found"

**Problem:** `.env` file missing or incorrect

**Solution:**
1. Copy `.env.example` to `.env`
2. Fill in your actual Azure credentials
3. Restart the app

### "Collection not found"

**Problem:** PDFs not loaded into Qdrant

**Solution:**
```powershell
# Load PDFs first
python load_sops.py

# Then run app
streamlit run app.py
```

### Slow embedding/responses

**Problem:** Network or Azure throttling

**Solution:**
- Reduce `CHUNK_SIZE` in `.env`
- Check Azure OpenAI quota
- Use smaller PDFs for testing

### Docker not found

**Problem:** Docker Desktop not installed

**Solution:**
1. Install Docker Desktop: https://www.docker.com/products/docker-desktop
2. Start Docker Desktop
3. Run `.\start_qdrant.ps1`

## 💰 Cost Estimation

**One-time Setup (50 PDFs):**
- Embedding cost: ~$0.60
- Processing time: 2-5 minutes

**Per User Query:**
- Question embedding: ~$0.000001
- GPT answer: ~$0.001
- Total: ~$0.001 per question

**Monthly (1,000 queries):**
- ~$1-2 total

## 🔐 Security

- ✅ `.env` is gitignored (API keys safe)
- ✅ Qdrant runs locally (no data sent to cloud)
- ✅ Azure OpenAI (enterprise-grade security)
- ⚠️ Don't commit PDFs with sensitive data
- ⚠️ Review SOP content before loading

## 🚀 Advanced Usage

### Update SOPs (Add/Remove PDFs)

```powershell
# Add new PDFs to data/sop_documents/

# Reload with --force to recreate collection
python load_sops.py --force
```

### View Qdrant Dashboard

```
http://localhost:6333/dashboard
```

- View collections
- See vector count
- Check storage usage

### Production Deployment

**Use Qdrant Cloud:**
1. Sign up: https://cloud.qdrant.io
2. Create cluster
3. Update `.env`:
   ```env
   QDRANT_URL=https://your-cluster.cloud.qdrant.io
   QDRANT_API_KEY=your_api_key
   ```

**Deploy Streamlit:**
- Streamlit Cloud
- Azure App Service
- AWS EC2

## 📝 License

For internal/educational use.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📞 Support

**Common Issues:**
- Check troubleshooting section
- Review logs: `docker logs qdrant`
- Verify Azure credentials
- Ensure Qdrant is running

**Resources:**
- Qdrant Docs: https://qdrant.tech/documentation/
- LangChain Docs: https://python.langchain.com/
- Azure OpenAI Docs: https://learn.microsoft.com/en-us/azure/ai-services/openai/

---

**Built with ❤️ using LangChain, Qdrant, and Azure OpenAI**

**Architecture: Option A** - Pre-loaded company SOPs with instant answers for all users
