# Chain Types for Document Combination

## Overview
After retrieving relevant chunks from the vector database, we need to combine them and send to the LLM for answer generation. This document explains the **4 chain types** available and when to use each.

---

## Context Window: GPT-4o-mini

**Your Model Limits:**
- **Input Context**: 128,000 tokens (~96,000 words)
- **Output Tokens**: 16,384 tokens
- **Total**: ~128K tokens

**What this means:**
- Can fit 150-200 pages of text
- Can process 50-100 full SOP documents
- Your 3 retrieved chunks (~2,400 tokens) fit easily
- Context window is NOT a bottleneck for your use case

---

## Chain Types Comparison

### 1. **STUFF** 🌟 **RECOMMENDED FOR SOPs**

```env
CHAIN_TYPE=stuff
```

**How it works:**
```
Retrieved Chunks → Stuff into single prompt → LLM → Answer
[Doc1, Doc2, Doc3] → Single Prompt → GPT-4o-mini → Final Answer
```

**Pros:**
- ✅ **Fastest** - Only 1 LLM call
- ✅ **Simplest** - Straightforward implementation
- ✅ **Best coherence** - LLM sees all context at once
- ✅ **Most accurate** - No information loss
- ✅ **Cheapest** - Single API call

**Cons:**
- ❌ Limited by context window (not an issue for you)
- ❌ All docs must fit in one prompt (you only have 3 chunks)

**Performance:**
- **Latency**: ~1-2 seconds
- **API Calls**: 1 completion call
- **Cost**: $0.0015 per query (input) + $0.006 per answer (output)

**Best for:**
- ✅ **SOP compliance chatbots** (your use case!)
- ✅ Small to medium number of chunks (1-10)
- ✅ When context window is not a constraint
- ✅ When speed matters
- ✅ When accuracy is critical

**Why recommended:**
Your retrieval returns only **3 chunks** (~2,400 tokens), which fits easily in GPT-4o-mini's 128K context window. There's no need for complex chaining.

---

### 2. **MAP_REDUCE**

```env
CHAIN_TYPE=map_reduce
MAP_REDUCE_TOKEN_MAX=3000
```

**How it works:**
```
Step 1 (Map): Process each doc independently
Doc1 → LLM → Partial Answer 1
Doc2 → LLM → Partial Answer 2  [Parallel]
Doc3 → LLM → Partial Answer 3

Step 2 (Reduce): Combine partial answers
[Partial1, Partial2, Partial3] → LLM → Final Answer
```

**Pros:**
- ✅ **Handles unlimited docs** - No context limit
- ✅ **Parallel processing** - Can process simultaneously
- ✅ **Reduces hallucination** - Each doc processed independently
- ✅ **Scalable** - Works with 100+ documents

**Cons:**
- ❌ **Multiple LLM calls** - N+1 calls (N=number of docs)
- ❌ **Slower** - 3x-4x slower than stuff
- ❌ **More expensive** - 4x cost (4 API calls for 3 docs)
- ❌ **May lose coherence** - Docs processed in isolation
- ❌ **Information loss** - Partial answers may miss connections

**Performance:**
- **Latency**: ~4-6 seconds (for 3 docs)
- **API Calls**: 4 completion calls (3 map + 1 reduce)
- **Cost**: ~4x more than stuff

**Best for:**
- Many documents (20+)
- When context exceeds 100K tokens
- When parallel processing is possible
- When you have rate limits but high throughput needs

**When NOT to use:**
- ❌ Small number of docs (like your 3 chunks)
- ❌ When speed matters
- ❌ When cost matters
- ❌ When docs need to reference each other

---

### 3. **REFINE**

```env
CHAIN_TYPE=refine
REFINE_VERBOSE=false
```

**How it works:**
```
Step 1: Answer from first doc
Doc1 → LLM → Initial Answer

Step 2: Refine with second doc
Doc2 + Initial Answer → LLM → Refined Answer 1

Step 3: Refine with third doc
Doc3 + Refined Answer 1 → LLM → Final Answer
```

**Pros:**
- ✅ **Iterative refinement** - Builds answer progressively
- ✅ **Maintains context** - Each step sees previous answer
- ✅ **Good for sequential info** - Natural for step-by-step SOPs
- ✅ **Handles unlimited docs** - No context limit

