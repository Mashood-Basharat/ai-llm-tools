import streamlit as st
import os
import shutil
import asyncio
from doc_agent import DocsAgent
from llama_index.core.agent.workflow import AgentStream

# ------------------ CONFIG ------------------
DOCS_DIR = "docs"

st.set_page_config(
    page_title="Docs Agent",
    page_icon="🤖",
    layout="centered"
)

# ------------------ SESSION STATE ------------------
if "page" not in st.session_state:
    st.session_state.page = "home"

if "agent_ready" not in st.session_state:
    st.session_state.agent_ready = False

if "messages" not in st.session_state:
    st.session_state.messages = []

# ------------------ HELPERS ------------------
def reset_docs_folder():
    if os.path.exists(DOCS_DIR):
        shutil.rmtree(DOCS_DIR)
    os.makedirs(DOCS_DIR, exist_ok=True)

@st.cache_resource
def get_agent():
    with st.spinner("Initializing agent with uploaded documents..."):
        return DocsAgent()

# ================== HOME PAGE ==================
if st.session_state.page == "home":
    st.title("🤖 Welcome to Docs Agent")
    st.markdown(
        """
        This AI agent answers questions **only from your uploaded documents**.

        ### How it works:
        1. Upload documents (PDF, TXT, MD, etc.)
        2. Click **Start Chat**
        3. Ask questions based on your files
        """
    )

    uploaded_files = st.file_uploader(
        "Upload documents",
        type=["txt", "md", "pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:
        if st.button("📂 Save Documents"):
            reset_docs_folder()

            for file in uploaded_files:
                file_path = os.path.join(DOCS_DIR, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())

            st.success(f"{len(uploaded_files)} document(s) uploaded successfully.")
            st.session_state.agent_ready = True

    if st.session_state.agent_ready:
        if st.button("🚀 Start Chat"):
            st.session_state.page = "chat"
            st.rerun()

# ================== CHAT PAGE ==================
if st.session_state.page == "chat":
    st.title("🤖 Docs Agent Chat")
    st.markdown("Ask questions about your uploaded documents")

    agent = get_agent()

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask a question about your documents..."):
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            placeholder = st.empty()

            async def stream_response():
                handler = agent.agent.run(prompt, ctx=agent.ctx)
                buffer = ""

                async for ev in handler.stream_events():
                    if isinstance(ev, AgentStream):
                        buffer += ev.delta

                await handler

                # Extract only final answer
                if "Answer:" in buffer:
                    final_response = buffer.rsplit("Answer:", 1)[-1].strip()
                else:
                    final_response = buffer.strip()

                # Typing effect
                for i in range(0, len(final_response), 5):
                    placeholder.markdown(final_response[: i + 5] + "▌")
                    await asyncio.sleep(0.01)

                return final_response

            try:
                final_response = asyncio.run(stream_response())
                if not final_response:
                    final_response = "I cannot find this information in the docs provided."
            except Exception as e:
                st.error(f"Error: {e}")
                final_response = "I cannot find this information in the docs provided."

            placeholder.markdown(final_response)

        st.session_state.messages.append(
            {"role": "assistant", "content": final_response}
        )

    # ------------------ SIDEBAR ------------------
    with st.sidebar:
        st.header("About")
        st.markdown("""
        **Docs Agent**
        - RAG-based AI assistant
        - Answers only from your documents
        - Final-answer-only streaming
        """)

        if st.button("🧹 Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

        if st.button("🔄 Upload New Documents"):
            st.session_state.page = "home"
            st.session_state.agent_ready = False
            st.session_state.messages = []
            st.rerun()

        st.markdown("---")
        st.caption(f"Messages: {len(st.session_state.messages)}")
        st.caption("Model: meta-llama/llama-3.2-3b-instruct:free")
