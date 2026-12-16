from pathlib import Path

from fastapi.templating import Jinja2Templates

APP_DIRECTORY = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(
    directory=[
        APP_DIRECTORY / "shared" / "templates",
        APP_DIRECTORY / "features" / "goals" / "templates",
        APP_DIRECTORY / "features" / "agent" / "templates",
        APP_DIRECTORY / "features" / "dashboard" / "templates",
        APP_DIRECTORY / "features" / "gap_analysis" / "templates",
        APP_DIRECTORY / "features" / "progress" / "templates",
        APP_DIRECTORY / "features" / "skill_profile" / "templates",
    ]
)
