
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

# Load environment variables
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

# Initialize Gemini embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

# Connect to existing ChromaDB
vector_store = Chroma(
    collection_name="flowpilot_knowledge",
    embedding_function=embeddings,
    persist_directory=str(BASE_DIR / "chroma_db")
)


def retrieve_documents(question: str, k: int = 2):
    """Retrieve relevant knowledge base documents."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    return results


# Test retrieval
if __name__ == "__main__":
    question = input("Ask a question about FlowPilot: ")

    documents = retrieve_documents(question)

    print("\nRelevant information found:\n")

    for index, doc in enumerate(documents, start=1):
        print(f"Result {index}:")
        print(doc.page_content)
        print("-" * 50)
