from pydantic import BaseModel, Field


class InvigilatorIn(BaseModel):
    name: str = Field(min_length=1)
    department: str = Field(min_length=1)
    experience: int = Field(default=0, ge=0)
    duties: int = Field(default=0, ge=0)
