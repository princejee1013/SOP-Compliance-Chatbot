"""
🏢 SOP Compliance Chatbot
A Streamlit application for querying and checking compliance with Standard Operating Procedures.
"""

import streamlit as st
from pathlib import Path

# Import our modules
from src.config import Config
from src.utils import DocumentProcessor
from src.rag_chain import create_sop_chatbot


# ===== CACHING FOR PERFORMANCE =====
@st.cache_resource
def get_processor():
    """Cache the DocumentProcessor to avoid reinitializing on every run."""
    return DocumentProcessor()


def load_vector_store():
    """Load the vector store (not cached - re-load on demand)."""
    processor = get_processor()
    return processor.load_vector_store()


def create_chatbot(vector_store):
    """Create chatbot instance (not cached - re-create on demand)."""
    if vector_store is None:
        return None
    return create_sop_chatbot(vector_store, with_memory=True)


# ===== PAGE CONFIGURATION =====
st.set_page_config(
    page_title=Config.PAGE_TITLE,
    page_icon=Config.PAGE_ICON,
    layout=Config.LAYOUT,
    initial_sidebar_state="expanded"
)


# ===== SESSION STATE INITIALIZATION =====
def init_session_state():
    """Initialize session state variables."""
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'vector_store' not in st.session_state:
        st.session_state.vector_store = None
    if 'documents_loaded' not in st.session_state:
        st.session_state.documents_loaded = False
    if 'app_initialized' not in st.session_state:
        st.session_state.app_initialized = False
    if 'last_query' not in st.session_state:
        st.session_state.last_query = ""
    
    # AUTO-LOAD ON FIRST RUN
    if not st.session_state.app_initialized:
        st.session_state.app_initialized = True
        try:
            vector_store = load_vector_store()
            if vector_store:
                st.session_state.vector_store = vector_store
                st.session_state.documents_loaded = True
                st.session_state.chatbot = create_chatbot(vector_store)
        except:
            pass


# ===== SIDEBAR =====
def render_sidebar():
    """Render the sidebar with controls."""
    st.sidebar.title("📋 SOP Management")
    
    # Document Upload Section
    st.sidebar.header("1️⃣ Upload New SOPs")
    
    uploaded_files = st.sidebar.file_uploader(
        "Upload PDF files",
        type=['pdf'],
        accept_multiple_files=True,
        help="Upload SOP documents in PDF format"
    )
    
    if uploaded_files:
        save_dir = Path(Config.DOCS_DIR)
        save_dir.mkdir(parents=True, exist_ok=True)
        
        saved_files = []
        for uploaded_file in uploaded_files:
            file_path = save_dir / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            saved_files.append(uploaded_file.name)
        
        st.sidebar.success(f"✅ Saved {len(saved_files)} file(s)")
    
    # Process Documents Section
    st.sidebar.header("2️⃣ Process Documents")
    
    col_reload, col_force = st.sidebar.columns(2)
    
    with col_reload:
        if st.button("🔄 Load Existing Index", use_container_width=True):
            try:
                st.sidebar.info("Loading vector store...")
                vector_store = load_vector_store()
                
                if vector_store:
                    st.session_state.vector_store = vector_store
                    st.session_state.documents_loaded = True
                    st.session_state.chatbot = create_chatbot(vector_store)
                    st.sidebar.success("✅ Index loaded successfully!")
                else:
                    st.sidebar.error("No vector store found. Please process documents first.")
            except Exception as e:
                st.sidebar.error(f"Error loading index: {str(e)}")
    
    with col_force:
        if st.button("⚡ Re-Process All", use_container_width=True):
            try:
                processor = get_processor()
                vector_store = processor.create_vector_store(
                    force_reload=True,
                    force_rechunk=True
                )
                st.session_state.vector_store = vector_store
                st.session_state.documents_loaded = True
                st.session_state.chatbot = create_chatbot(vector_store)
                st.sidebar.success("✅ Documents reprocessed!")
            except Exception as e:
                st.sidebar.error(f"Error: {str(e)}")
    
    # Clear Chat Section
    st.sidebar.header("3️⃣ Chat Management")
    if st.sidebar.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        if st.session_state.chatbot:
            st.session_state.chatbot.clear_memory()
        st.sidebar.success("Chat cleared!")
        st.rerun()
    
    # Divider
    st.sidebar.divider()
    
    # Additional Features in Sidebar
    st.sidebar.header("🔍 Tools")
    
    tools_tab = st.sidebar.radio("Select a tool:", ["Chat Only", "Search Documents", "Document Stats", "About"])
    
    if tools_tab == "Search Documents":
        st.sidebar.subheader("Search SOP Documents")
        st.sidebar.info("💡 Find relevant sections in your SOP documents.")
        
        search_query = st.sidebar.text_input("Enter search terms:")
        
        if search_query and st.session_state.vector_store:
            with st.sidebar.spinner("Searching..."):
                # Use MMR search for more diverse results
                try:
                    results = DocumentProcessor.search_similar_documents(
                        st.session_state.vector_store,
                        search_query,
                        k=3,  # Limit to 3 results to reduce noise
                        fetch_k=10
                    )
                except:
                    # Fallback to basic similarity search
                    results = st.session_state.vector_store.similarity_search(search_query, k=3)
                
                if results:
                    st.sidebar.success(f"Found {len(results)} relevant sections")
                    
                    for i, doc in enumerate(results, 1):
                        file_name = doc.metadata.get('file_name', 'Unknown Document')
                        page = doc.metadata.get('page', doc.metadata.get('page_label', 'N/A'))
                        chunk_id = doc.metadata.get('chunk_id', 'unknown')
                        
                        with st.sidebar.expander(f"📄 Result {i}: {file_name}"):
                            st.markdown(f"**Document:** {file_name}")
                            st.markdown(f"**Page:** {page}")
                            st.markdown(f"**Chunk ID:** {chunk_id}")
                            st.markdown(f"**Content:**")
                            st.text_area("", value=doc.page_content, height=100, disabled=True, key=f"search_result_{i}")
                else:
                    st.sidebar.warning("No results found for that search.")
    
    elif tools_tab == "Document Stats":
        st.sidebar.subheader("Document Statistics")
        
        docs_dir = Path(Config.DOCS_DIR)
        pdf_files = list(docs_dir.glob("*.pdf"))
        
        col1, col2 = st.sidebar.columns(2)
        
        with col1:
            st.metric("Total PDF Files", len(pdf_files))
        
        with col2:
            if pdf_files:
                total_size = sum(f.stat().st_size for f in pdf_files)
                st.metric("Total Size", f"{total_size / 1024 / 1024:.2f} MB")
        
        if pdf_files:
            st.markdown("**Files:**")
            for pdf_file in pdf_files:
                size_kb = pdf_file.stat().st_size / 1024
                st.text(f"• {pdf_file.name} ({size_kb:.1f} KB)")
    
    elif tools_tab == "About":
        st.sidebar.subheader("About This Application")
        st.sidebar.markdown("""
        **🏢 SOP Compliance Assistant**
        
        This application helps you:
        - 📖 Query company SOPs
        - ✅ Check compliance
        - 🔍 Search procedures
        - 💬 Get context-aware answers
        
        **Technology:**
        - 🤖 OpenAI GPT-4o-mini
        - 🦜 LangChain RAG
        - 📚 ChromaDB
        - 🎨 Streamlit
        """)
    
    # Status indicator
    st.sidebar.divider()
    st.sidebar.header("📊 Status")
    
    if st.session_state.documents_loaded and st.session_state.chatbot:
        st.sidebar.success("✅ Ready to chat - SOPs loaded!")
        if st.session_state.vector_store:
            try:
                count = st.session_state.vector_store._collection.count()
                st.sidebar.info(f"📚 {count} document chunks indexed")
            except:
                pass
    else:
        st.sidebar.warning("⏳ Loading SOPs...")


