import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.app import app

def test_home_page():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert b"Python DevOps CI/CD Project" in response.data

def test_health_endpoint():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"

def test_api_endpoint():
    response = app.test_client().get("/api")
    assert response.status_code == 200
    assert "message" in response.get_json()
