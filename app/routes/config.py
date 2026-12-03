from typing import Any

from fastapi import APIRouter, HTTPException, Response
from psycopg.errors import CheckViolation, UniqueViolation

from app.database import delete_config_by_study_id, get_config_by_study_id, save_experiment


router = APIRouter(tags=["config"])


@router.post("/config", status_code=201)
def create_config(config: dict[str, Any]) -> dict[str, str]:
    plan = config.get("plan")
    study_id = plan.get("studyId") if isinstance(plan, dict) else None
    
    if not isinstance(study_id, str) or not study_id.strip():
        raise HTTPException(status_code=422, detail="plan.studyId is required")

    study = config.get("study")
    title = study.get("title") if isinstance(study, dict) else None
    name = title if isinstance(title, str) and title.strip() else study_id

    try:
        save_experiment(name, config)
    except UniqueViolation as exc:
        raise HTTPException(status_code=409, detail="Study ID already exists") from exc
    except CheckViolation as exc:
        raise HTTPException(status_code=422, detail="Config does not match required structure") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to save config") from exc

    return {"status": "saved", "studyId": study_id}


@router.get("/config")
def read_config(studyId: str) -> dict[str, Any]:
    try:
        config = get_config_by_study_id(studyId)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to read config") from exc

    if config is None:
        raise HTTPException(status_code=404, detail="Config not found")
    return config


@router.delete("/config", status_code=204)
def remove_config(studyId: str) -> Response:
    try:
        deleted = delete_config_by_study_id(studyId)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to delete config") from exc

    if not deleted:
        raise HTTPException(status_code=404, detail="Config not found")
    return Response(status_code=204)
