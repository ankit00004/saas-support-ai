
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document

# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
DOCUMENT_PATH = BASE_DIR / "knowledge_base" / "documents" / "saas_faq.md"
CHROMA_PATH = BASE_DIR / "chroma_db"
COLLECTION_NAME = "flowpilot_knowledge"

# Check API key
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in .env")

# Read knowledge base
if not DOCUMENT_PATH.exists():
    raise FileNotFoundError(f"Document not found: {DOCUMENT_PATH}")

text = DOCUMENT_PATH.read_text(encoding="utf-8")

document = Document(
    page_content=text,
    metadata={"source": "saas_faq.md"}
)

# Split document into smaller chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=80
)

chunks = text_splitter.split_documents([document])

print("Document loaded successfully.")
print(f"Total chunks created: {len(chunks)}")

# Initialize Gemini embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

# Remove the old collection to avoid duplicate or outdated chunks
client = chromadb.PersistentClient(path=str(CHROMA_PATH))

try:
    client.delete_collection(name=COLLECTION_NAME)
    print("Old ChromaDB collection deleted.")
except ValueError:
    print("No existing collection found.")

# Store updated document embeddings
vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=str(CHROMA_PATH),
    collection_name=COLLECTION_NAME,
    client=client
)

print("Knowledge base successfully updated in ChromaDB!")
print(f"Database location: {CHROMA_PATH}")
