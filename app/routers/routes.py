import time

from fastapi import APIRouter

from app.models.openai_api import HealthStatusResponse

router = APIRouter()


@router.get("/health", tags=["health"], response_model=HealthStatusResponse)
async def health_check() -> HealthStatusResponse:
    return HealthStatusResponse(created=int(time.time()))
