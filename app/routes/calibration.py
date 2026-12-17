from fastapi import APIRouter, HTTPException, Response

from app.database import delete_calibration_by_participant_code


router = APIRouter(tags=["calibration"])

@router.delete("/calibration/{code}", status_code=204)
def remove_calibration(code: str) -> Response:
    try:
        deleted = delete_calibration_by_participant_code(code)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to delete calibration") from exc

    if not deleted:
        raise HTTPException(status_code=404, detail="Calibration not found")

    return Response(status_code=204)
