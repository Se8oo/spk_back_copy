from datetime import datetime

from pydantic import BaseModel


class FileResponse(BaseModel):
    id: int
    file: str
    file_type: str
    uploaded_at: datetime
    paper_id: int

    class Config:
        from_attributes = True
