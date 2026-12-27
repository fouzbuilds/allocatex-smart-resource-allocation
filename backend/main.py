"""AllocateX — Smart Resource Allocation System Using Data Structures.

Run:  uvicorn backend.main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from .config import APP_NAME, FRONTEND_DIR, get_db_path
from .database import get_connection, init_db
from .routers import (dashboard, dispatch, inventory, invigilators,
                      relief, reports, rooms, search, seating, students,
                      visualizer)
from .seed import seed_if_empty
from .services.relief_engine import ensure_road_connectivity
from .services.seating_engine import CheckinManager


def create_app(db_path=None):
    app = FastAPI(title=APP_NAME,
                  description="Exam seating + flood relief dispatch, "
                              "powered by hand-written data structures.")
    app.state.db_path = db_path or get_db_path()
    app.state.checkin = CheckinManager()

    init_db(app.state.db_path)
    conn = get_connection(app.state.db_path)
    try:
        seed_if_empty(conn)
        # Connect points without road edges to the hub.
        ensure_road_connectivity(conn)
    finally:
        conn.close()

    for module in (dashboard, students, rooms, seating, invigilators,
                   relief, dispatch, inventory, search, reports, visualizer):
        app.include_router(module.router)

    @app.get("/api/health")
    def health():
        return {"status": "ok", "app": APP_NAME}

    @app.get("/api/developer-photo")
    def developer_photo():
        """Optional About-page photo (frontend/assets/developer-photo.jpg).

        Returns 204 when no photo file exists so the frontend can keep the
        initials fallback without a 404 error in the browser console.
        """
        photo = FRONTEND_DIR / "assets" / "developer-photo.jpg"
        if photo.exists():
            return FileResponse(photo, media_type="image/jpeg")
        return Response(status_code=204)

    @app.get("/")
    def index():
        index_file = FRONTEND_DIR / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        return JSONResponse({"app": APP_NAME, "status": "ok",
                             "docs": "/docs", "health": "/api/health"})

    if FRONTEND_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)),
                  name="static")
    return app


app = create_app()
