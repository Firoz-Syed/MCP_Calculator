from typing import Optional

from .database import (
    create_ticket as db_create_ticket,
    get_ticket as db_get_ticket,
    search_tickets as db_search_tickets,
    update_ticket as db_update_ticket,
)


VALID_PRIORITIES = {
    "low",
    "medium",
    "high",
    "urgent",
}

VALID_STATUSES = {
    "open",
    "in_progress",
    "resolved",
    "closed",
}


def create_support_ticket(
    customer_name: str,
    customer_email: str,
    subject: str,
    description: str,
    priority: str = "medium",
) -> dict:

    priority = priority.lower()

    if priority not in VALID_PRIORITIES:
        return {
            "success": False,
            "error": (
                f"Invalid priority '{priority}'. "
                f"Allowed values: {sorted(VALID_PRIORITIES)}"
            ),
        }

    ticket_id = db_create_ticket(
        customer_name=customer_name,
        customer_email=customer_email,
        subject=subject,
        description=description,
        priority=priority,
    )

    return {
        "success": True,
        "message": "Support ticket created successfully.",
        "ticket_id": ticket_id,
    }


def retrieve_support_ticket(ticket_id: int) -> dict:

    ticket = db_get_ticket(ticket_id)

    if ticket is None:
        return {
            "success": False,
            "error": f"Ticket #{ticket_id} was not found.",
        }

    return {
        "success": True,
        "ticket": ticket,
    }


def search_support_tickets(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    customer_email: Optional[str] = None,
) -> dict:

    if status is not None:
        status = status.lower()

        if status not in VALID_STATUSES:
            return {
                "success": False,
                "error": (
                    f"Invalid status '{status}'. "
                    f"Allowed values: {sorted(VALID_STATUSES)}"
                ),
            }

    if priority is not None:
        priority = priority.lower()

        if priority not in VALID_PRIORITIES:
            return {
                "success": False,
                "error": (
                    f"Invalid priority '{priority}'. "
                    f"Allowed values: {sorted(VALID_PRIORITIES)}"
                ),
            }

    tickets = db_search_tickets(
        keyword=keyword,
        status=status,
        priority=priority,
        customer_email=customer_email,
    )

    return {
        "success": True,
        "count": len(tickets),
        "tickets": tickets,
    }


def update_support_ticket(
    ticket_id: int,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    description: Optional[str] = None,
) -> dict:

    if status is not None:
        status = status.lower()

        if status not in VALID_STATUSES:
            return {
                "success": False,
                "error": (
                    f"Invalid status '{status}'. "
                    f"Allowed values: {sorted(VALID_STATUSES)}"
                ),
            }

    if priority is not None:
        priority = priority.lower()

        if priority not in VALID_PRIORITIES:
            return {
                "success": False,
                "error": (
                    f"Invalid priority '{priority}'. "
                    f"Allowed values: {sorted(VALID_PRIORITIES)}"
                ),
            }

    updated = db_update_ticket(
        ticket_id=ticket_id,
        status=status,
        priority=priority,
        description=description,
    )

    if not updated:
        return {
            "success": False,
            "error": f"Ticket #{ticket_id} was not found or no changes were provided.",
        }

    updated_ticket = db_get_ticket(ticket_id)

    return {
        "success": True,
        "message": f"Ticket #{ticket_id} updated successfully.",
        "ticket": updated_ticket,
    }