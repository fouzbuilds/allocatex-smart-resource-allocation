from fastapi import APIRouter, Depends

from ..dependencies import get_current_user, get_db
from ..models.inventory import inventory_snapshot

router = APIRouter(prefix="/api", tags=["inventory"])


@router.get("/inventory")
def inventory(conn=Depends(get_db), user=Depends(get_current_user)):
    return inventory_snapshot(conn)
