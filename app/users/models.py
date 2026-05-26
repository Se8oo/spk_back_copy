from sqlalchemy import Column, ForeignKeyConstraint, func
from sqlalchemy.types import Boolean, DateTime, Integer, String, Text

from app.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    email = Column(String, nullable=False, unique=True)
    name = Column(String, nullable=False)
    surname = Column(String, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    cas_id = Column(String, unique=True)
    date_joined = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String, nullable=False, unique=True)


class User_Group(Base):
    __tablename__ = "users_groups"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    group_id = Column(Integer, nullable=False, index=True)

    __table_args__ = (
        ForeignKeyConstraint(["user_id"], ["users.id"]),
        ForeignKeyConstraint(["group_id"], ["groups.id"]),
    )


class AdminMessage(Base):
    __tablename__ = "admin_messages"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    sender_id = Column(Integer, nullable=False, index=True)
    receiver_id = Column(Integer, nullable=False, index=True)
    message = Column(Text, nullable=False)
    send_at = Column(DateTime, nullable=False, server_default=func.now())
    is_editted = Column(Boolean,nullable=False,default=False)
    is_deleted = Column(Boolean,nullable=False,default=False)
    __table_args__ = (
        ForeignKeyConstraint(["sender_id"], ["users.id"]),
        ForeignKeyConstraint(["receiver_id"], ["users.id"]),
    )
