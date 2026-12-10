"""Transactional ticket workflows with authorization and audit history."""
from datetime import datetime, timezone
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload
from database.models import Category, Notification, Ticket, TicketHistory, User
from services.notification_service import notify
from services.permission_service import require_role, require_ticket_access
from utils.constants import PRIORITIES, Role, TRANSITIONS
from utils.validators import required_text


def _history(session: Session, ticket: Ticket, actor: User, event: str, old: str | None, new: str | None) -> None:
    session.add(TicketHistory(ticket_id=ticket.ticket_id, changed_by=actor.user_id, event_type=event, old_value=old, new_value=new))


def create_ticket(session: Session, actor: User, title: str, description: str, category_id: int, priority: str = "Medium") -> Ticket:
    require_role(actor, Role.CUSTOMER.value, Role.ADMIN.value)
    clean_title = required_text(title, "Title", 180)
    clean_description = required_text(description, "Description", 10000)
    if priority not in PRIORITIES:
        raise ValueError("Choose a valid priority.")
    category = session.get(Category, category_id)
    if not category or not category.is_active:
        raise ValueError("Choose an active category.")
    ticket = Ticket(ticket_number="PENDING", created_by=actor.user_id, category_id=category_id, title=clean_title,
                    description=clean_description, priority=priority, status="Open")
    session.add(ticket)
    session.flush()
    ticket.ticket_number = f"HD-{datetime.now(timezone.utc).year}-{ticket.ticket_id:05d}"
    _history(session, ticket, actor, "Created", None, ticket.status)

    # Notify admin(s) and active employees when a customer raises a ticket.
    staff = list(session.scalars(
        select(User).where(User.role.in_([Role.ADMIN.value, Role.EMPLOYEE.value]), User.is_active.is_(True))
    ))
    for person in staff:
        if person.user_id != actor.user_id:
            notify(session, person.user_id, f"New ticket {ticket.ticket_number} raised by {actor.full_name}: {ticket.title}", ticket.ticket_id)

    session.commit()
    session.refresh(ticket)
    return ticket


def get_ticket(session: Session, actor: User, ticket_id: int) -> Ticket:
    ticket = session.scalar(select(Ticket).options(joinedload(Ticket.category), joinedload(Ticket.creator), joinedload(Ticket.assignee)).where(Ticket.ticket_id == ticket_id))
    if not ticket:
        raise ValueError("Ticket not found.")
    require_ticket_access(actor, ticket)
    return ticket


def _apply_filters(query, search: str | None, status: str | None, priority: str | None):
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(or_(Ticket.ticket_number.ilike(pattern), Ticket.title.ilike(pattern)))
    if status:
        query = query.where(Ticket.status == status)
    if priority:
        query = query.where(Ticket.priority == priority)
    return query


def list_tickets(session: Session, actor: User, *, limit: int = 500, offset: int = 0,
                 search: str | None = None, status: str | None = None, priority: str | None = None) -> list[Ticket]:
    from services.permission_service import require_active
    require_active(actor)
    query = select(Ticket).options(joinedload(Ticket.category), joinedload(Ticket.creator), joinedload(Ticket.assignee)).order_by(Ticket.created_at.desc())
    if actor.role == Role.CUSTOMER.value:
        # Customers can see tickets they created.
        query = query.where(Ticket.created_by == actor.user_id)
    elif actor.role == Role.EMPLOYEE.value:
        # Employees (support staff) can see tickets assigned to them.
        query = query.where(Ticket.assigned_to == actor.user_id)
    elif actor.role != Role.ADMIN.value:
        raise PermissionError("You do not have permission to view tickets.")
    query = _apply_filters(query, search, status, priority)
    return list(session.scalars(query.limit(max(1, min(limit, 500))).offset(max(0, offset))).unique())


def count_tickets(session: Session, actor: User, *, search: str | None = None,
                  status: str | None = None, priority: str | None = None) -> int:
    from services.permission_service import require_active
    require_active(actor)
    query = select(func.count()).select_from(Ticket)
    if actor.role == Role.CUSTOMER.value:
        query = query.where(Ticket.created_by == actor.user_id)
    elif actor.role == Role.EMPLOYEE.value:
        query = query.where(Ticket.assigned_to == actor.user_id)
    elif actor.role != Role.ADMIN.value:
        raise PermissionError("You do not have permission to view tickets.")
    return session.scalar(_apply_filters(query, search, status, priority)) or 0


