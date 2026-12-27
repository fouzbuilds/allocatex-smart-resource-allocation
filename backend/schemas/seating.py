from typing import Optional

from pydantic import BaseModel


class GenerateIn(BaseModel):
    seed: Optional[int] = None
