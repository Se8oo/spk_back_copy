from sqlalchemy import Column, ForeignKeyConstraint, func
from sqlalchemy.types import DateTime, Integer, String, Text,Boolean

from app.db import Base


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    reviewer_id = Column(Integer, nullable=False, index=True)
    paper_id = Column(Integer, nullable=False, index=True)
    final_grade_id = Column(Integer, nullable=False)
    originality_id = Column(Integer, nullable=False)
    abstract_id = Column(Integer, nullable=False)
    illustrations_id = Column(Integer, nullable=False)
    interpretation_id = Column(Integer, nullable=False)
    language_id = Column(Integer, nullable=False)
    layout_id = Column(Integer, nullable=False)
    length_id = Column(Integer, nullable=False)
    nomenclature_id = Column(Integer, nullable=False)
    title_id = Column(Integer, nullable=False)
    is_archived = Column(Boolean,nullable=False,default=False)

    __table_args__ = (
        ForeignKeyConstraint(["reviewer_id"], ["users.id"]),
        ForeignKeyConstraint(["paper_id"], ["papers.id"]),
        ForeignKeyConstraint(["final_grade_id"], ["grades.id"]),
        ForeignKeyConstraint(["originality_id"], ["grades.id"]),
        ForeignKeyConstraint(["abstract_id"], ["grades.id"]),
        ForeignKeyConstraint(["illustrations_id"], ["grades.id"]),
        ForeignKeyConstraint(["interpretation_id"], ["grades.id"]),
        ForeignKeyConstraint(["language_id"], ["grades.id"]),
        ForeignKeyConstraint(["layout_id"], ["grades.id"]),
        ForeignKeyConstraint(["length_id"], ["grades.id"]),
        ForeignKeyConstraint(["nomenclature_id"], ["grades.id"]),
        ForeignKeyConstraint(["title_id"], ["grades.id"]),
    )


class Grade(Base):
    __tablename__ = "grades"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    value = Column(Integer, nullable=False)
    tag = Column(String, nullable=False)


class ReviewFile(Base):
    __tablename__ = "review_files"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    file = Column(String, nullable=False, unique=True)
    uploaded_at = Column(DateTime, nullable=False, server_default=func.now())
    review_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (ForeignKeyConstraint(["review_id"], ["reviews.id"]),)


class ArchivedReviewFile(Base):
    __tablename__ = "archived_review_files"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    file = Column(String, nullable=False)
    archived_at = Column(DateTime, nullable=False, server_default=func.now())
    review_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (ForeignKeyConstraint(["review_id"], ["reviews.id"]),)
