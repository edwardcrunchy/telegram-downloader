from __future__ import annotations

import os
from pathlib import Path

from flask import Flask
from sqlalchemy import event

from app.extensions import db
from app.models import DownloadRun  # noqa: F401 — register model
from app.routes import bp as runs_bp


def create_app() -> Flask:
    root = Path(__file__).resolve().parent.parent
    instance_path = root / "instance"
    instance_path.mkdir(parents=True, exist_ok=True)
    (root / "storage" / "telegram").mkdir(parents=True, exist_ok=True)
    (root / "storage" / "downloads").mkdir(parents=True, exist_ok=True)

    app = Flask(
        __name__,
        instance_path=str(instance_path),
        template_folder=str(root / "templates"),
    )
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-insecure-change-me")
    default_db = f"sqlite:///{instance_path / 'telegram_downloader.db'}"
    database_url = os.environ.get("DATABASE_URL", default_db)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["WTF_CSRF_ENABLED"] = True
    if database_url.startswith("sqlite:"):
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "connect_args": {"check_same_thread": False},
        }

    db.init_app(app)
    app.register_blueprint(runs_bp)

    with app.app_context():
        engine = db.engine
        if engine.dialect.name == "sqlite":

            @event.listens_for(engine, "connect")
            def _sqlite_wal(dbapi_connection, _connection_record) -> None:  # type: ignore[no-untyped-def]
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.close()

        db.create_all()

    return app
