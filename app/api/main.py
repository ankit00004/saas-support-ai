
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.agents.support_agent import process_support_request

from app.database.tickets import (
    create_ticket,
    get_all_tickets
)

from app.database.conversations import (
    initialize_conversations,
    create_conversation,
    save_message,
    get_conversation_history,
    conversation_exists
)


# Initialize FastAPI
app = FastAPI(
    title="FlowPilot AI Customer Support",
    description="AI-powered SaaS customer support API",
    version="1.0.0"
)


# Initialize conversation database
@app.on_event("startup")
def startup():
    initialize_conversations()


# Request models
class ChatRequest(BaseModel):
    question: str
    conversation_id: str | None = None
    customer_email: str = ""


class TicketRequest(BaseModel):
    customer_email: str
    category: str
    description: str


# Health check
@app.get("/")
def home():
    return {
        "message": "FlowPilot AI Customer Support API is running"
    }


# AI Chat with persistent conversation memory
@app.post("/chat")
def chat(request: ChatRequest):

    question = request.question.strip()
    customer_email = request.customer_email.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    if customer_email and "@" not in customer_email:
        raise HTTPException(
            status_code=400,
            detail="Invalid email address"
        )

    # Create or retrieve conversation
    conversation_id = request.conversation_id

    if not conversation_id:

        conversation_id = create_conversation(
            customer_email=customer_email
        )

        history = []

    else:

        if not conversation_exists(conversation_id):
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )

        history = get_conversation_history(
            conversation_id
        )

    # Detect email submission retry for an existing escalation
    is_ticket_retry = (
        bool(customer_email)
        and len(history) >= 2
        and history[-2]["role"] == "user"
        and history[-2]["content"] == question
        and history[-1]["role"] == "assistant"
    )

    # Avoid duplicating the original question in history
    if is_ticket_retry:
        agent_history = history[:-2]
    else:
        agent_history = history

    # Process using LangGraph
    result = process_support_request(
        question=question,
        customer_email=customer_email,
        chat_history=agent_history
    )

    # Save new customer message
    if not is_ticket_retry:
        save_message(
            conversation_id,
            "user",
            question
        )

    # Prepare response
    answer = result["answer"]

    if result["ticket_id"]:
        answer = (
            "Your support ticket has been created. "
            f"Ticket ID: {result['ticket_id']}. "
            f"Category: {result['category']}. "
            "Status: Open."
        )

    # Save AI response
    save_message(
        conversation_id,
        "assistant",
        answer
    )

    response = {
        "conversation_id": conversation_id,
        "question": question,
        "answer": answer,
        "needs_human": result["needs_human"],
        "ticket_created": bool(result["ticket_id"]),
        "ticket_id": result["ticket_id"],
        "category": result["category"]
    }

    if result["needs_human"] and not customer_email:
        response["message"] = (
            "Please provide your registered email "
            "to create a support ticket."
        )

    return response


# Retrieve previous conversation
@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: str):

    if not conversation_exists(conversation_id):
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return {
        "conversation_id": conversation_id,
        "messages": get_conversation_history(
            conversation_id
        )
    }


# Create support ticket manually
@app.post("/tickets")
def create_support_ticket(request: TicketRequest):

    if "@" not in request.customer_email:
        raise HTTPException(
            status_code=400,
            detail="Invalid email address"
        )

    if (
        not request.category.strip()
        or not request.description.strip()
    ):
        raise HTTPException(
            status_code=400,
            detail="Category and description are required"
        )

    ticket_id = create_ticket(
        customer_email=request.customer_email,
        category=request.category.strip(),
        description=request.description.strip()
    )

    return {
        "message": "Support ticket created successfully",
        "ticket_id": ticket_id,
        "status": "Open"
    }


# Get all support tickets
@app.get("/tickets")
def get_tickets():

    return {
        "tickets": get_all_tickets()
    }


# Get individual support ticket
@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: str):

    tickets = get_all_tickets()

    for ticket in tickets:

        if ticket["ticket_id"] == ticket_id:
            return ticket

    raise HTTPException(
        status_code=404,
        detail="Ticket not found"
    )
