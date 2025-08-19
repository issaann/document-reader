import os
import json
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from .retriever import DocumentRetriever
from .reasoner import get_llm_response
from .utils import get_document_text

load_dotenv()
app = FastAPI(title="Document AI API", version="1.0")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class QueryRequest(BaseModel):
    query: str
    document_path: str

class QueryResponse(BaseModel):
    Decision: str
    Amount: float
    Justification: str

def authenticate_token(token: str = Depends(oauth2_scheme)):
    if token != os.getenv("AUTH_TOKEN"):
        raise HTTPException(status_code=401, detail="Invalid authentication token")
    return token

@app.post("/api/v1/query", response_model=QueryResponse)
async def process_query(request: QueryRequest, auth_token: str = Depends(authenticate_token)):
    """
    Processes a query against a specified document and returns a structured decision.
    """
    try:
        document_text = get_document_text(request.document_path)
        retriever = DocumentRetriever(document_text)
        retrieved_docs = retriever.retrieve_documents(request.query)
        llm_response_str = get_llm_response(request.query, retrieved_docs)
        
        response_data = json.loads(llm_response_str)
        return response_data
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))