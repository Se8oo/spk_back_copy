from pydantic import BaseModel, Field


class HTMLToPDFRequest(BaseModel):
    html: str = Field(...)
