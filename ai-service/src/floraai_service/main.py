"""FastAPI application exposing the FloraAI disease classifier."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic_settings import BaseSettings, SettingsConfigDict

from floraai_service.inference import DiseaseClassifier
from floraai_service.schemas import HealthResponse, PredictionResponse

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    weights_path: Path = Path("models/best.pt")


settings = Settings()
_classifier: Optional[DiseaseClassifier] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _classifier
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    _classifier = DiseaseClassifier(settings.weights_path)
    yield
    _classifier = None


app = FastAPI(title="FloraAI Inference Service", lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        model_loaded=_classifier is not None,
        device=_classifier.device if _classifier else "unknown",
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...)) -> PredictionResponse:
    if _classifier is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet.")

    if file.content_type not in {"image/jpeg", "image/png"}:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported content type: {file.content_type}. Expected image/jpeg or image/png.",
        )

    image_bytes = await file.read()
    result = _classifier.predict(image_bytes)
    return PredictionResponse(**result)