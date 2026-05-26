from datetime import datetime
from pydantic import BaseModel

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    text: str
    created_at: datetime
    is_read: bool

    class Config:
        from_attributes = True

class AnnouncementResponse(BaseModel):
    id: int
    text: str
    created_at: datetime
    show_date: datetime

    class Config:
        from_attributes = True

class NotificationDirectCreate(BaseModel):
    user_id: int
    text: str