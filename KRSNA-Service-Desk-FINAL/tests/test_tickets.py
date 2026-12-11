import pytest
from database.models import Category, TicketHistory
from services.auth_service import register_user
from services.ticket_service import assign_ticket, create_ticket, update_status
from utils.constants import Role


def fixture_users(session):
    customer = register_user(session, "Customer One", "customer@example.com", "Customer12345")
    employee = register_user(session, "Employee One", "employee@example.com", "Employee12345")
    employee.role = Role.EMPLOYEE.value
    session.commit()
    admin = register_user(session, "Admin One", "admin@example.com", "AdminPass12345")
    admin.role = Role.ADMIN.value
    session.commit()
    category = Category(category_name="Hardware", description="Devices")
    session.add(category)
    session.commit()
    return customer, employee, admin, category


def test_create_assign_status_and_history(session):
    customer, employee, admin, category = fixture_users(session)
    ticket = create_ticket(session, customer, "Laptop won't start", "Power light is off.", category.category_id, "High")
    assert ticket.ticket_number.startswith("HD-")
    assign_ticket(session, admin, ticket.ticket_id, employee.user_id)
    update_status(session, employee, ticket.ticket_id, "In Progress")
    assert ticket.status == "In Progress"
    assert session.query(TicketHistory).filter_by(ticket_id=ticket.ticket_id).count() == 3


def test_invalid_transition_rejected(session):
    customer, employee, admin, category = fixture_users(session)
    ticket = create_ticket(session, customer, "VPN", "Cannot connect.", category.category_id)
    with pytest.raises(PermissionError, match="Customers may only reopen"):
        update_status(session, customer, ticket.ticket_id, "Resolved")


def test_employee_must_be_assigned_to_update(session):
    customer, employee, admin, category = fixture_users(session)
    another = register_user(session, "Employee Two", "employee2@example.com", "Employee12345")
    another.role = Role.EMPLOYEE.value
    session.commit()
    ticket = create_ticket(session, customer, "VPN", "Cannot connect.", category.category_id)
    assign_ticket(session, admin, ticket.ticket_id, employee.user_id)
    with pytest.raises(PermissionError):
        update_status(session, another, ticket.ticket_id, "In Progress")
