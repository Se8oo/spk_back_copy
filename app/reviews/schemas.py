from datetime import datetime

from pydantic import BaseModel, Field


class ReviewBase(BaseModel):
    text: str
    reviewer_id: int
    paper_id: int
    final_grade_id: int
    originality_id: int
    abstract_id: int
    illustrations_id: int
    interpretation_id: int
    language_id: int
    layout_id: int
    length_id: int
    nomenclature_id: int
    title_id: int 


class ReviewCreate(ReviewBase):
    pass


class ReviewUpdate(BaseModel):
    text: str | None = None
    reviewer_id: int | None = None
    final_grade_id: int | None = None
    originality_id: int | None = None
    paper_id: int | None = None
    abstract_id: int | None = None
    illustrations_id: int | None = None
    interpretation_id: int | None = None
    language_id: int | None = None 
    layout_id: int | None = None 
    length_id: int | None = None 
    nomenclature_id: int | None = None 
    title_id: int | None = None
    is_archived: bool | None = None


class ReviewResponse(ReviewBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        from_attributes = True

class ReviewFileResponse(BaseModel):
    id: int
    file: str
    uploaded_at: datetime
    review_id: int

    class Config:
        from_attributes = True

class ArchivedReviewFileResponse(BaseModel):
    id: int
    file: str
    archived_at: datetime
    review_id: int

    class Config:
        from_attributes = True
