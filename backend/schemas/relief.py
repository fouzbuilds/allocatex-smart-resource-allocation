from pydantic import BaseModel, Field


class CenterIn(BaseModel):
    name: str = Field(min_length=1)
    location: str = ""
    food: int = Field(default=0, ge=0)
    water: int = Field(default=0, ge=0)
    medicine: int = Field(default=0, ge=0)
    tents: int = Field(default=0, ge=0)


class VillageIn(BaseModel):
    name: str = Field(min_length=1)
    population: int = Field(default=0, ge=0)
    urgency: int = Field(default=5, ge=1, le=10)
    food_needed: int = Field(default=0, ge=0)
    water_needed: int = Field(default=0, ge=0)
    medicine_needed: int = Field(default=0, ge=0)
    tents_needed: int = Field(default=0, ge=0)
    status: str = "pending"
