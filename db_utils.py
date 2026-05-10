from datetime import datetime 
import logging
import sqlite3

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# DATABASE 
conn = sqlite3.connect("leads.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_input TEXT,
    classification TEXT,
    ai_response TEXT,
    status TEXT,
    created_at TEXT
)
""")

conn.commit()

# INPUT VALIDATION
def validate_input(lead_input):
    if not lead_input:
        return False, "Empty input"

    if len(lead_input.strip()) < 10:
        return False, "Input too short"

    return True, None

# STORE LEAD
def store_lead(lead_input, classification, ai_response, status="SUCCESS"):
    try:
        cursor.execute(
            """
            INSERT INTO leads (
                lead_input,
                classification,
                ai_response,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                lead_input,
                classification,
                ai_response,
                status,
                datetime.now().isoformat()
            )
        )

        conn.commit()

    except Exception as e:
        logging.error(f"Database Error: {e}")

        