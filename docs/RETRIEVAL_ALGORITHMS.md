# Retrieval Algorithms Guide

## Overview
This document explains the different retrieval algorithms available in the SOP Compliance Chatbot and when to use each one.

---

## Available Algorithms

### 1. **Similarity Search** (Default - Fastest)
```env
RETRIEVAL_ALGORITHM=similarity
```

**How it works:**
- Uses cosine similarity between query embedding and document embeddings
- Returns top-k most similar chunks
- No filtering or post-processing

**Pros:**
- ✅ Fastest performance
- ✅ Simple and reliable
- ✅ Good for most use cases

**Cons:**
- ❌ May return redundant chunks from same section
- ❌ No quality filtering

**Best for:**
- General Q&A
- When speed is critical
- Small document collections

---

### 2. **MMR (Maximal Marginal Relevance)** 🌟 RECOMMENDED
```env
RETRIEVAL_ALGORITHM=mmr
MMR_LAMBDA=0.5        # Balance: 0=diverse, 1=relevant
MMR_FETCH_K=20        # Candidates to consider
```

**How it works:**
- Fetches more candidates (fetch_k=20)
- Balances relevance AND diversity
- Avoids returning multiple chunks from same section
- Returns top-k diverse + relevant results

**Pros:**
- ✅ Diverse results (no redundancy)
- ✅ Better coverage across multiple SOPs
- ✅ Still fast (minimal overhead)
- ✅ Configurable relevance vs diversity

**Cons:**
- ❌ Slightly slower than pure similarity
- ❌ May skip highly relevant but similar chunks

**Best for:**
- ✅ **SOP compliance chatbots** (this use case!)
- Large document collections
- When you want diverse perspectives
- Avoiding repetitive answers

**Configuration guide:**
```
MMR_LAMBDA = 0.0  → Maximum diversity (may sacrifice relevance)
MMR_LAMBDA = 0.5  → Balanced (RECOMMENDED)
MMR_LAMBDA = 1.0  → Maximum relevance (like similarity search)
```

---

### 3. **Similarity Score Threshold**
```env
RETRIEVAL_ALGORITHM=similarity_score_threshold
SCORE_THRESHOLD=0.7   # Minimum score (0.0-1.0)
```

**How it works:**
- Retrieves chunks only if similarity score > threshold
- Filters out low-quality matches
- May return fewer than k results

**Pros:**
- ✅ Quality guarantee (only high-confidence matches)
- ✅ Prevents irrelevant results
- ✅ Good for strict compliance requirements

**Cons:**
- ❌ May return too few results if threshold is high
- ❌ Unpredictable number of results
- ❌ Requires tuning threshold per dataset

**Best for:**
- High-stakes compliance checks
- When "I don't know" is better than guessing
- Well-defined, specific queries

**Threshold guidelines:**
```
SCORE_THRESHOLD = 0.5  → Lenient (more results)
SCORE_THRESHOLD = 0.7  → Balanced (RECOMMENDED)
SCORE_THRESHOLD = 0.9  → Strict (fewer results)
```

---

### 4. **Contextual Compression** (Slowest, Highest Quality)
```env
RETRIEVAL_ALGORITHM=compression
```

**How it works:**
- Retrieves more chunks initially (k*2)
- Uses LLM to extract ONLY relevant sentences
- Compresses results to remove noise
- Extra LLM call per query

**Pros:**
- ✅ Highest precision (removes irrelevant parts)
- ✅ Reduces token usage in final prompt
- ✅ Better answers for complex questions

**Cons:**
- ❌ **Slowest** (extra LLM call)
- ❌ **Higher cost** (additional API calls)
- ❌ May lose important context

**Best for:**
- Complex multi-part questions
- When token limits are a concern
- Production systems with high accuracy needs
- When cost is not an issue

---

## Comparison Table

