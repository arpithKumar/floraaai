"""Integration tests for the FastAPI inference service.

These genuinely load the real trained model — no mocking — since the
predict endpoint's entire job is running real inference correctly, and a
mocked model wouldn't test anything meaningful. Skipped entirely (not
failed confusingly at app startup) if models/best.pt hasn't been copied
over yet.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from floraai_service.main import app, settings

pytestmark = pytest.mark.skipif(
    not settings.weights_path.is_file(),
    reason=f"No model weights at {settings.weights_path} — copy a trained "
    f"best.pt there before running these tests.",
)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


class TestHealth:
    def test_health_reports_model_loaded(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert body["model_loaded"] is True


class TestPredict:
    def test_predict_rejects_non_image_content_type(self, client: TestClient) -> None:
        response = client.post("/predict", files={"file": ("test.txt", b"not an image", "text/plain")})
        assert response.status_code == 400

    def test_predict_returns_disease_and_confidence(self, client: TestClient, tmp_path: Path) -> None:
        from PIL import Image

        image_path = tmp_path / "test_leaf.jpg"
        Image.new("RGB", (256, 256), color=(50, 120, 50)).save(image_path)

        with image_path.open("rb") as f:
            response = client.post("/predict", files={"file": ("test_leaf.jpg", f, "image/jpeg")})

        assert response.status_code == 200
        body = response.json()
        assert "disease" in body
        assert 0.0 <= body["confidence"] <= 1.0
        assert len(body["top5"]) == 5