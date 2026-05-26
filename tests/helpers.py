from uuid import uuid4
import pytest
from sqlalchemy import text
from app.db import SessionLocal
from app.clubs.models import StudentClub
from app.users.models import User
from app.users.models import Group, User_Group


@pytest.fixture(autouse=True)
def clean_db():
    db = SessionLocal()

    try:
        db.execute(text("""
            TRUNCATE TABLE
                papers,
                users,
                clubs,
                reviews,
                statements
            RESTART IDENTITY CASCADE;
        """))

        db.commit()
        yield

    finally:
        db.close()

def create_test_club(db, name = "Test Club"):
    club = StudentClub(name=name, faculty="Test Faculty", patron="Test Patron")

    db.add(club)
    db.commit()
    db.refresh(club)

    return club

def create_test_user(db, email="test@example.com", cas_id="test_cas_id"):
    user = User(email=email, name="Test", surname="User", is_active=True, cas_id=cas_id)

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

def paper_payload(
    title: str | None = None,
    submitter_id: int = 1,
    club_id: int = 1,
):
    return {
        "title": title or f"Testowy artykuł {uuid4()}",
        "keywords": "fastapi, pytest, test",
        "description": "Opis testowego artykułu",
        "submitter_id": submitter_id,
        "club_id": club_id,
        "submitter_phone": "123456789",
        "statement_provided": False,
        "drafted": False,
        "submitted": False,
        "approved": False,
        "needs_revision": False,
        "accepted": False,
    }



def make_user_admin(db, user):
    admin_group = Group(name="admin")

    db.add(admin_group)
    db.commit()
    db.refresh(admin_group)

    user_group = User_Group(
        user_id=user.id,
        group_id=admin_group.id,
    )

    db.add(user_group)
    db.commit()
    db.refresh(user_group)

    return user_group