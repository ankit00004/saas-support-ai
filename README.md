# FlowPilot – AI-Powered Customer Support System

FlowPilot is an AI-powered SaaS customer support application that helps customers resolve common queries through a conversational AI assistant. It uses Retrieval-Augmented Generation (RAG) to provide knowledge-base-based answers and automatically escalates unresolved issues by creating support tickets.

## Features

- **AI-Powered Chatbot:** Answers customer questions using Google Gemini.
- **Retrieval-Augmented Generation (RAG):** Retrieves relevant information from a custom knowledge base using ChromaDB.
- **Context-Aware Conversations:** Maintains conversation history and understands follow-up questions.
- **Human Support Escalation:** Detects requests requiring human assistance.
- **Automatic Ticket Creation:** Creates support tickets with unique ticket IDs.
- **Ticket Management:** Stores and retrieves support tickets using SQLite.
- **Interactive Dashboard:** Displays support tickets and their statuses.
- **REST API:** Provides backend functionality through FastAPI.

## Tech Stack

| Category               | Technologies         |
| ---------------------- | -------------------- |
| Programming Language   | Python               |
| LLM                    | Google Gemini        |
| AI Framework           | LangChain, LangGraph |
| Vector Database        | ChromaDB             |
| Backend                | FastAPI              |
| Frontend               | Streamlit            |
| Database               | SQLite               |
| Embeddings             | Gemini Embeddings    |
| Environment Management | Python dotenv        |

## Project Structure

```text
saas-support-ai/
│
├── app/
│   ├── agents/
│   │   └── support_agent.py
│   ├── api/
│   │   └── main.py
│   ├── database/
│   │   ├── tickets.py
│   │   └── conversations.py
│   └── rag/
│       ├── answer.py
│       ├── ingest.py
│       └── retrieve.py
│
├── frontend/
│   └── app.py
│
├── knowledge_base/
│   └── documents/
│       └── saas_faq.md
│
├── data/
├── chroma_db/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ankit00004/saas-support-ai.git
cd saas-support-ai
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
```

Replace the placeholder with your Google Gemini API key.

### 5. Ingest the Knowledge Base

```bash
python -m app.rag.ingest
```

This processes the knowledge-base document, generates embeddings and stores them in ChromaDB.

### 6. Start the FastAPI Backend

```bash
uvicorn app.api.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit Frontend

Open another terminal and run:

```bash
streamlit run frontend/app.py
```

Open the local URL displayed in the terminal.

## API Endpoints

| Method | Endpoint                           | Description                   |
| ------ | ---------------------------------- | ----------------------------- |
| GET    | `/`                                | API health check              |
| POST   | `/chat`                            | Chat with AI support          |
| GET    | `/conversations/{conversation_id}` | Retrieve conversation history |
| GET    | `/tickets`                         | Retrieve all support tickets  |
| POST   | `/tickets`                         | Create a support ticket       |
| GET    | `/tickets/{ticket_id}`             | Retrieve a specific ticket    |

## How It Works

1. Customer submits a question through the Streamlit interface.
2. FastAPI processes the request.
3. Conversation history helps understand follow-up questions.
4. ChromaDB retrieves relevant knowledge-base documents.
5. Google Gemini generates a contextual answer.
6. LangGraph manages the support workflow and escalation logic.
7. If human support is required, the customer provides their registered email.
8. A support ticket is created and stored in SQLite.
9. The ticket appears in the support dashboard.

## Future Improvements

- User authentication and role-based access control.
- Admin dashboard for support agents.
- Ticket assignment and status management.
- Cloud deployment.
- Automated email notifications.
- Improved retrieval accuracy and evaluation.

## Author

**Ankit Bhardwaj**

GitHub: [ankit00004](https://github.com/ankit00004)
