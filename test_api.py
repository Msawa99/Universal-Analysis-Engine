from fastapi.testclient import TestClient

from app import app
from library_catalog import LIBRARIES

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_library_catalog_and_status_are_complete():
    assert client.get("/libraries").json()["count"] == 69
    status = client.get("/libraries/status").json()
    assert status["count"] == len(LIBRARIES) == 69
    assert all("import_status" in item and "ready" in item for item in status["libraries"])


def test_system_info():
    response = client.get("/system/info")
    assert response.status_code == 200
    assert response.json()["device_policy"].startswith("CPU only")


def test_swagger_and_openapi():
    assert client.get("/docs").status_code == 200
    schema = client.get("/openapi.json").json()
    assert {"/health", "/libraries", "/libraries/status", "/system/info"} <= set(schema["paths"])
