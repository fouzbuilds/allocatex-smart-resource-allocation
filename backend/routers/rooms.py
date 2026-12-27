from fastapi import APIRouter, Depends, HTTPException

from ..dependencies import get_current_user, get_db, require_admin, require_write
from ..models.room import RoomRepo
from ..schemas.room import RoomIn
from ..services import activity_service
from . import paginate

router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.get("")
def list_rooms(search: str = "", sort: str = "name", page: int = 1,
               page_size: int = 100, conn=Depends(get_db),
               user=Depends(get_current_user)):
    return paginate(RoomRepo.all(conn), search, sort, page, page_size,
                    ["name", "building"], ["name", "capacity"])


@router.post("")
def create_room(payload: RoomIn, conn=Depends(get_db), user=Depends(require_write)):
    room = RoomRepo.create(conn, payload.model_dump())
    activity_service.record(conn, "room_create", room["name"])
    return room


@router.put("/{room_id}")
def update_room(room_id: int, payload: RoomIn, conn=Depends(get_db),
                user=Depends(require_write)):
    if RoomRepo.get(conn, room_id) is None:
        raise HTTPException(404, "Room not found")
    return RoomRepo.update(conn, room_id, payload.model_dump())


@router.delete("/{room_id}")
def delete_room(room_id: int, conn=Depends(get_db), user=Depends(require_admin)):
    if not RoomRepo.delete(conn, room_id):
        raise HTTPException(404, "Room not found")
    return {"deleted": True, "id": room_id}
