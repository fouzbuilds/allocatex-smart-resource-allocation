"""Trie prefix search over student names (each word) and roll numbers."""

from fastapi import APIRouter, Depends

from ..datastructures import Trie, quick_sort
from ..dependencies import get_current_user, get_db
from ..models.student import StudentRepo

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("/students")
def search_students(q: str = "", conn=Depends(get_db),
                    user=Depends(get_current_user)):
    students = StudentRepo.all(conn)
    if not q:
        return {"items": []}
    trie = Trie()
    by_id = {}
    for s in students:
        by_id[s["id"]] = s
        trie.insert(s["name"], s["id"])
        for word in s["name"].split():
            trie.insert(word, s["id"])
        trie.insert(s["roll"], s["id"])
    ids = trie.search_prefix(q)
    items = quick_sort([by_id[i] for i in ids if i in by_id],
                       key=lambda s: s["roll"])
    return {"items": items}
