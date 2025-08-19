from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
import json

def get_llm_chain():
    """Creates a LangChain LLMChain with the GPT-4 model."""
    llm = ChatOpenAI(model_name="gpt-4-turbo-preview", temperature=0.0)

    prompt_template = """
    You are an expert at analyzing complex documents.
    User Query: "{query}"

    Relevant Clauses from Document:
    "{retrieved_documents}"
    
    Based ONLY on the provided clauses, determine the following:
    1.  **Decision**: Is the query request "Approved," "Rejected," or "Undetermined"?
    2.  **Amount**: If applicable, specify a monetary amount. Otherwise, state 0.
    3.  **Justification**: Explain your decision clearly, citing the exact clause(s) from the "Relevant Clauses" section that support your decision.

    Your final output MUST be a valid JSON object with the following structure:
    {{
      "Decision": "string",
      "Amount": "number",
      "Justification": "string"
    }}
    """
    prompt = PromptTemplate(template=prompt_template, input_variables=["query", "retrieved_documents"])
    
    return LLMChain(prompt=prompt, llm=llm)

def get_llm_response(query: str, retrieved_docs: str):
    """Combines the query and retrieved documents and gets a response from the LLM."""
    llm_chain = get_llm_chain()
    response = llm_chain.invoke({"query": query, "retrieved_documents": retrieved_docs})
    
    return response['text']