from typing import Optional

from pydantic import BaseModel


class DispatchIn(BaseModel):
    village_id: int
    center_id: Optional[int] = None
