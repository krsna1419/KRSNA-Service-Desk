"""Domain constants shared by the UI and services."""
from enum import Enum


class Role(str, Enum):
    CUSTOMER = "Customer"      # raises tickets
    EMPLOYEE = "Employee"      # support staff (solves tickets)
    ADMIN = "Administrator"


class TicketStatus(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    UNSOLVED = "Unsolved"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


PRIORITIES = ("Critical", "High", "Medium", "Low")
DEFAULT_CATEGORIES = (
    ("Hardware", "Laptops, desktops, printers, and peripherals"),
    ("Software", "Applications, installation, and licensing"),
    ("Network", "Connectivity, VPN, and Wi-Fi"),
    ("Account Access", "Accounts, passwords, and permissions"),
    ("Email", "Mailbox and email client issues"),
    ("Other", "Other IT support requests"),
)
# Allowed status transitions (also supports legacy "Waiting for Employee" records).
TRANSITIONS = {
    "Open": {"In Progress", "Closed"},
    "In Progress": {"Resolved", "Closed", "Unsolved"},
    "Unsolved": {"In Progress", "Resolved", "Closed"},
    "Waiting for Employee": {"In Progress", "Resolved", "Closed"},  # legacy
    "Resolved": {"Closed", "Open"},
    "Closed": {"Open"},
}
