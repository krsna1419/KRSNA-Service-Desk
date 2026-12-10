"""Seed categories and create the first administrator from environment variables."""
import logging
from sqlalchemy import select
from config import BOOTSTRAP_ADMIN_EMAIL, BOOTSTRAP_ADMIN_NAME, BOOTSTRAP_ADMIN_PASSWORD
from database.connection import SessionLocal, init_db
from database.models import Category, User
from services.auth_service import bootstrap_admin
from utils.constants import DEFAULT_CATEGORIES, Role
from utils.security import hash_password

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Demo employee accounts (support staff who can be assigned and resolve tickets).
DEMO_EMPLOYEES = [(f"Employee {i:02d}", f"employee{i:02d}@krsna.com") for i in range(1, 11)]
DEMO_EMPLOYEE_PASSWORD = "Employee@123"

# Default demo admin (created only if no admin exists).
DEMO_ADMIN_NAME = "Admin"
DEMO_ADMIN_EMAIL = "admin@krsna.com"
DEMO_ADMIN_PASSWORD = "Admin@12345"


def seed() -> None:
    init_db()
    with SessionLocal() as session:
        for name, description in DEFAULT_CATEGORIES:
            if not session.scalar(select(Category).where(Category.category_name == name)):
                session.add(Category(category_name=name, description=description))
        session.commit()

        # Create 10 demo employee (support staff) accounts.
        for full_name, email in DEMO_EMPLOYEES:
            if not session.scalar(select(User).where(User.email == email)):
                session.add(User(
                    full_name=full_name,
                    email=email,
                    password_hash=hash_password(DEMO_EMPLOYEE_PASSWORD),
                    role=Role.EMPLOYEE.value,
                    is_active=True,
                ))
        session.commit()
        logger.info("Demo employee accounts ensured (password: %s)", DEMO_EMPLOYEE_PASSWORD)

        if BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD:
            try:
                bootstrap_admin(session, BOOTSTRAP_ADMIN_NAME or "Helpdesk Administrator", BOOTSTRAP_ADMIN_EMAIL, BOOTSTRAP_ADMIN_PASSWORD)
                logger.info("Initial administrator created.")
            except ValueError as exc:
                if str(exc) != "An administrator already exists.":
                    raise
                logger.info("Administrator bootstrap skipped: %s", exc)
        else:
            # No bootstrap env vars set: ensure a default demo admin exists for easy setup.
            existing_admin = session.scalar(select(User).where(User.role == Role.ADMIN.value))
            existing_email = session.scalar(select(User).where(User.email == DEMO_ADMIN_EMAIL))
            if not existing_admin and not existing_email:
                session.add(User(
                    full_name=DEMO_ADMIN_NAME,
                    email=DEMO_ADMIN_EMAIL,
                    password_hash=hash_password(DEMO_ADMIN_PASSWORD),
                    role=Role.ADMIN.value,
                    is_active=True,
                ))
                session.commit()
                logger.info("Default demo admin created: %s / %s", DEMO_ADMIN_EMAIL, DEMO_ADMIN_PASSWORD)


if __name__ == "__main__":
    seed()
