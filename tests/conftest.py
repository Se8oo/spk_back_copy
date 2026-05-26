from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.auth.dependencies import get_current_user
from app.db import SessionLocal, get_db
from app.main import app


def override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_get_current_user():
    return SimpleNamespace(
        id=1,
        role="submitter",
    )


@pytest.fixture(autouse=True)
def clean_db():
    db = SessionLocal()

    try:
        db.execute(
            text("""
            TRUNCATE TABLE
                paper_messages,
                papers_reviewers,
                papers_editors,
                authors,
                papers,
                users,
                student_clubs
            RESTART IDENTITY CASCADE;
        """)
        )
        db.commit()
    finally:
        db.close()

    yield


@pytest.fixture()
def db_session():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
