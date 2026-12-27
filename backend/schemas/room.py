from pydantic import BaseModel, Field


class RoomIn(BaseModel):
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    rows: int = Field(gt=0)
    cols: int = Field(gt=0)
    building: str = "Main Block"
