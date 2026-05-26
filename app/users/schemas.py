from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    name: str
    surname: str
    cas_id: Optional[str] = None
    is_active: Optional[bool] = True


class UserCreate(UserBase):
    pass
    

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    surname: Optional[str] = None
    cas_id: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int

    class Config:
        from_attributes = True

class AMessageBase(BaseModel):
    message:str

class AMessageCreate(AMessageBase):
    sender_id:int
    receiver_id:int

class AMessageUpdate(AMessageBase):
    pass

class AMessageResponse(AMessageBase):
    id:int
    sender_id:int
    receiver_id:int
    send_at:datetime
    is_editted:bool
    is_deleted:bool
    class Config:
        from_attributes = True