| Algorithm | Speed | Accuracy | Diversity | Cost | Use Case |
|-----------|-------|----------|-----------|------|----------|
| **Similarity** | ⚡⚡⚡ | ⭐⭐ | ⭐ | 💰 | General Q&A |
| **MMR** 🌟 | ⚡⚡ | ⭐⭐⭐ | ⭐⭐⭐ | 💰 | **SOP Compliance** |
| **Score Threshold** | ⚡⚡⚡ | ⭐⭐⭐ | ⭐⭐ | 💰 | Strict compliance |
| **Compression** | ⚡ | ⭐⭐⭐⭐ | ⭐⭐ | 💰💰💰 | Complex queries |

---

## Recommendation for SOP Chatbot

### **Use MMR** (Maximal Marginal Relevance)

**Why?**
1. **Avoids redundancy**: Won't return 3 chunks from the same SOP section
2. **Better coverage**: Pulls from multiple SOPs for comprehensive answers
3. **Fast enough**: Minimal overhead compared to similarity search
4. **Balanced**: Good relevance + diversity trade-off

**Configuration:**
```env
RETRIEVAL_ALGORITHM=mmr
MMR_LAMBDA=0.5
MMR_FETCH_K=20
SIMILARITY_TOP_K=3
```

---

## Not Implemented (Yet)

### **Self-Query Retriever**
- Requires structured metadata (e.g., department, date, SOP_type)
- LLM extracts filters from natural language query
- Example: "Show me SOPs for HR from 2024"

**Why not yet:**
- Requires metadata schema definition
- Current SOPs may not have consistent metadata
- Can be added later if needed

### **Ensemble Retriever**
- Combines multiple retrieval strategies
- Example: BM25 (keyword) + Vector (semantic)
- Best of both worlds

**Why not yet:**
- Adds complexity
- MMR already provides good results
- Can be added if MMR is insufficient

---

## How to Switch Algorithms

1. **Edit your `.env` file:**
```env
RETRIEVAL_ALGORITHM=mmr  # Change this value
```

2. **Restart the application:**
```bash
streamlit run app.py
```

3. **Test with a question:**
```
Q: What are the data retention policies?
```

4. **Compare results** from different algorithms

---

## Performance Impact

### Query Latency (approximate)

```
Similarity:        ~200ms
MMR:              ~250ms  (+25%)
Score Threshold:   ~200ms
Compression:       ~800ms  (+300%, extra LLM call)
```

### API Costs

```
Similarity:        1 embedding call + 1 completion call
MMR:              1 embedding call + 1 completion call (same)
Score Threshold:   1 embedding call + 1 completion call (same)
Compression:       1 embedding call + 2 completion calls (2x cost)
```

---

## Troubleshooting

### "Not getting diverse results"
→ Switch to MMR with `MMR_LAMBDA=0.3`

### "Getting irrelevant results"
→ Use `similarity_score_threshold` with `SCORE_THRESHOLD=0.75`

### "Need better precision"
→ Try `compression` (but expect slower performance)

### "Too slow"
→ Use `similarity` (default)

---

## Testing Different Algorithms

Run this test script:

```python
# test_retrievers.py
from src.utils import DocumentProcessor
from src.rag_chain import SOPChatbot
from src.config import Config

# Test query
question = "What is the data retention policy?"

# Test each algorithm
for algo in ["similarity", "mmr", "similarity_score_threshold"]:
    print(f"\n{'='*60}")
    print(f"Testing: {algo}")
    print('='*60)
    
    Config.RETRIEVAL_ALGORITHM = algo
    processor = DocumentProcessor()
    vector_store = processor.load_vector_store()
    bot = SOPChatbot(vector_store)
    
    response = bot.ask(question)
    print(f"\nAnswer: {response['answer'][:200]}...")
    print(f"\nSources: {len(response['source_documents'])} documents")
```

---

## References

- [LangChain Retrievers Documentation](https://python.langchain.com/docs/modules/data_connection/retrievers/)
- [MMR Algorithm Paper](https://www.cs.cmu.edu/~jgc/publication/The_Use_MMR_Diversity_Based_LTMIR_1998.pdf)
- [Qdrant Search Documentation](https://qdrant.tech/documentation/concepts/search/)
