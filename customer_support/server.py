import sys
from pathlib import Path

from mcp.server import FastMCP

if __package__ in (None, ""):
    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

try:
    from .database import initialize_database
    from .tools import (
        create_support_ticket,
        retrieve_support_ticket,
        search_support_tickets,
        update_support_ticket,
    )
except ImportError:  # pragma: no cover - fallback for direct-file execution
    from customer_support.database import initialize_database
    from customer_support.tools import (
        create_support_ticket,
        retrieve_support_ticket,
        search_support_tickets,
        update_support_ticket,
    )


mcp = FastMCP("Customer Support")


@mcp.tool()
def create_ticket(
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    priority: str = "medium",
) -> dict:
    """
    Create a new customer support ticket.

    Args:
        customer_name: Name of the customer.
        customer_email: Customer email address.
        subject: Short description of the issue.
        description: Detailed description of the issue.
        priority: Ticket priority. Allowed values: low, medium, high, urgent.
    """

    return create_support_ticket(
        customer_name=customer_name,
        customer_email=customer_email,
        subject=subject,
        description=description,
        priority=priority,
    )


@mcp.tool()
def get_ticket(ticket_id: int) -> dict:
    """
    Retrieve a customer support ticket by its ID.

    Args:
        ticket_id: Unique ID of the support ticket.
    """

    return retrieve_support_ticket(ticket_id)


@mcp.tool()
def search_tickets(
    keyword: str = "",
    status: str = "",
    priority: str = "",
    customer_email: str = "",
) -> dict:
    """
    Search customer support tickets.

    Args:
        keyword: Search text for customer name, subject, or description.
        status: Filter by status: open, in_progress, resolved, closed.
        priority: Filter by priority: low, medium, high, urgent.
        customer_email: Filter by exact customer email.
    """

    return search_support_tickets(
        keyword=keyword or None,
        status=status or None,
        priority=priority or None,
        customer_email=customer_email or None,
    )


@mcp.tool()
def update_ticket(
    ticket_id: int,
    status: str = "",
    priority: str = "",
    description: str = "",
) -> dict:
    """
    Update an existing customer support ticket.

    Args:
        ticket_id: Unique ID of the support ticket.
        status: New status: open, in_progress, resolved, closed.
        priority: New priority: low, medium, high, urgent.
        description: New ticket description.
    """

    return update_support_ticket(
        ticket_id=ticket_id,
        status=status or None,
        priority=priority or None,
        description=description or None,
    )


initialize_database()


if __name__ == "__main__":
    mcp.run()