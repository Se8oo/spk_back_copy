from datetime import datetime

from pydantic import BaseModel


class StatementFileResponse(BaseModel):
    id: int
    file: str
    uploaded_at: datetime
    paper_id: int

    class Config:
        from_attributes = True


class ArchivedStatementFileResponse(BaseModel):
    id: int
    file: str
    archived_at: datetime
    paper_id: int

    class Config:
        from_attributes = True
