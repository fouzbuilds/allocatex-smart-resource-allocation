from fastapi import APIRouter, Depends

from ..dependencies import get_current_user, get_db, require_write
from ..schemas.dispatch import DispatchIn
from ..services import relief_engine

router = APIRouter(prefix="/api/relief", tags=["dispatch"])


@router.get("/dispatch/plan")
def dispatch_plan(conn=Depends(get_db), user=Depends(get_current_user)):
    return relief_engine.dispatch_plan(conn)


@router.post("/dispatch")
def create_dispatch(payload: DispatchIn, conn=Depends(get_db),
                    user=Depends(require_write)):
    return relief_engine.dispatch(conn, payload.village_id, payload.center_id)


@router.get("/dispatches")
def dispatches(conn=Depends(get_db), user=Depends(get_current_user)):
    return relief_engine.list_dispatches(conn)
