from sqlalchemy import Column, ForeignKeyConstraint, func
from sqlalchemy.types import DateTime, Integer, String

from app.db import Base


class StatementFile(Base):
    __tablename__ = "statement_files"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    file = Column(String, nullable=False, unique=True)
    uploaded_at = Column(DateTime, nullable=False, server_default=func.now())
    paper_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (ForeignKeyConstraint(["paper_id"], ["papers.id"]),)


class ArchivedStatementFile(Base):
    __tablename__ = "archived_statement_files"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    file = Column(String, nullable=False)
    archived_at = Column(DateTime, nullable=False, server_default=func.now())
    paper_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (ForeignKeyConstraint(["paper_id"], ["papers.id"]),)
