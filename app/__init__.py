from __future__ import annotations

from pathlib import Path
from flask import Flask

from .routes import register_routes


def create_app() -> Flask:
    app = Flask(__name__)

    # Project root = folder containing run.py (one level above /app)
    project_root = Path(__file__).resolve().parents[1]

    # Defaults (override with env vars if you want)
    app.config["PROJECT_ROOT"] = str(project_root)
    app.config["CSV_PATH"] = str(project_root / "data" / "contacts.csv")
    app.config["CSV_COLUMN"] = "Phone numbers"   # matches your dataset
    app.config["CALLED_COLUMN"] = "Called"

    # Display fields at top of the page
    app.config["DISPLAY_FULLNAME_COL"] = "Full name"
    app.config["DISPLAY_JOBTITLE_COL"] = "Job title"
    app.config["DISPLAY_SUBROLE_COL"] = "Sub Role"
    app.config["DISPLAY_INDUSTRY_COL"] = "Industry"

    app.phonebook = None  # type: ignore[attr-defined]

    register_routes(app)
    return app
