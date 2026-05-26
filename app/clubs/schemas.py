from pydantic import BaseModel


class StudentClubBase(BaseModel):
    name: str
    faculty: str
    patron: str


class StudentClubCreate(StudentClubBase):
    pass


class StudentClubUpdate(BaseModel):
    name: str | None = None
    faculty: str | None = None
    patron: str | None = None


class StudentClubResponse(StudentClubBase):
    id: int

    class Config:
        from_attributes = True