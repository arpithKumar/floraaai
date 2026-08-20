"""Model loading and prediction logic."""

from __future__ import annotations

import io
import logging
from pathlib import Path

import torch
from PIL import Image
from ultralytics import YOLO

logger = logging.getLogger(__name__)


def resolve_device() -> str:
    """Prefer MPS locally, fall back to CPU.

    Unlike the training pipeline (which requires MPS explicitly and fails
    loudly without it), this service is allowed to run on CPU-only hosts —
    it may eventually deploy to a free-tier cloud box with no GPU at all,
    per the plan's deployment path. Slower inference there is acceptable;
    refusing to start is not.
    """
    return "mps" if torch.backends.mps.is_available() else "cpu"


class DiseaseClassifier:
    """Thin wrapper around a loaded YOLO classification model."""

    def __init__(self, weights_path: Path) -> None:
        if not weights_path.is_file():
            raise FileNotFoundError(
                f"Model weights not found at {weights_path}. Copy a trained "
                f"best.pt from ai-training/models/<run>/weights/best.pt here, "
                f"or set MODEL_WEIGHTS_PATH to point at it."
            )
        self.device = resolve_device()
        logger.info("Loading model from %s onto device=%s", weights_path, self.device)
        self.model = YOLO(str(weights_path))

    def predict(self, image_bytes: bytes) -> dict:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        results = self.model.predict(source=image, device=self.device, verbose=False)
        result = results[0]
        assert result.probs is not None  # always populated for a classification model

        top1_idx = int(result.probs.top1)
        top5_idx = [int(i) for i in result.probs.top5]
        top5_conf = [float(c) for c in result.probs.top5conf]

        return {
            "disease": result.names[top1_idx],
            "confidence": float(result.probs.top1conf),
            "top5": [
                {"label": result.names[idx], "confidence": conf}
                for idx, conf in zip(top5_idx, top5_conf)
            ],
        }