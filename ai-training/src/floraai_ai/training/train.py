"""Training entry point for FloraAI's crop-disease classifier.

Fine-tunes a YOLO classification model (yolov8n-cls by default) on the
prepared PlantVillage split produced by prepare_dataset.py. Hyperparameters
live entirely in config/train_config.yaml — nothing here should need
editing to run a new experiment, only the config.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import torch
import yaml
from ultralytics import YOLO

logger = logging.getLogger(__name__)


def load_train_config(config_path: Path) -> dict:
    """Load train_config.yaml as a plain dict.

    Deliberately NOT a typed dataclass like DatasetConfig/SplitConfig in
    prepare_dataset.py: this config's keys map directly, 1:1, onto
    Ultralytics' own model.train() keyword arguments. Wrapping them in our
    own dataclass would just create a second place for the same
    "field silently drifted out of sync" bug we already hit twice in
    prepare_dataset.py — a thin pass-through avoids that entirely here.
    """
    with config_path.open("r") as f:
        return yaml.safe_load(f)


def _validate_device(requested_device: str) -> None:
    """Fail loudly if the configured device isn't actually available.

    Without this check, requesting 'mps' on a machine where it's
    unavailable doesn't error — Ultralytics silently falls back to CPU,
    and training just becomes much slower with no warning at all.
    """
    if requested_device == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError(
            "train_config.yaml requests device='mps' but MPS is not "
            "available on this machine (torch.backends.mps.is_available() "
            "returned False). Training would silently fall back to CPU "
            "without this check."
        )


def _validate_processed_dir(processed_dir: Path) -> None:
    """Fail fast with a clear message if the dataset isn't prepared yet."""
    train_dir = processed_dir / "train"
    val_dir = processed_dir / "val"
    if not train_dir.is_dir() or not val_dir.is_dir():
        found = (
            sorted(p.name for p in processed_dir.iterdir())
            if processed_dir.exists()
            else "directory does not exist"
        )
        raise FileNotFoundError(
            f"Expected '{processed_dir}' to contain 'train/' and 'val/' "
            f"subfolders. Found: {found}. Run scripts/download_dataset.sh first."
        )


def _resolve_best_weights(model: YOLO, models_dir: Path, run_name: str) -> Path:
    """Locate best.pt after training.

    Deliberately doesn't trust a single Ultralytics return-value attribute
    (documentation on this was inconclusive, and behavior has reportedly
    varied across versions/tasks) — prefers model.trainer.save_dir when
    present, and falls back to Ultralytics' stable on-disk convention
    (<project>/<name*>/weights/best.pt), globbing to handle the run folder
    being auto-incremented (name2, name3, ...) on repeated runs rather than
    silently overwritten — which is a real feature worth keeping, since it
    preserves every past experiment's output instead of clobbering it.
    """
    candidates: list[Path] = []

    trainer = getattr(model, "trainer", None)
    if trainer is not None and getattr(trainer, "save_dir", None):
        candidates.append(Path(trainer.save_dir) / "weights" / "best.pt")

    candidates.extend(sorted(models_dir.glob(f"{run_name}*/weights/best.pt")))

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    raise FileNotFoundError(
        f"Could not locate best.pt after training. Checked: {candidates}. "
        f"Inspect {models_dir} manually for the actual run output."
    )


def train(processed_dir: Path, config_path: Path, models_dir: Path) -> Path:
    """Fine-tune the classifier and return the path to its best weights."""
    _validate_processed_dir(processed_dir)

    config = dict(load_train_config(config_path))
    checkpoint = config.pop("model")  # not a train() kwarg — used to load the base model
    run_name = config.get("name", "floraai_run")

    _validate_device(config.get("device", ""))

    logger.info("Loading base checkpoint: %s", checkpoint)
    model = YOLO(checkpoint)

    logger.info("Starting training — data=%s, config=%s", processed_dir, config_path)
    model.train(data=str(processed_dir), project=str(models_dir), **config)

    best_weights = _resolve_best_weights(model, models_dir, run_name)
    logger.info("Training complete. Best weights: %s", best_weights)
    return best_weights


def _cli() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    parser = argparse.ArgumentParser(description="Train the FloraAI crop-disease classifier.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--config", type=Path, default=Path("config/train_config.yaml"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    args = parser.parse_args()

    train(args.processed_dir, args.config, args.models_dir)


if __name__ == "__main__":
    _cli()