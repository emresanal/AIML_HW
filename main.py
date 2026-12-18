import streamlit as st
from src import document_manager
from src import pdf_parser
from src import image_parser
from src import chunker
from src import embedding
from src import retriever
import numpy as np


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

        try:
            with st.spinner("Searching documents..."):
                all_chunks, all_embeddings = retriever.load_index()

                results = retriever.retrieve(
                    question,
                    all_chunks,
                    all_embeddings,
                    top_k=3
                )

            if not results:
                assistant_says("No documents available for retrieval.")

            else:
                for result in results:
                    assistant_says(
                        f"Source: {result['filename']}\n\n"
                        f"Page: {result['page_number']}\n\n"
                        f"Similarity: {result['score']:.4f}\n\n"
                        f"{result['text']}"
                    )

        except Exception as e:
            st.error(f"Retrieval failed: {e}")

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
        uploaded_count = 0
        parsed_count = 0

        for file in uploaded_files:
            # Save document
            try:
                file_path = document_manager.save_document(
                    file.name,
                    file.getvalue()
                )

                #st.write(file_path)
                uploaded_count = uploaded_count + 1

                # Parse document
                extension = file_path.suffix.lower()

                if extension == ".pdf":
                    parsed_document = pdf_parser.parse_pdf(file_path)

                elif extension in [".jpg", ".jpeg", ".png"]:
                    parsed_document = image_parser.parse_image(file_path)
                    
                else:
                    raise ValueError(f"Unsupported file type: {extension}")

                document_manager.save_extracted_data(file_path.name, parsed_document)

                chunks = chunker.chunk_document(parsed_document)
                document_manager.save_chunks(file_path.name, chunks)

                embeddings = embedding.embed_chunks(chunks)
                document_manager.save_embeddings(file_path.name, embeddings)

                parsed_count = parsed_count + 1

            except Exception as e:
                st.error(f"Failed to process {file.name}: {e}")
            
        st.success(str(uploaded_count) + " documents uploaded, " + str(parsed_count) + " documents parsed.")

    with st.expander("Manage Documents"):
        st.write("No documents available.")