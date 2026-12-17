import streamlit as st

st.set_page_config(
    page_title="Document Analysis & QA",
    layout="wide"
)

left_column, right_column = st.columns([2, 1])

if "messages" not in st.session_state:
    st.session_state.messages = []

with left_column:
    st.header("Chat")

    chat_box = st.container(height=500, border=True)

    with chat_box:
        with st.chat_message("user"):
            st.write("Hello!")

        with st.chat_message("assistant"):
            st.write("How can I help you?")

    prompt = st.chat_input("Ask a question...")

    if prompt:
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        with chat_box:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
    

with right_column:
    st.header("Document Management")
    uploaded_file = st.file_uploader(
    "Select a document",
    type=["pdf", "jpg", "jpeg", "png"],
    accept_multiple_files=True)

    with st.expander("Manage Documents"):
        st.write("No documents available.")