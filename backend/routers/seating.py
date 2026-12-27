from fastapi import APIRouter, Depends, HTTPException, Request

from ..dependencies import get_current_user, get_db, require_write
from ..models.invigilator import all_duties
from ..schemas.seating import GenerateIn
from ..services import seating_engine

router = APIRouter(prefix="/api/seating", tags=["seating"])


@router.post("/generate")
def generate(payload: GenerateIn = GenerateIn(), conn=Depends(get_db),
             user=Depends(require_write)):
    return seating_engine.generate_plan(conn, payload.seed)


@router.get("/plan")
def plan(conn=Depends(get_db), user=Depends(get_current_user)):
    return seating_engine.plan_payload(conn)


@router.get("/search/{roll}")
def search(roll: str, conn=Depends(get_db), user=Depends(get_current_user)):
    result = seating_engine.search_roll(conn, roll)
    if result is None:
        raise HTTPException(404, "No seat found for this roll number")
    return result


@router.post("/duties/allocate")
def allocate_duties(conn=Depends(get_db), user=Depends(require_write)):
    return {"duties": seating_engine.allocate_duties(conn)}


@router.get("/duties")
def duties(conn=Depends(get_db), user=Depends(get_current_user)):
    return {"duties": all_duties(conn)}


@router.post("/checkin/reset")
def checkin_reset(request: Request, conn=Depends(get_db),
                  user=Depends(require_write)):
    return request.app.state.checkin.reset(conn)


@router.post("/checkin/next")
def checkin_next(request: Request, user=Depends(require_write)):
    return request.app.state.checkin.next()


@router.get("/checkin")
def checkin(request: Request, user=Depends(get_current_user)):
    return request.app.state.checkin.state()
