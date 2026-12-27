from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse

from ..dependencies import get_current_user, get_db
from ..services import report_service

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/summary")
def summary(conn=Depends(get_db), user=Depends(get_current_user)):
    return report_service.summary(conn)


@router.get("/seating.csv")
def seating_csv(conn=Depends(get_db), user=Depends(get_current_user)):
    return PlainTextResponse(report_service.seating_csv(conn),
                             media_type="text/csv")


@router.get("/dispatches.csv")
def dispatches_csv(conn=Depends(get_db), user=Depends(get_current_user)):
    return PlainTextResponse(report_service.dispatches_csv(conn),
                             media_type="text/csv")
