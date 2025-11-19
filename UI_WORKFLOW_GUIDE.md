"""
SOP COMPLIANCE CHATBOT - USER INTERFACE WORKFLOW GUIDE
======================================================

This document explains how users interact with the Streamlit application
at the UI level, step by step.
"""

# ============================================================================
# ARCHITECTURE OVERVIEW
# ============================================================================
"""
┌─────────────────────────────────────────────────────────────────────────┐
│                        STREAMLIT WEB APPLICATION                         │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                          USER INTERFACE                           │  │
│  │                                                                    │  │
│  │  SIDEBAR (Left)           │      MAIN AREA (Right)               │  │
│  │  ─────────────────        │      ──────────────────               │  │
│  │  • Upload PDFs            │      • Chat Interface                 │  │
│  │  • Process Docs           │      • Question Input                 │  │
│  │  • Load Index             │      • Response Display               │  │
│  │  • Settings               │      • Source Documents               │  │
│  │  • Statistics             │      • Citation Information           │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
"""

# ============================================================================
# STEP-BY-STEP USER WORKFLOW
# ============================================================================

"""
STEP 1: USER OPENS THE APPLICATION
───────────────────────────────────────────────────────────────────────────

Command: streamlit run app.py
URL: http://localhost:8501

Screen appears with:
┌──────────────────────────────────────────────────────────────────┐
│  [SIDEBAR]              [MAIN AREA]                             │
│                                                                   │
│  📋 SOP Management      │  🏢 Firstsource SOP Compliance         │
│                         │     Chatbot                            │
│  1️⃣ Upload SOP Docs   │                                         │
│     [Upload PDF files]  │  Welcome! This chatbot helps you       │
│     Drag & drop zone    │  understand company policies.          │
│                         │                                         │
│  2️⃣ Create Index      │  Features:                              │
│     [Process Documents] │  • 71 SOP documents loaded             │
│     [Load Existing]     │  • 2527 document chunks                │
│                         │  • Fast semantic search                │
│  3️⃣ Ask Questions     │  • Source citations                     │
│     (appears once docs  │                                         │
│      are loaded)        │                                         │
│                         │                                         │
│  📊 Statistics          │                                         │
│     • Docs: 71          │                                         │
│     • Chunks: 2527      │                                         │
│     • Embeddings: Ready │                                         │
└──────────────────────────────────────────────────────────────────┘
"""

# ============================================================================
# STEP 2: UPLOAD SOP DOCUMENTS (Optional - Already Done)
# ============================================================================

"""
If uploading new PDFs:

┌──────────────────────────────────────────────────────────────────┐
│  [SIDEBAR]                                                       │
│                                                                   │
│  📋 SOP Management                                              │
│                                                                   │
│  1️⃣ Upload SOP Docs                                            │
│     ┌────────────────────────────────────────────────────────┐  │
│     │ Drag PDF files here or click to upload                 │  │
│     │                                                         │  │
│     │ [Select Files]  ← Click to browse                      │  │
│     └────────────────────────────────────────────────────────┘  │
│                                                                   │
│     📄 71 PDF(s) in document library                           │
│     (Shows files uploaded)                                      │
└──────────────────────────────────────────────────────────────────┘

User Action: Click "Select Files" → Choose PDF → Click "Open"
Result: ✅ Saved X file(s)
        • filename1.pdf
        • filename2.pdf
"""

# ============================================================================
# STEP 3: PROCESS/LOAD DOCUMENTS
# ============================================================================

"""
┌──────────────────────────────────────────────────────────────────┐
│  [SIDEBAR]                                                       │
│                                                                   │
│  2️⃣ Create Vector Index                                        │
│                                                                   │
│     [🔄 Process Documents]  ← Click to embed & index            │
│                                                                   │
│     OR                                                            │
│                                                                   │
│     [✅ Load Existing Index] ← Use pre-processed embeddings    │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘

OPTION A: Click "Process Documents"
  → Shows: ⏳ Processing documents...
  → Loads 71 PDFs
  → Splits into 2527 chunks
  → Generates embeddings (using Sentence Transformers)
  → Stores in ChromaDB
  → Status: ✅ Documents processed successfully!
  
OPTION B: Click "Load Existing Index"
  → Loads pre-processed embeddings from ChromaDB
  → Faster (no re-processing needed)
  → Status: ✅ Existing index loaded!
"""

# ============================================================================
# STEP 4: MAIN INTERFACE - ASK QUESTIONS
# ============================================================================

