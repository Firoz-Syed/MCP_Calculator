import sqlite3
from pathlib import Path
from typing import Optional


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "support.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database() -> None:
    connection = get_connection()

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()
    connection.close()


def create_ticket(
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    priority: str = "medium",
) -> int:

    connection = get_connection()

    cursor = connection.execute(
        """
        INSERT INTO tickets (
            customer_name,
            customer_email,
            subject,
            description,
            priority,
            status
        )
        VALUES (?, ?, ?, ?, ?, 'open')
        """,
        (
            customer_name,
            customer_email,
            subject,
            description,
            priority,
        ),
    )

    connection.commit()

    ticket_id = cursor.lastrowid

    connection.close()

    return ticket_id


def get_ticket(ticket_id: int) -> Optional[dict]:

    connection = get_connection()

    row = connection.execute(
        """
        SELECT *
        FROM tickets
        WHERE id = ?
        """,
        (ticket_id,),
    ).fetchone()

    connection.close()

    if row is None:
        return None

    return dict(row)


def search_tickets(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    customer_email: Optional[str] = None,
) -> list[dict]:

    connection = get_connection()

    query = """
        SELECT *
        FROM tickets
        WHERE 1 = 1
    """

    parameters = []

    if keyword:
        query += """
            AND (
                subject LIKE ?
                OR description LIKE ?
                OR customer_name LIKE ?
            )
        """

        keyword_value = f"%{keyword}%"

        parameters.extend(
            [
                keyword_value,
                keyword_value,
                keyword_value,
            ]
        )

    if status:
        query += " AND status = ?"
        parameters.append(status)

    if priority:
        query += " AND priority = ?"
        parameters.append(priority)

    if customer_email:
        query += " AND customer_email = ?"
        parameters.append(customer_email)

    query += " ORDER BY created_at DESC"

    rows = connection.execute(
        query,
        parameters,
    ).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def update_ticket(
    ticket_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    description: Optional[str] = None,
) -> bool:

    connection = get_connection()

    updates = []
    parameters = []

    if status is not None:
        updates.append("status = ?")
        parameters.append(status)

    if priority is not None:
        updates.append("priority = ?")
        parameters.append(priority)

    if description is not None:
        updates.append("description = ?")
        parameters.append(description)

    if not updates:
        connection.close()
        return False

    updates.append("updated_at = CURRENT_TIMESTAMP")

    query = f"""
        UPDATE tickets
        SET {", ".join(updates)}
        WHERE id = ?
    """

    parameters.append(ticket_id)

    cursor = connection.execute(
        query,
        parameters,
    )

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    return updated