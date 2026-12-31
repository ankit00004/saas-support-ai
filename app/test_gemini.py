
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables
load_dotenv()

# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
    temperature=0.2
)

# Send first message
response = llm.invoke(
    "You are a SaaS customer support assistant. "
    "Introduce yourself in two sentences."
)

print("\nGemini Response:")
print(response.content)
