from sqlalchemy import Boolean, Column, ForeignKey, ForeignKeyConstraint, func
from sqlalchemy.types import DateTime, Integer, Text

from app.db import Base


class Announcement(Base):
    __tablename__ = "announcements"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    show_date = Column(DateTime, nullable=False)


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
    is_read = Column(Boolean, default=False, nullable=False)

    __table_args__ = (ForeignKeyConstraint(["user_id"], ["users.id"]),)
