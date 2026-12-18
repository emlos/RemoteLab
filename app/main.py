from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routes import api, config, participation_codes, web, calibration


app = FastAPI(title="badanie_demo1")

STATIC_DIR = Path(__file__).resolve().parent / "static"
WEB_DIR = Path(__file__).resolve().parent / "web"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return FileResponse(WEB_DIR / "not_found.html", status_code=404)

app.include_router(web.router)
app.include_router(api.router, prefix="/api/v1")
app.include_router(config.router, prefix="/api/v1")
app.include_router(participation_codes.router, prefix="/api/v1")
app.include_router(calibration.router, prefix="/api/v1")