**Cons:**
- ❌ **Sequential processing** - Cannot parallelize
- ❌ **Slowest** - Must wait for each step
- ❌ **Order matters** - Different order = different answer
- ❌ **Later docs favored** - May overwrite good info from earlier docs
- ❌ **Expensive** - N LLM calls (3 calls for 3 docs)

**Performance:**
- **Latency**: ~6-9 seconds (sequential)
- **API Calls**: 3 completion calls (one per doc)
- **Cost**: ~3x more than stuff

**Best for:**
- Documents with hierarchical information
- When order/sequence matters
- Building complex answers incrementally
- When docs build on each other

**When NOT to use:**
- ❌ When speed is important
- ❌ When doc order is arbitrary
- ❌ Small number of independent docs

---

### 4. **MAP_RERANK**

```env
CHAIN_TYPE=map_rerank
```

**How it works:**
```
Step 1: Score each document's answer
Doc1 → LLM → Answer1 + Score: 8/10
Doc2 → LLM → Answer2 + Score: 6/10  [Parallel]
Doc3 → LLM → Answer3 + Score: 9/10

Step 2: Return highest-scoring answer
Return Answer3 (score: 9/10)
```

**Pros:**
- ✅ **Best single answer** - Returns most confident response
- ✅ **Provides scores** - Know confidence level
- ✅ **Parallel processing** - Fast for many docs
- ✅ **Good for noisy data** - Filters out low-quality sources

**Cons:**
- ❌ **Single source only** - Ignores other good information
- ❌ **No synthesis** - Doesn't combine multiple perspectives
- ❌ **Expensive** - N LLM calls
- ❌ **Score extraction issues** - LLM may not format correctly
- ❌ **May miss context** - If best answer is split across docs

**Performance:**
- **Latency**: ~3-4 seconds (parallel)
- **API Calls**: 3 completion calls (one per doc)
- **Cost**: ~3x more than stuff

**Best for:**
- Large number of docs with varying quality
- When you want a single authoritative answer
- When confidence scoring is important
- Deduplication scenarios

**When NOT to use:**
- ❌ When answer requires multiple sources
- ❌ For synthesis/comprehensive answers
- ❌ When all docs are high quality

---

## Comparison Table

| Chain Type | Latency | API Calls | Cost | Accuracy | Use Case |
|------------|---------|-----------|------|----------|----------|
| **STUFF** 🌟 | ⚡ 1-2s | 1 | 💰 1x | ⭐⭐⭐⭐⭐ | **SOP Q&A (3 chunks)** |
| **MAP_REDUCE** | ⏱️ 4-6s | 4 | 💰💰💰💰 4x | ⭐⭐⭐ | Large contexts (20+ docs) |
| **REFINE** | 🐌 6-9s | 3 | 💰💰💰 3x | ⭐⭐⭐⭐ | Sequential/hierarchical |
| **MAP_RERANK** | ⏱️ 3-4s | 3 | 💰💰💰 3x | ⭐⭐⭐ | Best single answer |

---

## Recommendation for Your SOP Chatbot

### **Use STUFF** 🎯

**Why?**

1. **Perfect fit**: Your retrieval returns only 3 chunks (~2,400 tokens)
2. **Context window**: GPT-4o-mini has 128K tokens - you're using <2%
3. **Fastest**: Single LLM call = best user experience
4. **Most accurate**: LLM sees all context simultaneously
5. **Cheapest**: Only 1 API call per query
6. **Simplest**: Less complexity = fewer bugs

**Configuration:**
```env
# .env
CHAIN_TYPE=stuff
SIMILARITY_TOP_K=3
```

**Performance:**
```
Query → Retrieve 3 chunks → Stuff into prompt → GPT-4o-mini → Answer
Total latency: ~1-2 seconds
Total cost: ~$0.008 per query
```

---

## When to Consider Other Chains

### Use **MAP_REDUCE** if:
- You increase `SIMILARITY_TOP_K` to 20+ chunks
- You're processing entire documents (not chunks)
- Context exceeds 100K tokens
- You need parallel processing for speed

### Use **REFINE** if:
- SOPs have strict hierarchical order
- Answer requires building on previous info
- Documents are sequential chapters

### Use **MAP_RERANK** if:
- You have many low-quality sources
- You need confidence scores
- Answer should come from single best source

---

## Token Usage Example

