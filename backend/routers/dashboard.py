from fastapi import APIRouter, Depends

from ..dependencies import get_current_user, get_db
from ..services import report_service

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/dashboard")
def dashboard(conn=Depends(get_db), user=Depends(get_current_user)):
    return report_service.dashboard(conn)