"""
Once documents are loaded, the main area shows:

┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  📚 Ask a Question About SOPs                                │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ What are the company policies regarding...             │ │
│  │                                                         │ │
│  │ [Send] ← Button to submit question                     │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                                │
│  ─────────────────────────────────────────────────────────   │
│                                                                │
│  💬 CHAT HISTORY                                              │
│                                                                │
│  👤 User:                                                     │
│  "What is the leave policy?"                                 │
│                                                                │
│  🤖 Assistant:                                                │
│  Based on the Leave Policy documents, here are the key       │
│  points:                                                      │
│                                                                │
│  ✅ Annual Leave: 20-30 days per year                       │
│  ✅ Sick Leave: 10 days per year                            │
│  ✅ Emergency Leave: As per company policy                  │
│  ✅ Approval: Manager approval required                     │
│                                                                │
│  📄 SOURCES (Cited Documents):                               │
│  [1] Leave Policy 1.1.pdf - Page 2                          │
│  [2] Leave Policy 1.0.pdf - Page 1                          │
│                                                                │
│  ─────────────────────────────────────────────────────────   │
│                                                                │
│  👤 User:                                                     │
│  "What about maternity benefits?"                            │
│                                                                │
│  🤖 Assistant:                                                │
│  [Previous answer + new question in conversation]            │
│                                                                │
└────────────────────────────────────────────────────────────────┘
"""

# ============================================================================
# STEP 5: INTERACTION FLOW (BEHIND THE SCENES)
# ============================================================================

"""
What happens when user submits a question:

┌─────────────────────────────────────────────────────────────────────┐
│ 1. USER TYPES QUESTION                                              │
│    "What is the alcohol and substance abuse policy?"               │
│                                                                     │
│ 2. USER CLICKS [Send]                                              │
│                                                                     │
│ 3. QUESTION IS EMBEDDED                                            │
│    ↓                                                                 │
│    Sentence Transformers converts question to vector (384 dims)    │
│                                                                     │
│ 4. SEMANTIC SEARCH IN CHROMADB                                     │
│    ↓                                                                 │
│    Find 3-5 most relevant document chunks (by similarity)          │
│    Results: "Alcohol and Substance Abuse Policy" chunks            │
│                                                                     │
│ 5. RETRIEVED DOCS SENT TO LLM                                      │
│    ↓                                                                 │
│    Azure OpenAI GPT-4o-mini receives:                             │
│    - Retrieved context (relevant SOP chunks)                       │
│    - User question                                                 │
│    - Chat history (for context)                                    │
│                                                                     │
│ 6. LLM GENERATES RESPONSE                                          │
│    ↓                                                                 │
│    GPT-4o-mini reads retrieved docs + history                     │
│    Generates answer in conversational format                       │
│                                                                     │
│ 7. RESPONSE DISPLAYED WITH CITATIONS                              │
│    ↓                                                                 │
│    User sees:                                                       │
│    ✅ Answer to their question                                    │
│    ✅ Source documents cited                                       │
│    ✅ Page numbers where info found                                │
│                                                                     │
│ 8. CONVERSATION CONTINUES                                          │
│    ↓                                                                 │
│    User can ask follow-up questions                                │
│    System remembers previous conversation context                  │
└─────────────────────────────────────────────────────────────────────┘
"""

# ============================================================================
# SIDEBAR FEATURES
# ============================================================================

"""
SIDEBAR SHOWS USEFUL INFORMATION:

┌─────────────────────────────────────┐
│  📊 STATISTICS                      │
│                                     │
│  • Total Documents: 71              │
│  • Total Chunks: 2527               │
│  • Embedding Model: MiniLM-L6-v2    │
│  • Vector Store: ChromaDB           │
│  • Chat Model: GPT-4o-mini          │
│                                     │
│  ⚡ PERFORMANCE                     │
│  • Embedding Time: ~2 mins (first)  │
│  • Query Time: ~2 seconds           │
│  • Cache Status: Active             │
│                                     │
│  🎯 RETRIEVAL SETTINGS              │
│  • Algorithm: MMR (default)         │
│  • Top-K Results: 3-5 chunks        │
│  • Similarity Threshold: 0.3         │
│                                     │
│  🔧 ADVANCED OPTIONS                │
│  • Chat Memory: Enabled             │
│  • Context Window: 4K tokens        │
│  • Temperature: 0.1 (focused)       │
│                                     │
└─────────────────────────────────────┘
"""

# ============================================================================
# EXAMPLE USER INTERACTIONS
# ============================================================================

