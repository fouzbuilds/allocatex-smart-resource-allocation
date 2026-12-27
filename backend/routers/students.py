import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from ..dependencies import get_current_user, get_db, require_admin, require_write
from ..models.student import StudentRepo
from ..schemas.student import StudentIn
from ..services import activity_service
from . import paginate

router = APIRouter(prefix="/api/students", tags=["students"])


@router.get("")
def list_students(search: str = "", sort: str = "roll", page: int = 1,
                  page_size: int = 100, conn=Depends(get_db),
                  user=Depends(get_current_user)):
    return paginate(StudentRepo.all(conn), search, sort, page, page_size,
                    ["name", "roll", "section", "program"],
                    ["roll", "name", "section"])


@router.post("")
def create_student(payload: StudentIn, conn=Depends(get_db),
                   user=Depends(require_write)):
    try:
        student = StudentRepo.create(conn, payload.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Roll number already exists")
    activity_service.record(conn, "student_create", f"{student['name']} ({student['roll']})")
    return student


@router.put("/{student_id}")
def update_student(student_id: int, payload: StudentIn, conn=Depends(get_db),
                   user=Depends(require_write)):
    if StudentRepo.get(conn, student_id) is None:
        raise HTTPException(404, "Student not found")
    try:
        return StudentRepo.update(conn, student_id, payload.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(400, "Roll number already exists")


@router.delete("/{student_id}")
def delete_student(student_id: int, conn=Depends(get_db),
                   user=Depends(require_admin)):
    if not StudentRepo.delete(conn, student_id):
        raise HTTPException(404, "Student not found")
    return {"deleted": True, "id": student_id}
