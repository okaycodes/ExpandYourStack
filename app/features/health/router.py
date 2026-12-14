from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.core.database import get_database_readiness

router = APIRouter()


@router.get("/health", name="health")
def health(
    database_ready: bool = Depends(get_database_readiness),
) -> JSONResponse:
    if not database_ready:
        return JSONResponse(
            status_code=503,
            content={"status": "unavailable", "database": "unavailable"},
        )
    return JSONResponse(
        status_code=200,
        content={"status": "ok", "database": "ready"},
    )
