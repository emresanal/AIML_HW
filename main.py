import streamlit as st
from src import ingestion, rag_pipeline, document_manager, config


# Helper functions

def add_message(role: str, content: str):
    st.session_state.messages.append({
        "role": role,
        "content": content
    })


def user_says(content: str):
    add_message("user", content)


def assistant_says(content: str):
    add_message("assistant", content)


def render_messages():
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])


# Page configuration

st.set_page_config(
    page_title="Document Analysis & QA",
    layout="wide"
)


# Session state initialization

if "messages" not in st.session_state:
    st.session_state.messages = []
    assistant_says("How can I help you today?")


# UI layout

left_column, right_column = st.columns([2, 1])

with st.sidebar:
    st.header("Retrieval Settings")

    use_reranking = st.toggle(
        "Enable Reranking",
        value=config.USE_RERANKING
    )

    top_k = st.slider(
        "Top-K",
        min_value=1,
        max_value=10,
        value=config.TOP_K
    )

    rerank_candidates = st.slider(
        "Reranking Candidates",
        min_value=10,
        max_value=30,
        value=config.RERANK_CANDIDATES,
        disabled=not use_reranking
    )

# Chat interface

with left_column:
    st.header("Chat")

    chat_box = st.container(height=500, border=True)

    prompt = st.chat_input("Ask a question...")

    if prompt and prompt.strip():
        question = prompt.strip()
        user_says(question)

        try:
            with st.spinner("Analyzing documents..."):
                response = rag_pipeline.answer_question(
                    question,
                    top_k=top_k,
                    use_reranking=use_reranking,
                    rerank_candidates=rerank_candidates
                )

            assistant_says(response)

        except Exception as e:
            st.error(f"Failed to generate response: {e}")

    with chat_box:
        render_messages()


# Document management interface

with right_column:
    st.header("Document Management")

    uploaded_files = st.file_uploader(
        "Select a document",
        type=["pdf", "jpg", "jpeg", "png"],
        accept_multiple_files=True
    )
    
    if st.button("Upload", disabled=not uploaded_files):
        processed_count = 0

        for file in uploaded_files:
            try:
                with st.spinner(f"Processing {file.name}..."):
                    ingestion.ingest_document(
                        file.name,
                        file.getvalue()
                    )

                processed_count += 1

            except Exception as e:
                st.error(f"Failed to process {file.name}: {e}")
                st.exception(e)

        st.success(
            f"{processed_count}/{len(uploaded_files)} documents processed."
        )

    with st.expander("Manage Documents"):
        confirm_delete = st.checkbox("Confirm deletion of all documents")

        if st.button("Delete All Documents", disabled=not confirm_delete):
            try:
                document_manager.delete_all_documents()
                st.success("All documents deleted.")

            except Exception as e:
                st.error(f"Failed to delete documents: {e}")