"""
EXAMPLE 1: HR Policy Question
────────────────────────────────

User Input:
"What are the steps for employee onboarding?"

System Process:
1. Searches ChromaDB for relevant chunks
2. Retrieves: "Global Admin & Facility Policy", "Internal Mobility"
3. Sends to GPT-4o-mini with context
4. Generates structured response

Response:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
According to company policies, employee onboarding involves:

1. Pre-Joining Phase (Before Start Date)
   • Background verification
   • Document collection
   • System access provisioning
   
2. Onboarding Day
   • Office tour and orientation
   • IT equipment setup
   • HR policies review
   • Induction training
   
3. Post-Joining Phase (First 30 days)
   • Buddy assignment
   • Department induction
   • Role-specific training
   • Manager 1:1 meetings

📄 Source Documents:
[1] Global-Admin-Facility-Policy-Ver1.1.pdf - Page 15
[2] Internal-Mobility-Policy-1.0.pdf - Page 8
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


EXAMPLE 2: Compliance Question
──────────────────────────────

User Input:
"Can employees use social media at work?"

System Process:
1. Searches for "social media" and "workplace"
2. Retrieves: Social Media Policies
3. Context sent to LLM

Response:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Per the Social Media Policy:

✅ ALLOWED:
• Business-related professional networking
• Company-approved social media accounts
• Communicating during breaks
• Using social media for work projects

❌ NOT ALLOWED:
• Accessing during work hours for personal use
• Sharing confidential company information
• Making negative comments about the company
• Violating company reputation on personal accounts

⚠️ RESTRICTIONS:
• Monitor work/personal account boundaries
• Ensure compliance with data privacy
• Report any security incidents

📄 Source Documents:
[1] Firstsource_Social-Media-Policy-Feb20-2024.pdf - Page 1
[2] US-Social-Media-Policy-V2.1-Oct2023.pdf - Page 2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


EXAMPLE 3: Multi-Turn Conversation
──────────────────────────────────

Turn 1:
User: "What is the leave policy?"
Bot: [Provides leave policy details + sources]

Turn 2:
User: "Can I take unpaid leave?"
Bot: [Answers based on leave policy context + remembers turn 1]
     [System uses chat memory to maintain context]

Turn 3:
User: "How do I apply for it?"
Bot: [Provides application process from same context]
     [Conversation flows naturally with memory]
"""

# ============================================================================
# KEY UI COMPONENTS
# ============================================================================

"""
COMPONENT BREAKDOWN:

1. HEADER
   ━━━━━━━━━━
   Shows app title, icon, and brief description
   
2. SIDEBAR (Left Panel)
   ━━━━━━━━━━━━━━━━━━
   • Upload controls
   • Processing buttons
   • Statistics dashboard
   • Settings and options
   
3. MAIN CHAT AREA (Right Panel)
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━
   • Welcome message
   • Chat input field
   • Chat history display
   • Source citations
   • Expandable sections for details
   
4. FOOTER
   ━━━━━━━
   • Session statistics
   • Response time
   • Number of sources retrieved
"""

# ============================================================================
# TECHNICAL FLOW (For Reference)
# ============================================================================

"""
┌─────────────┐
│   USER      │
│   (Browser) │
└──────┬──────┘
       │ Types question
       │
       ▼
┌─────────────────────────────────┐
│    STREAMLIT APP (UI)           │
│  • Input field                  │
│  • Display chat                 │
│  • Show citations               │
└──────┬──────────────────────────┘
       │ Sends question
       │
       ▼
┌─────────────────────────────────┐
│  SENTENCE TRANSFORMERS          │
│  (Embedding Model)              │
│  • all-MiniLM-L6-v2            │
│  • Converts text to vector      │
└──────┬──────────────────────────┘
       │ Query vector (384 dims)
       │
       ▼
┌─────────────────────────────────┐
│  CHROMADB (Vector Store)        │
│  • Stores 2527 embeddings       │
│  • Performs similarity search    │
│  • Returns top-K results        │
└──────┬──────────────────────────┘
       │ Retrieved chunks + metadata
       │
       ▼
┌─────────────────────────────────┐
│  RAG CHAIN (LangChain)          │
│  • Combines chunks + question    │
│  • Creates prompt               │
│  • Sends to LLM                 │
└──────┬──────────────────────────┘
       │ Formatted prompt
       │
       ▼
┌─────────────────────────────────┐
│  AZURE OPENAI (GPT-4o-mini)     │
│  • Reads context                │
│  • Generates response           │
│  • Uses chat memory             │
└──────┬──────────────────────────┘
       │ Generated answer
       │
       ▼
┌─────────────────────────────────┐
│  STREAMLIT APP (UI)             │
│  • Display response             │
│  • Show citations               │
│  • Add to chat history          │
└──────┬──────────────────────────┘
       │ Display to user
       │
       ▼
┌─────────────┐
│   USER      │
│   (Browser) │
│   Sees      │
│   Response  │
└─────────────┘
"""

# ============================================================================
# SUMMARY
# ============================================================================

"""
HOW THE APPLICATION WORKS FOR USERS:

1. START: User opens streamlit app (http://localhost:8501)

2. SETUP: Click "Load Existing Index" to load pre-processed SOPs

3. INTERACT: User types a question about company policies

4. SEARCH: System finds relevant documents automatically

5. ANSWER: GPT-4o-mini generates an answer with sources cited

6. CONTEXT: System remembers conversation history

7. CONTINUE: User can ask follow-up questions

8. CITE: Every answer shows which documents were used

Result: Users can quickly find answers to SOP questions with
        citations to actual policy documents.
"""
