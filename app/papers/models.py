from sqlalchemy import Column, ForeignKeyConstraint, func
from sqlalchemy.types import Boolean, DateTime, Float, Integer, String, Text

from app.db import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    title = Column(String, nullable=False, unique=True)
    keywords = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=func.now(), server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    submitter_id = Column(Integer, nullable=False, index=True)
    club_id = Column(Integer, nullable=False, index=True)
    submitter_phone = Column(String, nullable=False)
    statement_provided = Column(Boolean, nullable=False, default=False)
    drafted = Column(Boolean, nullable=False, default=False)
    submitted = Column(Boolean, nullable=False, default=False)
    approved = Column(Boolean, nullable=False, default=False)
    needs_revision = Column(Boolean, nullable=False, default=False)
    accepted = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        ForeignKeyConstraint(["submitter_id"], ["users.id"]),
        ForeignKeyConstraint(["club_id"], ["student_clubs.id"]),
    )


class Author(Base):
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    email = Column(String, nullable=False)
    author_percentage = Column(Float, nullable=False)
    paper_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (ForeignKeyConstraint(["paper_id"], ["papers.id"]),)


class PaperEditor(Base):
    __tablename__ = "papers_editors"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    paper_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(["paper_id"], ["papers.id"]),
        ForeignKeyConstraint(["user_id"], ["users.id"]),
    )


class PaperReviewer(Base):
    __tablename__ = "papers_reviewers"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    paper_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(["paper_id"], ["papers.id"]),
        ForeignKeyConstraint(["user_id"], ["users.id"]),
    )


class PaperMessage(Base):
    __tablename__ = "paper_messages"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    sender_id = Column(Integer, nullable=False, index=True)
    receiver_id = Column(Integer, nullable=False, index=True)
    message = Column(Text, nullable=False)
    send_at = Column(DateTime, nullable=False, server_default=func.now())
    is_editted = Column(Boolean,nullable=False,default=False)
    is_deleted = Column(Boolean,nullable=False,default=False)
    paper_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(["paper_id"], ["papers.id"]),
        ForeignKeyConstraint(["sender_id"], ["users.id"]),
        ForeignKeyConstraint(["receiver_id"], ["users.id"]),
    )
