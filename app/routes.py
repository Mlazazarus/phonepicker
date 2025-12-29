from __future__ import annotations

import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request

from .phonebook import PhoneBook


def _ensure_phonebook(app: Flask) -> PhoneBook:
    pb = getattr(app, "phonebook", None)
    if pb is not None:
        return pb

    csv_path = os.environ.get("CSV_PATH") or app.config.get("CSV_PATH")
    if not csv_path:
        raise RuntimeError("CSV_PATH is not set.")

    number_col = os.environ.get("CSV_COLUMN") or app.config.get("CSV_COLUMN", "Phone numbers")
    called_col = os.environ.get("CALLED_COLUMN") or app.config.get("CALLED_COLUMN", "Called")

    pb = PhoneBook(
        csv_path=Path(csv_path),
        number_column=str(number_col),
        called_column=str(called_col),
        display_fullname_col=os.environ.get("DISPLAY_FULLNAME_COL") or app.config.get("DISPLAY_FULLNAME_COL", "Full name"),
        display_jobtitle_col=os.environ.get("DISPLAY_JOBTITLE_COL") or app.config.get("DISPLAY_JOBTITLE_COL", "Job title"),
        display_subrole_col=os.environ.get("DISPLAY_SUBROLE_COL") or app.config.get("DISPLAY_SUBROLE_COL", "Sub Role"),
        display_industry_col=os.environ.get("DISPLAY_INDUSTRY_COL") or app.config.get("DISPLAY_INDUSTRY_COL", "Industry"),
    )
    app.phonebook = pb  # type: ignore[attr-defined]
    return pb


def register_routes(app: Flask) -> None:
    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/next")
    def api_next():
        pb = _ensure_phonebook(app)
        nxt = pb.pick_next()
        called_rows, uncalled_rows = pb.counts()

        if nxt is None:
            return jsonify(
                {
                    "number": None,
                    "phone_display": None,
                    "tel_uri": None,
                    "called_count": None,
                    "full_name": None,
                    "job_title": None,
                    "sub_role": None,
                    "industry": None,
                    "called_rows": called_rows,
                    "uncalled_rows": uncalled_rows,
                }
            )

        nxt["called_rows"] = called_rows
        nxt["uncalled_rows"] = uncalled_rows
        return jsonify(nxt)

    @app.post("/api/mark_called")
    def api_mark_called():
        pb = _ensure_phonebook(app)
        data = request.get_json(silent=True) or {}
        marked = pb.mark_called(data.get("number", ""))

        called_rows, uncalled_rows = pb.counts()
        return jsonify(
            {
                "ok": True,
                "marked": marked,
                "called_rows": called_rows,
                "uncalled_rows": uncalled_rows,
            }
        )