# ===== MAIN CHAT INTERFACE =====
def render_chat_interface():
    """Render the main chat interface with ChatGPT-style layout."""
    st.title("🏢 SOP Compliance Assistant")
    st.markdown("Ask any question related to SOPs. I will answer using the uploaded documents.")

    # Create main content area with chat history always visible
    st.divider()
    
    # Display chat history in scrollable area
    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_history:
            st.info("💬 No conversations yet. Start by asking a question below!")
        else:
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Display sources under assistant messages in expander
                    if message["role"] == "assistant" and message.get("sources"):
                        with st.expander("📚 View Sources"):
                            for i, source in enumerate(message["sources"], 1):
                                st.markdown(f"**[{i}]** {source['file']} — Page {source['page']}")

    st.divider()
    
    # Chat input at bottom (always visible)
    col1, col2 = st.columns([1, 0.12])
    
    with col1:
        user_input = st.chat_input(
            "Ask your SOP question..." if st.session_state.documents_loaded else "Please load documents first (see sidebar)",
            key="chat_input",
            disabled=not st.session_state.documents_loaded
        )
    
    with col2:
        if st.session_state.chat_history and st.button("🔄", help="Clear conversation", use_container_width=True):
            st.session_state.chat_history = []
            if st.session_state.chatbot:
                st.session_state.chatbot.clear_memory()
            st.rerun()

    # Process input
    if user_input and user_input.strip() and st.session_state.documents_loaded:
        # Check if this is a new query
        if user_input != st.session_state.last_query:
            st.session_state.last_query = user_input
            
            # Add user message to history first
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_input
            })

            # Display user message immediately
            with st.chat_message("user"):
                st.markdown(user_input)

            # Generate bot response
            with st.chat_message("assistant"):
                try:
                    if st.session_state.chatbot is None:
                        st.error("❌ Chatbot not initialized. Please load documents first.")
                        if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
                            st.session_state.chat_history.pop()
                        st.stop()
                    
                    message_placeholder = st.empty()
                    
                    with st.spinner("Thinking..."):
                        response = st.session_state.chatbot.ask(user_input)

                    # Display synthesized answer
                    message_placeholder.markdown(response["answer"])

                    # Save to chat history with sources
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response["answer"],
                        "sources": response.get("sources", [])
                    })

                    # Show sources in expander
                    if response.get("sources"):
                        with st.expander("📚 View Sources"):
                            for i, source in enumerate(response["sources"], 1):
                                st.markdown(f"**[{i}]** {source['file']} — Page {source['page']}")
                
                except Exception as e:
                    st.error(f"❌ Error getting response: {str(e)}")
                    # Remove user message if error occurred
                    if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
                        st.session_state.chat_history.pop()


# ===== MAIN APP =====
def main():
    """Main application entry point."""
    # Initialize session state
    init_session_state()
    
    # Render sidebar
    render_sidebar()
    
    # Render main chat interface
    render_chat_interface()
    
    # Footer
    st.divider()
    st.caption("🏢 SOP Compliance Assistant | Built with Streamlit, LangChain & OpenAI")


if __name__ == "__main__":
    main()
