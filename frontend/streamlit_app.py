import streamlit as st
import requests
import json
import os
from urllib.parse import urlparse
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up API base URL and authorization token
API_BASE_URL = "http://localhost:8000/api/v1"
AUTH_TOKEN = os.getenv("AUTH_TOKEN") 

# Set up the Streamlit page
st.set_page_config(page_title="Document AI System", layout="wide")
st.title("AI-Powered Document Question Answering")
st.markdown("Enter a URL or upload a document, then ask a natural language question about its content.")

def download_file_from_url(url, folder="data"):
    """Downloads a file from a URL and saves it to a specified folder."""
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        parsed_url = urlparse(url)
        file_name = os.path.basename(parsed_url.path)
        
        if not file_name:
            file_name = "downloaded_file.pdf"
        
        file_path = os.path.join(folder, file_name)
        os.makedirs(folder, exist_ok=True)
        
        with open(file_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return file_path
    except Exception as e:
        st.error(f"Error downloading file from URL: {e}")
        return None

# Use session state to persist data across reruns
if "document_path" not in st.session_state:
    st.session_state.document_path = None
if "processing_complete" not in st.session_state:
    st.session_state.processing_complete = False

def handle_upload_or_download(path):
    st.session_state.document_path = path
    st.session_state.processing_complete = True
    st.success("Document processed and ready for questions! ✅")

# --- UI for Document Upload/Download ---
st.header("1. Upload or Download Document")
source_option = st.radio("Choose source:", ("Upload a file", "Enter a URL"))

if source_option == "Upload a file":
    uploaded_file = st.file_uploader("Upload a PDF or DOCX file", type=["pdf", "docx"])
    if uploaded_file and not st.session_state.processing_complete:
        with st.spinner("Processing file..."):
            file_path = os.path.join("data", uploaded_file.name)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            handle_upload_or_download(file_path)

else:
    document_url = st.text_input("Enter the document URL:")
    if st.button("Download and Process from URL"):
        with st.spinner("Downloading file..."):
            downloaded_path = download_file_from_url(document_url)
            if downloaded_path:
                handle_upload_or_download(downloaded_path)

# --- UI for Querying ---
if st.session_state.processing_complete:
    st.header("2. Ask a Question")
    query = st.text_area("Enter your question:", height=100)

    if st.button("Get Answer"):
        if not query:
            st.warning("Please enter a question.")
        else:
            with st.spinner("Processing your request..."):
                try:
                    payload = {
                        "query": query,
                        "document_path": st.session_state.document_path
                    }
                    headers = {
                        "Authorization": f"Bearer {AUTH_TOKEN}",
                        "Content-Type": "application/json"
                    }
                    response = requests.post(f"{API_BASE_URL}/query", json=payload, headers=headers)
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success("Decision Found! 🚀")
                        st.subheader("Decision Summary")
                        st.json(data)
                        st.subheader("Justification")
                        st.markdown(data['Justification'])
                    else:
                        st.error(f"Error from API: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"An unexpected error occurred: {e}")