**Your current setup:**
```
Query: "What is the data retention policy?" (~10 tokens)
Retrieved chunks: 3 chunks × 800 chars = 2,400 chars (~600 tokens)
System prompt: ~200 tokens
Chat history: ~100 tokens
-----------------
Total input: ~910 tokens

LLM Response: ~300 tokens
-----------------
Total: ~1,210 tokens
```

**Context window usage: 1,210 / 128,000 = 0.9%** ✅

You're using less than 1% of your context window! **STUFF is perfect.**

---

## Cost Analysis (Azure OpenAI Pricing)

**GPT-4o-mini costs (approximate):**
- Input: $0.15 per 1M tokens
- Output: $0.60 per 1M tokens

**Per query cost:**

| Chain Type | Input Tokens | Output Tokens | Total Cost |
|------------|--------------|---------------|------------|
| **STUFF** | 910 | 300 | **$0.0003** |
| MAP_REDUCE | 3,640 | 1,200 | $0.0013 (4.3x) |
| REFINE | 2,730 | 900 | $0.0010 (3.3x) |
| MAP_RERANK | 2,730 | 900 | $0.0010 (3.3x) |

**For 1,000 queries/day:**
- STUFF: **$0.30/day** = $9/month
- MAP_REDUCE: $1.30/day = $39/month
- REFINE: $1.00/day = $30/month

**Savings: $30/month by using STUFF** 💰

---

## Implementation Code

### Current Implementation (in `rag_chain.py`)

The `SOPChatbot` class now supports all 4 chain types:

```python
from src.utils import DocumentProcessor
from src.rag_chain import SOPChatbot
from src.config import Config

# Set chain type
Config.CHAIN_TYPE = "stuff"  # or "map_reduce", "refine", "map_rerank"

# Create chatbot
processor = DocumentProcessor()
vector_store = processor.load_vector_store()
bot = SOPChatbot(vector_store)

# Ask question
response = bot.ask("What is the data retention policy?")
print(response['answer'])
```

---

## Testing Different Chain Types

```python
# test_chain_types.py
import time
from src.utils import DocumentProcessor
from src.rag_chain import SOPChatbot
from src.config import Config

processor = DocumentProcessor()
vector_store = processor.load_vector_store()

question = "What is the data retention policy?"

for chain_type in ["stuff", "map_reduce", "refine", "map_rerank"]:
    print(f"\n{'='*60}")
    print(f"Testing: {chain_type.upper()}")
    print('='*60)
    
    Config.CHAIN_TYPE = chain_type
    bot = SOPChatbot(vector_store)
    
    start_time = time.time()
    response = bot.ask(question)
    elapsed = time.time() - start_time
    
    print(f"\nLatency: {elapsed:.2f}s")
    print(f"Answer: {response['answer'][:200]}...")
    print(f"Sources: {len(response['source_documents'])}")
```

---

## Advanced: Hybrid Approach

You can combine strategies for best results:

```python
# Use MMR retrieval + STUFF chain (RECOMMENDED)
RETRIEVAL_ALGORITHM=mmr
CHAIN_TYPE=stuff

# This gives you:
# 1. Diverse retrieval (MMR)
# 2. Fast combination (STUFF)
# 3. Best accuracy
# 4. Lowest cost
```

---

## Troubleshooting

### "Context too large" error
→ Reduce `SIMILARITY_TOP_K` or switch to `map_reduce`

### "Answers too slow"
→ Use `stuff` instead of `refine` or `map_reduce`

### "Not synthesizing multiple sources"
→ Don't use `map_rerank`, use `stuff` or `map_reduce`

### "Cost too high"
→ Use `stuff` (single API call)

---

## Summary

**For your SOP Compliance Chatbot:**

✅ **Use STUFF chain**
✅ **Keep retrieval at 3-5 chunks**
✅ **Combine with MMR retrieval for diversity**

This gives you:
- ⚡ Fastest response (~1-2s)
- 💰 Lowest cost ($0.0003/query)
- 🎯 Highest accuracy
- 🔧 Simplest implementation

**Configuration:**
```env
RETRIEVAL_ALGORITHM=mmr
CHAIN_TYPE=stuff
SIMILARITY_TOP_K=3
```

---

## References

- [LangChain Chains Documentation](https://python.langchain.com/docs/modules/chains/)
- [GPT-4o-mini Context Window](https://platform.openai.com/docs/models/gpt-4o-mini)
- [Azure OpenAI Pricing](https://azure.microsoft.com/en-us/pricing/details/cognitive-services/openai-service/)
