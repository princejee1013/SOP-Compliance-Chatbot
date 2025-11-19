"""
Strict Citation-Based RAG Chain for SOP Compliance.
Enforces direct quotes, no hallucinations, structured responses.
Uses Maximal Marginal Relevance (MMR) for diverse document retrieval.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import AzureChatOpenAI
from langchain_core.vectorstores import VectorStore
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from .config import Config
from .utils import DocumentProcessor
from .logger import get_logger

logger = get_logger(__name__)

# ===== STRICT CITATION-BASED PROMPT =====

STRICT_SOP_PROMPT = """You are a STRICT SOP Compliance Assistant.

YOUR TASK: Answer the user's question using ONLY the provided policy documents.

⚠️ CRITICAL - MUST FOLLOW THESE RULES ⚠️
1. **ONE ANSWER ONLY**: Synthesize all relevant info into ONE single response - NEVER list results
2. **USE DIRECT QUOTES**: Every claim needs a quote from the policy document
3. **ALWAYS CITE SOURCE**: Include document name and page for every quote
4. **NO LISTS/FORMATTING**: Do NOT use numbered lists, bullet points, or "Result 1", "Result 2" format
5. **SYNTHESIZE**: Transform raw chunks into a clear, coherent narrative answer
6. **NO RAW TEXT**: Do NOT dump unprocessed document chunks
7. **NO ASSUMPTIONS**: Only state what's explicitly in the documents
8. **NO HALLUCINATIONS**: If info isn't in documents, say so clearly

RESPONSE FORMAT - FOLLOW EXACTLY:

**Your Answer**: [YES/NO/NOT MENTIONED or direct response]

**Policy Reference**: "[Quote from the SOP]"
- Source: [Document Name] (Page [Number])

[If multiple quotes needed]: Additional quote: "[Another quote]"
- Source: [Document Name] (Page [Number])

