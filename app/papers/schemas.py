from datetime import datetime

from pydantic import BaseModel, Field


class PaperBase(BaseModel):
    title: str
    keywords: str
    description: str
    submitter_id: int = Field(ge=0)
    club_id: int = Field(ge=0)
    submitter_phone: str

    statement_provided: bool | None = None
    drafted: bool | None = None
    submitted: bool | None = None
    approved: bool | None = None
    needs_revision: bool | None = None
    accepted: bool | None = None


class PaperCreate(PaperBase):
    pass


class PaperUpdate(BaseModel):
    title: str | None = None
    keywords: str | None = None
    description: str | None = None
    submitter_id: int | None = Field(default=None, ge=0)
    club_id: int | None = Field(default=None, ge=0)
    submitter_phone: str | None = None

    statement_provided: bool | None = None
    drafted: bool | None = None
    submitted: bool | None = None
    approved: bool | None = None
    needs_revision: bool | None = None
    accepted: bool | None = None


class PaperResponse(PaperBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True

class PMessageBase(BaseModel):
    message:str

class PMessageCreate(PMessageBase):
    sender_id:int
    receiver_id:int
    #paper_id:int

class PMessageUpdate(PMessageBase):
    pass

class PMessageResponse(PMessageBase):
    id:int
    sender_id:int
    receiver_id:int
    send_at:datetime
    is_editted:bool
    is_deleted:bool
    paper_id:int
    class Config:
        from_attributes = True