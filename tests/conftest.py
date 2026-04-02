from __future__ import annotations

import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    application = create_app()
    application.config["TESTING"] = True
    application.config["WTF_CSRF_ENABLED"] = False
    yield application
    with application.app_context():
        db.drop_all()


@pytest.fixture()
def client(app):  # noqa: ANN001
    return app.test_client()