**How This Answers Your Question**: [2-3 sentence explanation of how the quotes answer the user's question]

⛔ DO NOT VIOLATE:
- Do NOT show multiple results like "Result 1, Result 2, Result 3"
- Do NOT display raw document chunks without explanation
- Do NOT list the same information multiple times
- Do NOT format as separate items or sections

✅ REQUIRED:
- Provide ONE clear answer
- Support with quotes
- Explain the connection
- Be concise and professional

If the answer is NOT in the documents, respond with:
"This information is not provided in the available SOP documents. [Optional: brief explanation of what is covered if relevant]"

REMEMBER: Your response will be shown directly to the user. It must be clear, professional, well-formatted, and provide only ONE synthesized answer based on the policy documents provided."""


class StrictSOPChatbot:
    """
    Strict citation-based SOP chatbot.
    Enforces direct quotes, prevents hallucination.
    """
    
    def __init__(self, vector_store: VectorStore):
        """
        Initialize the strict SOP chatbot.
        
        Args:
            vector_store: Vector store (ChromaDB) containing SOP documents
        """
        self.vector_store = vector_store
        self.chat_history = []
        
        # Initialize Azure OpenAI LLM
        logger.info(f"Initializing AzureChatOpenAI with deployment: {Config.AZURE_OPENAI_DEPLOYMENT_NAME}")
        
        # List of deployments to try - gpt-4o is verified working
        deployments_to_try = [
            Config.AZURE_OPENAI_DEPLOYMENT_NAME,
            "gpt-4o",
            "gpt-4-turbo",
            "gpt-4",
            "gpt-4-32k", 
            "gpt-35-turbo-16k",
            "gpt-35-turbo",
        ]
        
        # Remove duplicates while preserving order
        deployments_to_try = list(dict.fromkeys([d for d in deployments_to_try if d]))
        
        self.llm = None
        self.active_deployment = None
        last_error = None
        
        for i, deployment in enumerate(deployments_to_try, 1):
            try:
                logger.info(f"[{i}/{len(deployments_to_try)}] Trying deployment: {deployment}")
                llm_candidate = AzureChatOpenAI(
                    azure_deployment=deployment,
                    openai_api_version=Config.AZURE_OPENAI_API_VERSION,
                    azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
                    api_key=Config.AZURE_OPENAI_API_KEY,
                    temperature=0.1
                )
                
                # Don't validate - just accept the first one that initializes
                self.llm = llm_candidate
                self.active_deployment = deployment
                logger.info(f"✅ Successfully initialized with deployment: {deployment}")
                break
            except Exception as e:
                last_error = e
                logger.warning(f"Deployment '{deployment}' failed: {type(e).__name__}: {str(e)[:100]}")
                continue
        
        if self.llm is None:
            error_msg = f"Could not initialize LLM. Tried {len(deployments_to_try)} deployments: {deployments_to_try}. Last error: {last_error}"
            logger.error(error_msg)
            raise RuntimeError(error_msg)
        
        if self.llm is None:
            logger.error(f"Failed all deployment attempts. Last error: {last_error}")
            raise Exception(f"Could not initialize LLM with any deployment. Last error: {last_error}")
        
        # Create prompt template with strict system prompt
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", STRICT_SOP_PROMPT),
            ("human", """RETRIEVED POLICY DOCUMENTS:
---
{context}
---

QUESTION: {question}

CHAT HISTORY (for context only):
{chat_history}

Provide your answer following the exact format specified. Start with the direct quote.""")
        ])
        
        # Create chain
        self.chain = self.prompt_template | self.llm | StrOutputParser()
    
    def answer(self, question: str) -> Dict[str, Any]:
        """
        Answer a question using strict citation-based RAG with MMR retrieval.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with 'answer', 'sources', and 'question'
        """
        # Retrieve relevant documents using MMR helper (Maximal Marginal Relevance)
        # MMR balances relevance with diversity to avoid duplicate/similar chunks
        # Using k=2 to get only the most relevant chunks for synthesis
        try:
            retrieved_docs = DocumentProcessor.search_similar_documents(
                self.vector_store,
                question,
                k=2,
                fetch_k=15
            )
        except Exception as e:
            logger.error(f"Error during MMR search: {e}")
            return {
                "answer": f"Error retrieving documents: {str(e)}",
                "sources": [],
                "question": question,
                "error": True
            }
        
        if not retrieved_docs:
            return {
                "answer": "No relevant SOP documents found for this query.",
                "sources": [],
                "question": question,
                "error": True
            }
        
        # Additional deduplication: Remove chunks with very similar content
        unique_docs = []
        seen_content_hashes = set()
        
        for doc in retrieved_docs:
            # Normalize content for comparison (lowercase, strip)
            normalized = doc.page_content.lower().strip()
            # Create a hash of first 500 chars to detect duplicates
            content_hash = hash(normalized[:500])
            
            if content_hash not in seen_content_hashes:
                seen_content_hashes.add(content_hash)
                unique_docs.append(doc)
        
        # Only use unique docs for context
        retrieved_docs = unique_docs
        
        if not retrieved_docs:
            return {
                "answer": "No relevant SOP documents found after deduplication.",
                "sources": [],
                "question": question,
                "error": True
            }
        
        # Format context: Include document reference and chunk ID for traceability
        context_parts = []
        for idx, doc in enumerate(retrieved_docs, 1):
            file_name = doc.metadata.get('file_name', 'Unknown_Document')
            page = doc.metadata.get('page', doc.metadata.get('page_label', 'N/A'))
            chunk_id = doc.metadata.get('chunk_id', 'unknown')
            
            # Format: Clean document reference with metadata
            context_parts.append(
                f"Document: {file_name} (Page {page})\n{doc.page_content}"
            )
            
            # Debug log sample content from first chunk
            if idx == 1:
                sample = doc.page_content[:100].replace('\n', ' ')
                logger.debug(f"First retrieved chunk via MMR: {sample}...")
        
        context = "\n---\n".join(context_parts)
        
        # Format chat history (for context, not for generating response)
        chat_history_str = ""
        if self.chat_history:
            chat_history_str = "\n".join([
                f"Q: {msg['question']}\nA: {msg['answer']}"
                for msg in self.chat_history[-3:]  # Last 3 turns only
            ])
        else:
            chat_history_str = "No previous conversation"
        
        # Invoke chain with strict prompt
        try:
            answer_text = self.chain.invoke({
                "context": context,
                "chat_history": chat_history_str,
                "question": question
            })
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error generating response: {error_msg}")
            
            # Check for deployment not found error
            if "404" in error_msg or "DeploymentNotFound" in error_msg:
                answer_text = f"❌ Azure OpenAI deployment '{self.active_deployment}' not found. Please check your Azure configuration and deployment name."
            else:
                answer_text = f"Error generating response: {error_msg}"
            return {
                "answer": answer_text,
                "sources": [],
                "question": question,
                "error": True
            }
        
        # Extract sources with metadata - use chunk_id for deduplication
        sources = []
        seen = set()
        for doc in retrieved_docs:
            file_name = doc.metadata.get('file_name', 'Unknown Document')
            page = doc.metadata.get('page', doc.metadata.get('page_label', 'Unknown'))
            chunk_id = doc.metadata.get('chunk_id', 'unknown')
            
            if isinstance(page, int):
                page = str(page)
            
            # Use chunk_id as unique key to ensure no duplicate chunks in sources
            if chunk_id not in seen:
                seen.add(chunk_id)
                sources.append({
                    "file": file_name,
                    "page": page,
                    "chunk_id": chunk_id,
                    "content_preview": doc.page_content[:100]
                })
        
        logger.info(f"MMR search returned {len(retrieved_docs)} unique docs after dedup, {len(sources)} unique sources for: {question[:50]}...")
        
        # Store in chat history
        self.chat_history.append({
            "question": question,
            "answer": answer_text,
            "sources": sources
        })
        
        return {
            "answer": answer_text,
            "sources": sources,
            "question": question,
            "error": False
        }
    
    def ask(self, question: str) -> Dict[str, Any]:
        """Alias for answer method for compatibility."""
        return self.answer(question)
    
    def clear_memory(self):
        """Clear chat history."""
        self.chat_history = []
    
    def get_chat_history(self) -> List[Dict[str, Any]]:
        """Get chat history."""
        return self.chat_history


def create_sop_chatbot(vector_store: VectorStore, with_memory: bool = True) -> StrictSOPChatbot:
    """
    Factory function to create SOP chatbot.
    
    Args:
        vector_store: ChromaDB vector store
        with_memory: Whether to include conversation memory (always True for strict mode)
        
    Returns:
        Initialized strict SOP chatbot
    """
    return StrictSOPChatbot(vector_store)


def format_chat_response(response: Dict[str, Any]) -> str:
    """
    Format chatbot response for display.
    
    Args:
        response: Response dict from chatbot
        
    Returns:
        Formatted string for display with proper styling
    """
    # Display the answer as-is (it's already formatted by the LLM)
    formatted = response['answer']
    
    # Add sources section if available
    if response.get('sources'):
        formatted += "\n\n---\n**📚 SOURCE DOCUMENTS:**\n"
        for i, source in enumerate(response['sources'], 1):
            formatted += f"{i}. {source['file']} — Page {source['page']}\n"
    
    return formatted


def format_documents_for_display(documents: List[Document]) -> str:
    """Format documents for display in UI."""
    result = ""
    for i, doc in enumerate(documents, 1):
        file_name = doc.metadata.get('file_name', 'Unknown')
        page = doc.metadata.get('page', '?')
        result += f"\n**[{i}] {file_name} (Page {page})**\n"
        result += f"```\n{doc.page_content[:300]}...\n```\n"
    return result
