"""Comments and activity timeline workflows."""
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from database.models import Comment, Ticket, TicketHistory, User
from services.permission_service import require_ticket_access
from services.ticket_service import _history
from services.notification_service import notify
from utils.constants import Role
from utils.validators import required_text


def add_comment(session: Session, actor: User, ticket_id: int, text: str) -> Comment:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise ValueError("Ticket not found.")
    require_ticket_access(actor, ticket)
    if ticket.status == "Closed":
        raise ValueError("Closed tickets cannot receive comments.")
    body = required_text(text, "Comment", 5000)
    comment = Comment(ticket_id=ticket_id, user_id=actor.user_id, comment_text=body)
    session.add(comment)
    _history(session, ticket, actor, "Comment added", None, body[:500])
    message = f"New chat message on ticket {ticket.ticket_number} from {actor.full_name}."
    recipients = {ticket.created_by, ticket.assigned_to}
    # Keep admins in the loop too.
    admins = list(session.scalars(select(User).where(User.role == Role.ADMIN.value, User.is_active.is_(True))))
    for a in admins:
        recipients.add(a.user_id)
    recipients.discard(None)
    recipients.discard(actor.user_id)
    for recipient_id in recipients:
        notify(session, recipient_id, message, ticket.ticket_id)
    session.commit()
    session.refresh(comment)
    return comment


def ticket_activity(session: Session, actor: User, ticket_id: int):
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise ValueError("Ticket not found.")
    require_ticket_access(actor, ticket)
    comments = list(session.scalars(select(Comment).options(joinedload(Comment.user)).where(Comment.ticket_id == ticket_id).order_by(Comment.created_at)))
    history = list(session.scalars(select(TicketHistory).options(joinedload(TicketHistory.actor)).where(TicketHistory.ticket_id == ticket_id).order_by(TicketHistory.changed_at)))
    return comments, history
