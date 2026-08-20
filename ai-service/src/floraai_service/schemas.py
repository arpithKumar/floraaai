"""Request/response models for the FloraAI inference API."""

from __future__ import annotations

from pydantic import BaseModel


class Top5Entry(BaseModel):
    label: str
    confidence: float


class PredictionResponse(BaseModel):
    disease: str
    confidence: float
    top5: list[Top5Entry]


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    device: str