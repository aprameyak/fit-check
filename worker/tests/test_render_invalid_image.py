from __future__ import annotations

from fastapi.testclient import TestClient

from fitcheck_worker.app import WorkerConfig, create_app
from fitcheck_worker.echo import EchoBackend


def _client() -> TestClient:
    app = create_app(WorkerConfig(), backend=EchoBackend())
    return TestClient(app)


def test_rejects_an_unreadable_person_image():
    with _client() as client:
        response = client.post(
            "/render",
            files={
                "person": ("person.png", b"not an image", "image/png"),
                "garment": ("garment.png", _tiny_png(), "image/png"),
            },
            data={"region": "upper"},
        )
    assert response.status_code == 400
    assert "person" in response.json()["detail"]


def test_rejects_an_unreadable_garment_image():
    with _client() as client:
        response = client.post(
            "/render",
            files={
                "person": ("person.png", _tiny_png(), "image/png"),
                "garment": ("garment.png", b"\x00\x01\x02", "image/png"),
            },
            data={"region": "upper"},
        )
    assert response.status_code == 400
    assert "garment" in response.json()["detail"]


def _tiny_png() -> bytes:
    from io import BytesIO

    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (4, 4), "white").save(buffer, format="PNG")
    return buffer.getvalue()
