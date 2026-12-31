
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime, timezone

# Database location
BASE_DIR = Path(__file__).resolve().parents[2]
DB_DIR = BASE_DIR / "data"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "support_tickets.db"


# Initialize database
def initialize_database():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                customer_email TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL
            )
        """)

    print("Ticket database initialized successfully.")


# Create a support ticket
def create_ticket(customer_email: str, category: str, description: str):

    ticket_id = f"FP-{uuid.uuid4().hex[:8].upper()}"

    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO tickets (
                ticket_id,
                customer_email,
                category,
                description,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            ticket_id,
            customer_email,
            category,
            description,
            "Open",
            created_at
        ))

    return ticket_id


# Retrieve all support tickets
def get_all_tickets():

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        tickets = connection.execute(
            "SELECT * FROM tickets ORDER BY created_at DESC"
        ).fetchall()

    return [dict(ticket) for ticket in tickets]


# Test database
if __name__ == "__main__":

    initialize_database()

    ticket_id = create_ticket(
        customer_email="customer@example.com",
        category="Billing",
        description="Customer reported a duplicate subscription charge."
    )

    print(f"Test ticket created: {ticket_id}")

    print("\nAll tickets:")

    for ticket in get_all_tickets():
        print(ticket)
