from sqlalchemy import Column
from sqlalchemy.types import Integer, String

from app.db import Base


class StudentClub(Base):
    __tablename__ = "student_clubs"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String, nullable=False, unique=True)
    faculty = Column(String, nullable=False)
    patron = Column(String, nullable=False)
