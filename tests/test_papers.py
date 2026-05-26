from helpers import create_test_user, create_test_club, paper_payload


def test_create_paper_success(client, db_session):
    user = create_test_user(db_session)
    club = create_test_club(db_session)

    response = client.post(
        "/papers",
        json=paper_payload(
            title="Testowy paper",
            submitter_id=user.id,
            club_id=club.id,
        ),
    )

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Testowy paper"
    assert data["keywords"] == "fastapi, pytest, test"
    assert data["description"] == "Opis testowego artykułu"
    assert data["submitter_id"] == user.id
    assert data["club_id"] == club.id
    assert data["submitter_phone"] == "123456789"
    assert data["statement_provided"] is False
    assert data["drafted"] is False
    assert data["submitted"] is False
    assert data["approved"] is False
    assert data["needs_revision"] is False
    assert data["accepted"] is False
    assert data["created_at"] is not None


def test_create_paper_without_existing_user_returns_404(client, db_session):
    club = create_test_club(db_session)

    response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper bez usera",
            submitter_id=999,
            club_id=club.id,
        ),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Submitter not found"


def test_create_paper_without_existing_club_returns_404(client, db_session):
    user = create_test_user(db_session)

    response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper bez clubu",
            submitter_id=user.id,
            club_id=999,
        ),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Club not found"


def test_create_paper_without_user_and_club_returns_user_404_first(client):
    response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper bez usera i clubu",
            submitter_id=999,
            club_id=999,
        ),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Submitter not found"


def test_create_paper_without_title_returns_422(client, db_session):
    user = create_test_user(db_session)
    club = create_test_club(db_session)

    payload = paper_payload(
        submitter_id=user.id,
        club_id=club.id,
    )
    payload.pop("title")

    response = client.post("/papers", json=payload)

    assert response.status_code == 422


def test_get_papers_returns_only_current_user_papers(client, db_session):
    current_user = create_test_user(
        db_session,
        email="current@example.com",
        cas_id="current_cas_id",
    )

    other_user = create_test_user(
        db_session,
        email="other@example.com",
        cas_id="other_cas_id",
    )

    club = create_test_club(db_session)

    client.post(
        "/papers",
        json=paper_payload(
            title="Paper aktualnego usera",
            submitter_id=current_user.id,
            club_id=club.id,
        ),
    )

    client.post(
        "/papers",
        json=paper_payload(
            title="Paper innego usera",
            submitter_id=other_user.id,
            club_id=club.id,
        ),
    )

    response = client.get("/papers")

    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Paper aktualnego usera"
    assert data[0]["submitter_id"] == current_user.id


def test_get_paper_by_id_success(client, db_session):
    user = create_test_user(db_session)
    club = create_test_club(db_session)

    create_response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper do pobrania",
            submitter_id=user.id,
            club_id=club.id,
        ),
    )

    paper_id = create_response.json()["id"]

    response = client.get(f"/papers/{paper_id}")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == paper_id
    assert data["title"] == "Paper do pobrania"
    assert data["submitter_id"] == user.id


def test_get_paper_by_id_not_found_returns_404(client):
    response = client.get("/papers/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Paper not found"


def test_update_paper_success(client, db_session):
    user = create_test_user(db_session)
    club = create_test_club(db_session)

    create_response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper przed zmianą",
            submitter_id=user.id,
            club_id=club.id,
        ),
    )

    paper_id = create_response.json()["id"]

    response = client.put(
        f"/papers/{paper_id}",
        json={
            "title": "Paper po zmianie",
            "submitted": True,
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == paper_id
    assert data["title"] == "Paper po zmianie"
    assert data["submitted"] is True
    assert data["description"] == "Opis testowego artykułu"


def test_update_paper_not_found_returns_404(client):
    response = client.put(
        "/papers/999",
        json={
            "title": "Nieistniejący paper",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Paper not found"


def test_delete_paper_success(client, db_session):
    user = create_test_user(db_session)
    club = create_test_club(db_session)

    create_response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper do usunięcia",
            submitter_id=user.id,
            club_id=club.id,
        ),
    )

    paper_id = create_response.json()["id"]

    delete_response = client.delete(f"/papers/{paper_id}")

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "Deleted"

    get_response = client.get(f"/papers/{paper_id}")

    assert get_response.status_code == 404

from tests.helpers import (
    create_test_user,
    create_test_club,
    paper_payload,
    make_user_admin,
)

def test_user_cannot_get_other_users_paper_by_id(client, db_session):
    user1 = create_test_user(
        db_session,
        email="user1@example.com",
        cas_id="user1_cas_id",
    )

    user2 = create_test_user(
        db_session,
        email="user2@example.com",
        cas_id="user2_cas_id",
    )

    club = create_test_club(db_session)

    create_response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper usera 2",
            submitter_id=user2.id,
            club_id=club.id,
        ),
    )

    paper_id = create_response.json()["id"]

    response = client.get(
        f"/papers/{paper_id}",
        headers={"X-Dummy-User-Id": str(user1.id)},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Forbidden"

def test_user_cannot_update_other_users_paper(client, db_session):
    user1 = create_test_user(
        db_session,
        email="user1@example.com",
        cas_id="user1_cas_id",
    )

    user2 = create_test_user(
        db_session,
        email="user2@example.com",
        cas_id="user2_cas_id",
    )

    club = create_test_club(db_session)

    create_response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper usera 2",
            submitter_id=user2.id,
            club_id=club.id,
        ),
    )

    paper_id = create_response.json()["id"]

    response = client.put(
        f"/papers/{paper_id}",
        json={"title": "Próba zmiany cudzego papera"},
        headers={"X-Dummy-User-Id": str(user1.id)},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Forbidden"

def test_user_cannot_delete_other_users_paper(client, db_session):
    user1 = create_test_user(
        db_session,
        email="user1@example.com",
        cas_id="user1_cas_id",
    )

    user2 = create_test_user(
        db_session,
        email="user2@example.com",
        cas_id="user2_cas_id",
    )

    club = create_test_club(db_session)

    create_response = client.post(
        "/papers",
        json=paper_payload(
            title="Paper usera 2",
            submitter_id=user2.id,
            club_id=club.id,
        ),
    )

    paper_id = create_response.json()["id"]

    response = client.delete(
        f"/papers/{paper_id}",
        headers={"X-Dummy-User-Id": str(user1.id)},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Forbidden"