def assign_ticket(session: Session, actor: User, ticket_id: int, assignee_id: int | None) -> Ticket:
    require_role(actor, Role.ADMIN.value)
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise ValueError("Ticket not found.")
    assignee = session.get(User, assignee_id) if assignee_id is not None else None
    allowed_roles = {Role.EMPLOYEE.value}
    if assignee_id is not None and (not assignee or not assignee.is_active or assignee.role not in allowed_roles):
        raise ValueError("Choose an active employee to assign.")
    old = str(ticket.assigned_to) if ticket.assigned_to else None
    if ticket.assigned_to == assignee_id:
        return ticket
    ticket.assigned_to = assignee_id
    _history(session, ticket, actor, "Assignment changed", old, str(assignee_id) if assignee_id else None)
    if assignee:
        notify(session, assignee.user_id, f"Ticket {ticket.ticket_number} has been assigned to you.", ticket.ticket_id)
    # Also notify the ticket creator that someone was assigned.
    if ticket.created_by and (not assignee or ticket.created_by != assignee.user_id):
        assignee_name = assignee.full_name if assignee else "Unassigned"
        notify(session, ticket.created_by, f"Ticket {ticket.ticket_number} assignment updated: {assignee_name}.", ticket.ticket_id)
    session.commit()
    return ticket


def update_status(session: Session, actor: User, ticket_id: int, status: str) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise ValueError("Ticket not found.")
    require_ticket_access(actor, ticket)

    is_assigned_staff = (
        actor.role == Role.EMPLOYEE.value
        and ticket.assigned_to == actor.user_id
    )
    is_creator_reopen = (
        actor.role == Role.CUSTOMER.value
        and ticket.created_by == actor.user_id
        and ticket.status == "Resolved"
        and status == "In Progress"
    )

    if actor.role == Role.ADMIN.value:
        pass  # Admin can update any ticket.
    elif is_assigned_staff:
        pass  # Assigned employee can solve/close/update assigned tickets.
    elif is_creator_reopen:
        pass  # Ticket creator (customer) can reopen a resolved ticket.
    elif actor.role == Role.CUSTOMER.value:
        raise PermissionError("Customers may only reopen their own resolved tickets.")
    else:
        raise PermissionError("You do not have permission to change ticket status.")

    if actor.role == Role.EMPLOYEE.value and ticket.assigned_to != actor.user_id:
        raise PermissionError("Only the assigned employee can update this ticket.")

    if status not in TRANSITIONS.get(ticket.status, set()):
        raise ValueError(f"Cannot move a ticket from {ticket.status} to {status}.")
    old = ticket.status
    ticket.status = status
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if status == "Resolved":
        ticket.resolved_at = now
    elif status == "Closed" and ticket.resolved_at is None:
        ticket.resolved_at = now
    elif old in ("Resolved", "Closed") and status in ("In Progress", "Open"):
        ticket.resolved_at = None
    ticket.updated_at = now
    _history(session, ticket, actor, "Status changed", old, status)

    # Notify creator and assignee (except the actor) so status updates are always visible.
    if status == "In Progress":
        message = f"Ticket {ticket.ticket_number} is being worked on by {actor.full_name} (status: {old} → {status})."
    elif status == "Resolved":
        message = f"Ticket {ticket.ticket_number} has been solved/resolved by {actor.full_name}."
    elif status == "Closed":
        message = f"Ticket {ticket.ticket_number} has been closed by {actor.full_name}."
    else:
        message = f"Ticket {ticket.ticket_number} status updated: {old} → {status}."

    recipients = {ticket.created_by, ticket.assigned_to}
    # Keep admins in the loop for tracking.
    admins = list(session.scalars(select(User).where(User.role == Role.ADMIN.value, User.is_active.is_(True))))
    for a in admins:
        recipients.add(a.user_id)
    recipients.discard(None)
    recipients.discard(actor.user_id)
    for recipient_id in recipients:
        notify(session, recipient_id, message, ticket.ticket_id)

    session.commit()
    return ticket


def unread_notifications(session: Session, actor: User) -> list[Notification]:
    from services.permission_service import require_active
    require_active(actor)
    return list(session.scalars(select(Notification).where(Notification.user_id == actor.user_id).order_by(Notification.created_at.desc())))
