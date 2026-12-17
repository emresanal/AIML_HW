import streamlit as st
from src import document_manager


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


# Chat interface

with left_column:
    st.header("Chat")

    chat_box = st.container(height=500, border=True)

    prompt = st.chat_input("Ask a question...")

    if prompt and prompt.strip():
        question = prompt.strip()

        user_says(question)

        response = "Your question has been received."

        assistant_says(response)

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
        for file in uploaded_files:
            # Save document
            file_path = document_manager.save_document(file.name, file.getvalue())
            st.write(file_path)
            # Parse document (future implementation)
        assistant_says(str(len(uploaded_files)) + " documents uploaded.")

    with st.expander("Manage Documents"):
        st.write("No documents available.")