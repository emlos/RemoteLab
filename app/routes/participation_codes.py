from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.database import create_participation_codes


router = APIRouter(tags=["participation codes"])


class CreateCodesRequest(BaseModel):
    count: int = Field(gt=0, strict=True)


class CreateCodesResponse(BaseModel):
    studyId: str
    codes: list[str]


@router.post(
    "/studies/{studyId}/codes",
    status_code=201,
    response_model=CreateCodesResponse,
    responses={404: {"description": "Study config not found"}},
)
def create_codes(studyId: str, request: CreateCodesRequest) -> CreateCodesResponse:
    try:
        codes = create_participation_codes(studyId, request.count)
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail="Failed to create participation codes"
        ) from exc

    if codes is None:
        raise HTTPException(status_code=404, detail="Study config not found")

    return CreateCodesResponse(studyId=studyId, codes=codes)
