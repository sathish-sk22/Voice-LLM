import sys
from pathlib import Path
import pytest

# Ensure backend/ is on sys.path so `from app import ...` works
BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from app.config import TestingConfig
from app.extensions import db, revoked_tokens


@pytest.fixture
def app(tmp_path):
    """Create a fresh Flask app with an isolated in-memory SQLite DB per test."""
    class LocalTestConfig(TestingConfig):
        UPLOAD_FOLDER = str(tmp_path / "uploads")

    revoked_tokens.clear()
    flask_app = create_app(LocalTestConfig)

    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register_and_get_headers(client, email="owner@acme.test", business_name="Acme Corp"):
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test Owner",
            "email": email,
            "password": "StrongPassword123!",
            "business_name": business_name,
        },
    )
    assert res.status_code == 201, res.get_json()
    data = res.get_json()
    return {
        "Authorization": f"Bearer {data['access_token']}"
    }, data
