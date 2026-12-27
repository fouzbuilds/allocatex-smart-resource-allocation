from fastapi import APIRouter, Depends, HTTPException

from ..dependencies import get_current_user, get_db, require_admin, require_write
from ..models.invigilator import InvigilatorRepo
from ..schemas.invigilator import InvigilatorIn
from ..services import activity_service
from . import paginate

router = APIRouter(prefix="/api/invigilators", tags=["invigilators"])


@router.get("")
def list_invigilators(search: str = "", sort: str = "name", page: int = 1,
                      page_size: int = 100, conn=Depends(get_db),
                      user=Depends(get_current_user)):
    return paginate(InvigilatorRepo.all(conn), search, sort, page, page_size,
                    ["name", "department"], ["name", "experience", "duties"])


@router.post("")
def create_invigilator(payload: InvigilatorIn, conn=Depends(get_db),
                       user=Depends(require_write)):
    inv = InvigilatorRepo.create(conn, payload.model_dump())
    activity_service.record(conn, "invigilator_create", inv["name"])
    return inv


@router.put("/{invigilator_id}")
def update_invigilator(invigilator_id: int, payload: InvigilatorIn,
                       conn=Depends(get_db), user=Depends(require_write)):
    if InvigilatorRepo.get(conn, invigilator_id) is None:
        raise HTTPException(404, "Invigilator not found")
    return InvigilatorRepo.update(conn, invigilator_id, payload.model_dump())


@router.delete("/{invigilator_id}")
def delete_invigilator(invigilator_id: int, conn=Depends(get_db),
                       user=Depends(require_admin)):
    if not InvigilatorRepo.delete(conn, invigilator_id):
        raise HTTPException(404, "Invigilator not found")
    return {"deleted": True, "id": invigilator_id}
