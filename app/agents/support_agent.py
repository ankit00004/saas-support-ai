
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.rag.answer import get_answer
from app.database.tickets import create_ticket


# Support agent state
class SupportState(TypedDict):
    question: str
    answer: str
    needs_human: bool
    customer_email: str
    ticket_id: str
    category: str
    chat_history: list


# Generate AI response
def answer_node(state: SupportState):

    answer = get_answer(
        question=state["question"],
        chat_history=state["chat_history"]
    )

    return {"answer": answer}


# Detect human escalation
def escalation_node(state: SupportState):

    question = state["question"].lower()
    answer = state["answer"].lower()

    keywords = [
        "charged twice",
        "unauthorized charge",
        "account compromised",
        "security breach",
        "speak to a human",
        "human agent",
        "talk to support"
    ]

    needs_human = (
        any(word in question for word in keywords)
        or "i don't have enough information" in answer
    )

    return {"needs_human": needs_human}


# Create support ticket
def ticket_node(state: SupportState):

    question = state["question"].lower()

    if any(word in question for word in [
        "charge", "payment", "billing", "refund"
    ]):
        category = "Billing"

    elif any(word in question for word in [
        "password", "login", "account", "access"
    ]):
        category = "Account Access"

    else:
        category = "General Support"

    ticket_id = create_ticket(
        customer_email=state["customer_email"],
        category=category,
        description=state["question"]
    )

    return {
        "ticket_id": ticket_id,
        "category": category
    }


# Decide next step
def route_support(state: SupportState):

    if state["needs_human"] and state["customer_email"].strip():
        return "ticket"

    return END


# Build LangGraph workflow
workflow = StateGraph(SupportState)

workflow.add_node("answer", answer_node)
workflow.add_node("escalation", escalation_node)
workflow.add_node("ticket", ticket_node)

workflow.add_edge(START, "answer")
workflow.add_edge("answer", "escalation")

workflow.add_conditional_edges(
    "escalation",
    route_support,
    {
        "ticket": "ticket",
        END: END
    }
)

workflow.add_edge("ticket", END)

support_graph = workflow.compile()


# Main function for FastAPI
def process_support_request(
    question: str,
    customer_email: str = "",
    chat_history: list = None
):

    result = support_graph.invoke({

        "question": question,

        "answer": "",

        "needs_human": False,

        "customer_email": customer_email,

        "ticket_id": "",

        "category": "",

        "chat_history": chat_history or []

    })

    return result


# Terminal testing
if __name__ == "__main__":

    print("FlowPilot AI Support Agent")
    print("-" * 40)

    history = []

    while True:

        question = input("\nCustomer: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        result = process_support_request(
            question=question,
            chat_history=history
        )

        print("\nAI Support:", result["answer"])

        if result["needs_human"]:

            email = input(
                "\nRegistered email: "
            ).strip()

            result = process_support_request(
                question=question,
                customer_email=email,
                chat_history=history
            )

            print("\nAI Support:", result["answer"])

            if result["ticket_id"]:
                print("\nTicket created:", result["ticket_id"])
                print("Category:", result["category"])

        history.append({
            "role": "user",
            "content": question
        })

        history.append({
            "role": "assistant",
            "content": result["answer"]
        })
