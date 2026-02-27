from fastapi.testclient import TestClient

from chutes_proxy.app import create_app


def test_healthz_ok():
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
