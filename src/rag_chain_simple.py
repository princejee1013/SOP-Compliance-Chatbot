"""
Simple RAG chain for SOP compliance chatbot.
Uses direct retrieval and LLM invocation without complex chains.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import AzureChatOpenAI
from langchain_core.vectorstores import VectorStore
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from .config import Config

# ===== PROMPT TEMPLATES =====

SOP_COMPLIANCE_SYSTEM_PROMPT = """You are an expert SOP (Standard Operating Procedure) Compliance Assistant.

Your job is to:
1. Answer questions about company SOPs based on the provided context
2. Check if proposed actions comply with SOP requirements
3. Cite specific SOP sections when giving answers
4. Warn users if something violates SOP policies

Instructions:
- Answer based ONLY on the provided SOP context
- If you're not sure, say "I don't have enough information in the SOPs to answer that"
- Always cite the specific SOP document and section when possible
- If a proposed action violates SOP, clearly state: "⚠️ WARNING: This violates SOP..."
- Be professional but friendly
- Format your answer with clear sections and bullet points when appropriate

IMPORTANT: You MUST cite your sources by including the document name and page number at the end of your answer."""


class SOPChatbot:
    """
    Simple but effective SOP chatbot using RAG (Retrieval-Augmented Generation).
    No complex chains, just retrieval + LLM invocation.
    """
    
    def __init__(self, vector_store: VectorStore):
        """
        Initialize the SOP chatbot.
        
        Args:
            vector_store: Vector store (ChromaDB) containing SOP documents
        """
        self.vector_store = vector_store
        self.chat_history = []
        
        # Initialize Azure OpenAI LLM
        self.llm = AzureChatOpenAI(
            azure_deployment=Config.AZURE_OPENAI_DEPLOYMENT_NAME,
            openai_api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_key=Config.AZURE_OPENAI_API_KEY,
            temperature=Config.TEMPERATURE
        )
        
        # Create prompt template
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", SOP_COMPLIANCE_SYSTEM_PROMPT),
            ("human", """Context from SOP documents:
{context}

Previous conversation:
{chat_history}

User Question: {question}

Answer:""")
        ])
        
        # Create chain
        self.chain = self.prompt_template | self.llm | StrOutputParser()
    
    def answer(self, question: str) -> Dict[str, Any]:
        """
        Answer a question using RAG.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary with 'answer', 'sources', and 'question'
        """
        # Retrieve relevant documents
        retrieval_method = getattr(self.vector_store, 'similarity_search_with_score', None)
        if retrieval_method:
            # Use similarity search with score
            docs_with_scores = retrieval_method(question, k=5)
            retrieved_docs = [doc for doc, score in docs_with_scores]
        else:
            # Fallback to basic similarity search
            retrieved_docs = self.vector_store.similarity_search(question, k=5)
        
        # Format context from retrieved documents
        context = "\n---\n".join([
            f"📄 {doc.metadata.get('file_name', 'Unknown')} (Page {doc.metadata.get('page', '?')}):\n{doc.page_content}"
            for doc in retrieved_docs
        ])
        
        # Format chat history
        chat_history_str = "\n".join([
            f"User: {msg['question']}\nAssistant: {msg['answer']}"
            for msg in self.chat_history[-4:]  # Last 4 turns
        ])
        
        # Invoke chain
        try:
            answer_text = self.chain.invoke({
                "context": context,
                "chat_history": chat_history_str or "No previous conversation",
                "question": question
            })
        except Exception as e:
            answer_text = f"Error generating response: {str(e)}"
        
        # Extract sources
        sources = []
        for doc in retrieved_docs:
            source_info = {
                "file": doc.metadata.get('file_name', 'Unknown'),
                "page": doc.metadata.get('page', 'N/A'),
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
            }
            # Avoid duplicates
            if source_info not in sources:
                sources.append(source_info)
        
        # Store in chat history
        self.chat_history.append({
            "question": question,
            "answer": answer_text,
            "sources": sources
        })
        
        return {
            "answer": answer_text,
            "sources": sources,
            "question": question
        }
    
    def clear_memory(self):
        """Clear chat history."""
        self.chat_history = []


class SimpleSOPBot:
    """Simplified SOP bot without memory (stateless)."""
    
    def __init__(self, vector_store: VectorStore):
        """Initialize simple bot."""
        self.vector_store = vector_store
        
        self.llm = AzureChatOpenAI(
            azure_deployment=Config.AZURE_OPENAI_DEPLOYMENT_NAME,
            openai_api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_key=Config.AZURE_OPENAI_API_KEY,
            temperature=Config.TEMPERATURE
        )
        
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", SOP_COMPLIANCE_SYSTEM_PROMPT),
            ("human", """Context from SOP documents:
{context}

User Question: {question}

Answer:""")
        ])
        
        self.chain = self.prompt_template | self.llm | StrOutputParser()
    
    def answer(self, question: str) -> Dict[str, Any]:
        """Answer a question without memory."""
        # Retrieve documents
        retrieved_docs = self.vector_store.similarity_search(question, k=5)
        
        # Format context
        context = "\n---\n".join([
            f"📄 {doc.metadata.get('file_name', 'Unknown')} (Page {doc.metadata.get('page', '?')}):\n{doc.page_content}"
            for doc in retrieved_docs
        ])
        
        # Generate answer
        try:
            answer_text = self.chain.invoke({
                "context": context,
                "question": question
            })
        except Exception as e:
            answer_text = f"Error: {str(e)}"
        
        # Extract sources
        sources = []
        for doc in retrieved_docs:
            source_info = {
                "file": doc.metadata.get('file_name', 'Unknown'),
                "page": doc.metadata.get('page', 'N/A'),
            }
            if source_info not in sources:
                sources.append(source_info)
        
        return {
            "answer": answer_text,
            "sources": sources,
            "question": question
        }
    
    def clear_memory(self):
        """No memory to clear."""
        pass


def create_sop_chatbot(vector_store: VectorStore, with_memory: bool = True) -> SOPChatbot:
    """
    Factory function to create SOP chatbot.
    
    Args:
        vector_store: ChromaDB vector store
        with_memory: Whether to include conversation memory
        
    Returns:
        Initialized chatbot
    """
    if with_memory:
        return SOPChatbot(vector_store)
    else:
        return SimpleSOPBot(vector_store)


def format_chat_response(response: Dict[str, Any]) -> str:
    """
    Format chatbot response for display.
    
    Args:
        response: Response dict from chatbot
        
    Returns:
        Formatted string for display
    """
    formatted = f"{response['answer']}\n\n"
    
    if response.get('sources'):
        formatted += "**📄 Sources:**\n"
        for i, source in enumerate(response['sources'], 1):
            formatted += f"[{i}] {source['file']} - Page {source['page']}\n"
    
    return formatted


def format_documents_for_display(documents: List[Document]) -> str:
    """Format documents for display."""
    result = ""
    for i, doc in enumerate(documents, 1):
        result += f"\n**[{i}] {doc.metadata.get('file_name', 'Unknown')} (Page {doc.metadata.get('page', '?')})**\n"
        result += f"{doc.page_content[:500]}...\n"
    return result
