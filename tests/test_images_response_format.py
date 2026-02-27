import base64

from fastapi.testclient import TestClient

from chutes_proxy.app import create_app


JPEG_BYTES = b"\xff\xd8\xff\xdb"


async def fake_generate_image_bytes(*args, **kwargs) -> bytes:
    return JPEG_BYTES


def test_images_returns_b64_json(monkeypatch):
    monkeypatch.setattr(
        "chutes_proxy.api.routes.images.generate_image_bytes",
        fake_generate_image_bytes,
    )

    app = create_app()
    with TestClient(app) as client:
        response = client.post(
            "/v1/images/generations",
            headers={"Authorization": "Bearer test-token"},
            json={"prompt": "hello", "response_format": "b64_json"},
        )

    assert response.status_code == 200
    item = response.json()["data"][0]
    assert "b64_json" in item
    assert "url" not in item
    assert item["b64_json"] == base64.b64encode(JPEG_BYTES).decode("ascii")


def test_images_returns_data_url(monkeypatch):
    monkeypatch.setattr(
        "chutes_proxy.api.routes.images.generate_image_bytes",
        fake_generate_image_bytes,
    )

    app = create_app()
    with TestClient(app) as client:
        response = client.post(
            "/v1/images/generations",
            headers={"Authorization": "Bearer test-token"},
            json={"prompt": "hello", "response_format": "url"},
        )

    assert response.status_code == 200
    item = response.json()["data"][0]
    assert "url" in item
    assert "b64_json" not in item
    assert item["url"].startswith("data:image/jpeg;base64,")
