
import sqlite3
import uuid

from pathlib import Path
from datetime import datetime, timezone


# Database location
BASE_DIR = Path(__file__).resolve().parents[2]
DB_DIR = BASE_DIR / "data"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "support_tickets.db"


# Initialize conversation tables
def initialize_conversations():

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                conversation_id TEXT PRIMARY KEY,
                customer_email TEXT,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id)
                REFERENCES conversations(conversation_id)
            )
        """)

    print("Conversation database initialized successfully.")


# Create a new conversation
def create_conversation(customer_email: str = ""):

    conversation_id = str(uuid.uuid4())

    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO conversations (
                conversation_id,
                customer_email,
                created_at
            )
            VALUES (?, ?, ?)
        """, (
            conversation_id,
            customer_email,
            created_at
        ))

    return conversation_id


# Save a conversation message
def save_message(
    conversation_id: str,
    role: str,
    content: str
):

    created_at = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:

        connection.execute("""
            INSERT INTO messages (
                conversation_id,
                role,
                content,
                created_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            conversation_id,
            role,
            content,
            created_at
        ))


# Retrieve conversation history
def get_conversation_history(conversation_id: str):

    with sqlite3.connect(DB_PATH) as connection:

        connection.row_factory = sqlite3.Row

        messages = connection.execute("""
            SELECT role, content
            FROM messages
            WHERE conversation_id = ?
            ORDER BY message_id ASC
        """, (conversation_id,)).fetchall()

    return [dict(message) for message in messages]


# Check whether conversation exists
def conversation_exists(conversation_id: str):

    with sqlite3.connect(DB_PATH) as connection:

        result = connection.execute("""
            SELECT 1
            FROM conversations
            WHERE conversation_id = ?
        """, (conversation_id,)).fetchone()

    return result is not None


# Test conversation storage
if __name__ == "__main__":

    initialize_conversations()

    conversation_id = create_conversation(
        customer_email="ankit.test@example.com"
    )

    save_message(
        conversation_id,
        "user",
        "I want to cancel my subscription."
    )

    save_message(
        conversation_id,
        "assistant",
        "Go to Settings > Billing > Cancel Subscription."
    )

    print("\nConversation ID:", conversation_id)

    print("\nConversation history:")

    for message in get_conversation_history(conversation_id):
        print(message)
