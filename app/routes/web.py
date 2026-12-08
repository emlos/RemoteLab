from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.database import get_config_by_participation_code


router = APIRouter(include_in_schema=False)
WEB_DIR = Path(__file__).resolve().parents[1] / "web"


@router.get("/")
def home(code: str | None = None) -> FileResponse:
    if code is not None:
        cleaned_code = code.strip()
        if not cleaned_code:
            return FileResponse(WEB_DIR / "not_found.html", status_code=404)

        if cleaned_code != "67":
            participation = get_config_by_participation_code(cleaned_code)
            if participation is None or not participation[0]:
                return FileResponse(WEB_DIR / "not_found.html", status_code=404)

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