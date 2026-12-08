from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse




router = APIRouter(include_in_schema=False)
WEB_DIR = Path(__file__).resolve().parents[1] / "web"


@router.get("/")
def home() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")

@router.get("/calibration")
def calibration() -> FileResponse:
    return FileResponse(WEB_DIR / "calibration.html")

@router.get("/experiment")
def experiment() -> FileResponse:
    return FileResponse(WEB_DIR / "experiment.html")

@router.get("/{full_path:path}", status_code=404)
def not_found(full_path: str) -> FileResponse:
    return FileResponse(WEB_DIR / "not_found.html", status_code=404)
