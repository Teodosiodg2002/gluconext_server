from fastapi import FastAPI
from fastapi.testclient import TestClient


def test_health():
    app = FastAPI()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
