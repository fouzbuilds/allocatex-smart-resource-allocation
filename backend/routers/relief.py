import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from ..dependencies import get_current_user, get_db, require_admin, require_write
from ..models.relief_center import ReliefCenterRepo
from ..models.village import VillageRepo
from ..schemas.relief import CenterIn, VillageIn
from ..services import activity_service, relief_engine
from . import paginate

router = APIRouter(prefix="/api/relief", tags=["relief"])


# ---- centers CRUD ----
@router.get("/centers")
def list_centers(search: str = "", sort: str = "name", page: int = 1,
                 page_size: int = 100, conn=Depends(get_db),
                 user=Depends(get_current_user)):
    return paginate(ReliefCenterRepo.all(conn), search, sort, page, page_size,
                    ["name", "location"], ["name"])


@router.post("/centers")
def create_center(payload: CenterIn, conn=Depends(get_db),
                  user=Depends(require_write)):
    try:
        center = ReliefCenterRepo.create(conn, payload.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Center name already exists")
    relief_engine.connect_new_node(conn, center["name"], "center")
    activity_service.record(conn, "center_create", center["name"])
    return center


@router.put("/centers/{center_id}")
def update_center(center_id: int, payload: CenterIn, conn=Depends(get_db),
                  user=Depends(require_write)):
    existing = ReliefCenterRepo.get(conn, center_id)
    if existing is None:
        raise HTTPException(404, "Center not found")
    try:
        updated = ReliefCenterRepo.update(conn, center_id, payload.model_dump())
        relief_engine.rename_road_node(conn, existing["name"], updated["name"])
        relief_engine.connect_new_node(conn, updated["name"], "center")
        return updated
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Center name already exists")


@router.delete("/centers/{center_id}")
def delete_center(center_id: int, conn=Depends(get_db), user=Depends(require_admin)):
    existing = ReliefCenterRepo.get(conn, center_id)
    if existing is not None:
        relief_engine.remove_road_node(conn, existing["name"])
    if not ReliefCenterRepo.delete(conn, center_id):
        raise HTTPException(404, "Center not found")
    return {"deleted": True, "id": center_id}


# ---- villages CRUD ----
@router.get("/villages")
def list_villages(search: str = "", sort: str = "name", page: int = 1,
                  page_size: int = 100, conn=Depends(get_db),
                  user=Depends(get_current_user)):
    return paginate(VillageRepo.all(conn), search, sort, page, page_size,
                    ["name", "status"], ["name", "urgency", "population"])


@router.post("/villages")
def create_village(payload: VillageIn, conn=Depends(get_db),
                   user=Depends(require_write)):
    try:
        village = VillageRepo.create(conn, payload.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Village name already exists")
    relief_engine.connect_new_node(conn, village["name"], "village")
    activity_service.record(conn, "village_create", village["name"])
    return village


@router.put("/villages/{village_id}")
def update_village(village_id: int, payload: VillageIn, conn=Depends(get_db),
                   user=Depends(require_write)):
    existing = VillageRepo.get(conn, village_id)
    if existing is None:
        raise HTTPException(404, "Village not found")
    try:
        updated = VillageRepo.update(conn, village_id, payload.model_dump())
        relief_engine.rename_road_node(conn, existing["name"], updated["name"])
        relief_engine.connect_new_node(conn, updated["name"], "village")
        return updated
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Village name already exists")


@router.delete("/villages/{village_id}")
def delete_village(village_id: int, conn=Depends(get_db), user=Depends(require_admin)):
    existing = VillageRepo.get(conn, village_id)
    if existing is not None:
        relief_engine.remove_road_node(conn, existing["name"])
    if not VillageRepo.delete(conn, village_id):
        raise HTTPException(404, "Village not found")
    return {"deleted": True, "id": village_id}


# ---- graph / route / mst ----
@router.get("/graph")
def graph(conn=Depends(get_db), user=Depends(get_current_user)):
    return relief_engine.graph_payload(conn)


@router.get("/route")
def route(source: str, target: str, conn=Depends(get_db),
          user=Depends(get_current_user)):
    return relief_engine.route(conn, source, target)


@router.get("/mst")
def mst(conn=Depends(get_db), user=Depends(get_current_user)):
    return relief_engine.mst(conn)
