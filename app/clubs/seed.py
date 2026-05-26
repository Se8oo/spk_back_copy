import json
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.clubs.models import StudentClub


def seed_student_clubs(db: Session) -> None:
    json_path = Path(__file__).with_name("studentclubs.json")

    with json_path.open("r", encoding="utf-8") as file_handle:
        clubs_data = json.load(file_handle)

    for club_data in clubs_data:
        fields = club_data.get("fields", {})
        club_id = club_data.get("pk")
        name = fields.get("name")

        if not name:
            continue

        existing_club = db.query(StudentClub).filter(StudentClub.id == club_id).first()
        if not existing_club:
            existing_club = db.query(StudentClub).filter(StudentClub.name == name).first()

        if existing_club:
            existing_club.name = name
            existing_club.faculty = fields.get("faculty", existing_club.faculty)
            existing_club.patron = fields.get("patron", existing_club.patron)
            continue

        db.add(
            StudentClub(
                id=club_id,
                name=name,
                faculty=fields.get("faculty", ""),
                patron=fields.get("patron", ""),
            )
        )

    db.commit()

    db.execute(
        text(
            "SELECT setval(pg_get_serial_sequence('student_clubs', 'id'), COALESCE((SELECT MAX(id) FROM student_clubs), 1))"
        )
    )
    db.commit()