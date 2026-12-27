from pydantic import BaseModel, Field


class StudentIn(BaseModel):
    name: str = Field(min_length=1)
    roll: str = Field(min_length=1)
    section: str = Field(min_length=1)
    program: str = "BSAI"
