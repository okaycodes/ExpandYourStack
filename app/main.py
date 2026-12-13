from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.core.database import (
    DEFAULT_DATABASE_PATH,
    create_database_engine,
    get_database_readiness,
)

APP_DIRECTORY = Path(__file__).parent


def create_app(database_path: Path = DEFAULT_DATABASE_PATH) -> FastAPI:
    application = FastAPI()
    application.state.database_engine = create_database_engine(database_path)
    templates = Jinja2Templates(directory=APP_DIRECTORY / "shared" / "templates")
    application.mount(
        "/static",
        StaticFiles(directory=APP_DIRECTORY / "shared" / "static"),
        name="static",
    )

    @application.get("/", name="dashboard")
    def dashboard(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context={},
        )

    @application.get("/health", name="health")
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

    return application


app = create_app()
