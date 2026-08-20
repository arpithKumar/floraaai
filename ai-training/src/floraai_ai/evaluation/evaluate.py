"""Evaluation entry point for FloraAI's crop-disease classifier.

Runs the trained model against the held-out test/ split — never touched
during training and never used in the early-stopping decision (which only
watches val/) — and reports per-class precision/recall/F1. That per-class
breakdown is the point: overall accuracy can look great while quietly
hiding weak performance on individual classes, especially the ones
balance_train_split() had to work hardest on.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from ultralytics import YOLO

logger = logging.getLogger(__name__)

_DEFAULT_BATCH = 64


def _load_test_manifest(processed_dir: Path, split: str) -> pd.DataFrame:
    """Read manifest.csv and filter to the requested split.

    Reads from the manifest rather than re-walking processed_dir/<split>/ —
    same reasoning as the exploration notebook: the manifest is the single
    source of truth for exactly which image belongs to which split.
    """
    manifest_path = processed_dir / "manifest.csv"
    if not manifest_path.is_file():
        raise FileNotFoundError(
            f"No manifest found at {manifest_path}. Run scripts/download_dataset.sh first."
        )
    manifest = pd.read_csv(manifest_path)
    subset = manifest[manifest["split"] == split].reset_index(drop=True)
    if subset.empty:
        raise ValueError(f"No rows found for split='{split}' in {manifest_path}.")
    return subset


def _run_predictions(
    model: YOLO, image_paths: list[str], device: str, imgsz: int, batch: int
) -> tuple[list[str], list[float]]:
    """Run batched inference, returning (predicted_label, confidence) per image.

    Evaluating at the same imgsz used for training (256) deliberately —
    evaluating at a different resolution than the model was trained on
    would be measuring something other than the model we actually shipped.

    stream=True makes predict() return a generator instead of holding all
    ~5,400 Results objects (each carrying image tensors) in memory at once.
    """
    predicted_labels: list[str] = []
    confidences: list[float] = []

    results = model.predict(
        source=image_paths, device=device, imgsz=imgsz, batch=batch, verbose=False, stream=True,
    )
    for result in results:
        assert result.probs is not None, "probs should always be populated for a classification model"
        top1_idx = int(result.probs.top1)
        predicted_labels.append(result.names[top1_idx])
        confidences.append(float(result.probs.top1conf))

    return predicted_labels, confidences


def evaluate(
    weights_path: Path,
    processed_dir: Path,
    output_dir: Path,
    split: str = "test",
    imgsz: int = 256,
    batch: int = _DEFAULT_BATCH,
    device: str = "mps",
) -> pd.DataFrame:
    """Evaluate weights_path against processed_dir's `split`, writing results to output_dir.

    Returns the per-class classification report as a DataFrame, sorted by
    recall ascending — the weakest classes are what's worth looking at
    first, not the strongest.
    """
    test_manifest = _load_test_manifest(processed_dir, split)
    logger.info("Evaluating on %d images from split='%s'.", len(test_manifest), split)

    model = YOLO(str(weights_path))
    predicted_labels, confidences = _run_predictions(
        model, test_manifest["path"].tolist(), device=device, imgsz=imgsz, batch=batch,
    )
    true_labels = test_manifest["label"].tolist()

    predictions_df = test_manifest.copy()
    predictions_df["predicted_label"] = predicted_labels
    predictions_df["confidence"] = confidences
    predictions_df["correct"] = predictions_df["label"] == predictions_df["predicted_label"]

    output_dir.mkdir(parents=True, exist_ok=True)
    predictions_csv = output_dir / "predictions.csv"
    predictions_df.to_csv(predictions_csv, index=False)
    logger.info("Per-image predictions written to %s", predictions_csv)

    overall_accuracy = accuracy_score(true_labels, predicted_labels)
    logger.info("Overall accuracy on '%s': %.4f", split, overall_accuracy)

    report_dict = classification_report(true_labels, predicted_labels, output_dict=True, zero_division=0)
    assert isinstance(report_dict, dict), "classification_report() should return a dict when output_dict=True" # output_dict=True guarantees this — narrows the type for the checker too
    # 'accuracy' is a bare float in this dict, unlike every other key (which
    # maps to a nested precision/recall/f1/support dict) — pd.DataFrame()
    # can't reconcile a scalar alongside dicts, so it's pulled out first
    # rather than left to break the conversion below.
    report_dict.pop("accuracy", None)
    report_df = pd.DataFrame(report_dict).transpose()

    class_rows = report_df.drop(index=["macro avg", "weighted avg"], errors="ignore")
    class_rows = class_rows.sort_values("recall")
    aggregate_rows = report_df.loc[report_df.index.intersection(["macro avg", "weighted avg"])]
    report_df = pd.concat([class_rows, aggregate_rows])

    report_csv = output_dir / "classification_report.csv"
    report_df.to_csv(report_csv)
    logger.info("Per-class report written to %s", report_csv)

    class_names = sorted(set(true_labels) | set(predicted_labels))
    cm = confusion_matrix(true_labels, predicted_labels, labels=class_names, normalize="true")

    fig, ax = plt.subplots(figsize=(14, 12))
    sns.heatmap(cm, xticklabels=class_names, yticklabels=class_names, cmap="viridis", ax=ax, cbar=True)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title(f"Confusion matrix (row-normalized) — {split} split, accuracy={overall_accuracy:.4f}")
    plt.xticks(rotation=90, fontsize=6)
    plt.yticks(fontsize=6)
    plt.tight_layout()

    confusion_png = output_dir / "confusion_matrix.png"
    fig.savefig(confusion_png, dpi=150)
    plt.close(fig)
    logger.info("Confusion matrix written to %s", confusion_png)

    return report_df


def _cli() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    parser = argparse.ArgumentParser(description="Evaluate the FloraAI crop-disease classifier.")
    parser.add_argument("--weights", type=Path, default=Path("models/train/weights/best.pt"))
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--split", type=str, default="test", choices=["train", "val", "test"])
    parser.add_argument("--imgsz", type=int, default=256)
    parser.add_argument("--batch", type=int, default=_DEFAULT_BATCH)
    parser.add_argument("--device", type=str, default="mps")
    args = parser.parse_args()

    output_dir = args.output_dir or args.weights.parent.parent / "evaluation"
    report_df = evaluate(
        args.weights, args.processed_dir, output_dir,
        split=args.split, imgsz=args.imgsz, batch=args.batch, device=args.device,
    )

    print("\nWeakest 10 classes by recall:")
    print(report_df.head(10).to_string())


if __name__ == "__main__":
    _cli()