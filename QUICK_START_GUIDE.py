"""
QUICK START - USER GUIDE
========================

HOW TO USE THE SOP COMPLIANCE CHATBOT
"""

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                   SOP COMPLIANCE CHATBOT - USER INTERFACE                  ║
║                                                                            ║
║                    🏢 FIRSTSOURCE SOLUTIONS LIMITED                       ║
║                                                                            ║
║              An AI-Powered ChatBot for Company Policy Questions            ║
╚════════════════════════════════════════════════════════════════════════════╝


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 1: START THE APPLICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Command:
$ streamlit run app.py

Expected Output:
> Hint: To rerun the app on file change, press "c" to reconfirm.
> Local URL: http://localhost:8501
> Network URL: http://YOUR_IP:8501

Then open in your browser → http://localhost:8501


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 2: INTERFACE OVERVIEW (What You'll See)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────┬──────────────────────────────────────────┐
│  LEFT SIDEBAR           │  MAIN CHAT AREA                          │
├─────────────────────────┼──────────────────────────────────────────┤
│                         │                                          │
│  📋 SOP Management      │  🏢 Firstsource SOP Compliance Chatbot  │
│                         │                                          │
│  1️⃣ Upload PDFs        │  Welcome! Ask questions about:           │
│     [Upload button]     │  • Leave policies                        │
│     (71 PDFs already)   │  • Code of conduct                       │
│                         │  • Benefits                              │
│  2️⃣ Process Docs       │  • Compliance requirements               │
│     [Load Existing]     │  • HR policies                           │
│     ✅ Index Ready!     │  • Safety procedures                     │
│                         │                                          │
│  3️⃣ Ask Questions      │  ┌──────────────────────────────────┐   │
│                         │  │ Type your question here...       │   │
│  📊 STATISTICS:         │  │                                  │   │
│  • Docs: 71            │  │ [Send] ← Click to submit        │   │
│  • Chunks: 2527        │  └──────────────────────────────────┘   │
│  • Model: MiniLM-L6    │                                          │
│  • Cache: Active       │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   │
│                         │  💬 CONVERSATION HISTORY                │
│                         │                                          │
│                         │  👤 You:                                │
│                         │  "What is the leave policy?"            │
│                         │                                          │
│                         │  🤖 Assistant:                          │
│                         │  The company provides:                  │
│                         │  • Annual Leave: 20-30 days            │
│                         │  • Sick Leave: 10 days                 │
│                         │  • Emergency Leave: As needed           │
│                         │                                          │
│                         │  📄 Sources:                            │
│                         │  [1] Leave Policy 1.1.pdf - Page 2     │
│                         │  [2] Leave Policy 1.0.pdf - Page 1     │
│                         │                                          │
└─────────────────────────┴──────────────────────────────────────────┘


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 3: LOAD THE DOCUMENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

In SIDEBAR, click:
  [✅ Load Existing Index]

This loads the pre-processed SOPs into memory:
  ✓ Loads 71 PDF documents
  ✓ Uses 2527 text chunks
  ✓ Initializes embeddings (semantic search)
  ✓ Ready to answer questions

Status shows: "✅ Documents loaded successfully!"


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 4: ASK QUESTIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

In the MAIN AREA, type your question:

Example Questions:
  ✓ "What is the leave policy?"
  ✓ "Can I work from home?"
  ✓ "What are the anti-bribery policies?"
  ✓ "How do I apply for educational assistance?"
  ✓ "What is the code of conduct?"
  ✓ "How many days of sick leave do I get?"
  ✓ "What is the grievance redressal process?"

Then click [Send] ↓


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 5: GET ANSWERS WITH SOURCES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The chatbot returns:

┌─────────────────────────────────────────────────────────────────┐
│ 🤖 Assistant Response:                                          │
│                                                                 │
│ Based on Leave Policy documents, here's what you need to know: │
│                                                                 │
│ ANNUAL LEAVE:                                                   │
│ • Entitled to 20-30 days per year (based on tenure)            │
│ • Must request 30 days in advance                              │
│ • Manager approval required                                     │
│ • Can carry forward 5 days to next year                        │
│                                                                 │
│ SICK LEAVE:                                                     │
│ • 10 days per year (with medical certificate)                 │
│ • Medical certificate required for > 2 days                    │
│ • Cannot be carried forward                                    │
│                                                                 │
│ EMERGENCY LEAVE:                                                │
│ • Available for unforeseen circumstances                        │
│ • Must inform manager within 24 hours                          │
│ • Limited to 5 days per year                                   │
│                                                                 │
│ 📄 SOURCES CITED:                                              │
│ [1] Leave Policy 1.1.pdf - Pages 2-3                          │
│ [2] Leave Policy 1.0.pdf - Page 4                             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

✨ Each answer includes:
   ✓ Clear, structured information
   ✓ Bullet points for easy reading
   ✓ Source documents cited (with page numbers)
   ✓ Based on actual company SOPs


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 6: FOLLOW-UP QUESTIONS (Conversation Memory)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

After the first answer, you can ask follow-up questions:

👤 You (Follow-up):
"Can I take leave during my probation period?"

🤖 Assistant:
The system remembers the context and answers based on Leave Policy
information + previous conversation context.

Result: Natural conversation flow, not isolated answers!


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
HOW IT WORKS BEHIND THE SCENES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

When you submit a question:

1. 🔍 QUESTION IS CONVERTED TO VECTOR
   Your question → Embedded into numeric format (384 dimensions)
   
2. 🔎 SEARCH IN CHROMADB
   Vector searched in 2527 document chunks
   Top 3-5 most similar chunks retrieved
   
3 📖 CONTEXT ASSEMBLED
   Retrieved chunks + Chat history + Your question combined
   
4 🤖 AI GENERATES RESPONSE
   Azure OpenAI GPT-4o-mini reads the context
   Generates human-like answer
   
5 ✅ SOURCES IDENTIFIED
   System notes which documents were used
   Adds citations to response
   
6 💬 RESPONSE DELIVERED
   Answer shown in chatbox
   Sources displayed below


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
KEY FEATURES
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ FAST SEARCH
   • Searches 2527 document chunks in milliseconds
   • Powered by semantic similarity (Sentence Transformers)
   
✅ ACCURATE ANSWERS
   • Based on actual company policies
   • Sources cited for verification
   
✅ CONVERSATION MEMORY
   • Remembers previous questions
   • Understands context across multiple turns
   
✅ EASY TO USE
   • Simple chat interface
   • No technical knowledge needed
   • Clear answer formatting
   
✅ SOURCE ATTRIBUTION
   • Every answer shows source documents
   • Page numbers included
   • Easy to find original policy documents


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EXAMPLE CONVERSATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Turn 1:
👤 "What is the code of conduct about?"
🤖 "The Code of Conduct covers ethical behavior, compliance..."
   📄 Source: Code-of-Conduct-12.0.pdf

Turn 2:
👤 "Can you give me more details about gifts and entertainment?"
🤖 "According to the policy, gifts over Rs 5000 must be..."
   📄 Source: Anti-bribery-and-Gifts-&-Entertainment-Policy...

Turn 3:
👤 "Who do I report violations to?"
🤖 "Violations should be reported to HR or through the..."
   📄 Source: Global-Grievance-Redressal-Policy...


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TECHNICAL INFO (For Reference)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Components Used:
• Frontend: Streamlit (Python web app)
• Embeddings: Sentence Transformers (all-MiniLM-L6-v2)
• Vector Store: ChromaDB (local file-based)
• LLM: Azure OpenAI GPT-4o-mini
• Document Processing: LangChain
• Storage: Local files (no cloud)

Data Flow:
User Input → Streamlit → Sentence Transformers → ChromaDB → 
LangChain RAG → Azure OpenAI → Response Generation → Streamlit → User


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
QUICK TIPS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 BE SPECIFIC
   Instead of: "Tell me about policies"
   Try: "What is the leave policy?"

💡 ASK FOLLOW-UPS
   The system remembers context, so follow-ups work great!

💡 CHECK CITATIONS
   Always verify the source documents cited

💡 COMPLEX QUESTIONS
   Works best for specific policy questions

💡 COMPLIANCE CHECKING
   Use for employee and manager training


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

That's it! You now know how to use the SOP Compliance Chatbot! 🎉
""")
