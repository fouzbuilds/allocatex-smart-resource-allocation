"""Data-structure visualizer API.

Auth required on every endpoint, but saving a practice session is
allowed for every role (including viewer): it only writes to the
caller's own practice history, never to shared allocation data.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..dependencies import get_current_user, get_db
from ..schemas.visualizer import SessionCreate, SessionOut
from ..services import visualizer_service

router = APIRouter(prefix="/api/visualizer", tags=["visualizer"])


@router.get("/topics")
def topics(user=Depends(get_current_user)):
    items = visualizer_service.list_topics()
    return {"items": items, "total": len(items)}


@router.get("/complexity")
def complexity(topic: Optional[str] = None,
               user=Depends(get_current_user)):
    try:
        result = visualizer_service.get_complexity(topic)
    except KeyError:
        raise HTTPException(404, f"Unknown visualizer topic: {topic}")
    if topic is None:
        return {"items": result, "total": len(result)}
    return result


@router.post("/sessions", response_model=SessionOut)
def save_session(payload: SessionCreate, conn=Depends(get_db),
                 user=Depends(get_current_user)):
    return visualizer_service.save_session(conn, user, payload.model_dump())


@router.get("/sessions")
def sessions(limit: int = Query(20, ge=1, le=100),
             conn=Depends(get_db), user=Depends(get_current_user)):
    items = visualizer_service.list_sessions(conn, user, limit)
    return {"items": items, "total": len(items)}


@router.get("/progress")
def progress(conn=Depends(get_db), user=Depends(get_current_user)):
    return visualizer_service.progress_summary(conn, user)
