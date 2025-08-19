import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document

class DocumentRetriever:
    def __init__(self, document_text: str):
        self.vector_store = self._create_vector_store(document_text)

    def _create_vector_store(self, text_content: str):
        """Splits text into chunks, embeds them, and creates a FAISS vector store."""
        documents = [Document(page_content=text_content)]
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)
        
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        vector_store = FAISS.from_documents(chunks, embeddings)
        
        print(f"Vector store created with {len(chunks)} chunks.")
        return vector_store
        
    def retrieve_documents(self, query: str):
        """Performs a semantic search to find the most relevant document chunks."""
        docs = self.vector_store.similarity_search(query, k=4)
        return "\n\n---\n\n".join([doc.page_content for doc in docs])