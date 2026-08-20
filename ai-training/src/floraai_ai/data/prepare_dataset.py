"""Dataset acquisition and train/val/test preparation for FloraAI.

Responsibilities of this module, deliberately kept separate:
  1. ensure_dataset_downloaded() — idempotent: only hits the network if the
     data genuinely isn't present yet.
  2. build_manifest()            — walks the downloaded class folders into a
     single pandas DataFrame of (path, label).
  3. split_manifest()            — stratified train/val/test split.
  4. materialize_split()         — lays the split out on disk in the folder
     layout Ultralytics classification expects: <split>/<class>/<image>.

Callers (a notebook, train.py, or the CLI at the bottom of this file) should
only ever need prepare_dataset() — the rest are exposed individually mainly
so tests can exercise each step without a real network call.
"""

from __future__ import annotations

import argparse
import logging
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import requests
import yaml
from PIL import Image, UnidentifiedImageError
from sklearn.model_selection import train_test_split
from tqdm import tqdm

logger = logging.getLogger(__name__)

# Chunk size for streamed downloads. 1 MiB balances syscall overhead against
# memory footprint — irrelevant on 32GB unified memory, but there's no reason
# to buffer the whole ~2GB archive in RAM when streaming to disk is free.
_DOWNLOAD_CHUNK_BYTES = 1024 * 1024


@dataclass(frozen=True)
class DatasetConfig:
    """Typed view over dataset_config.yaml's `dataset:` section."""

    name: str
    source_url: str
    extracted_root_dirname: str
    variant_subpath: str
    min_expected_classes: int
    min_expected_images: int


@dataclass(frozen=True)
class SplitConfig:
    """Typed view over dataset_config.yaml's `split:` section."""

    train_ratio: float
    val_ratio: float
    test_ratio: float
    random_seed: int
    balance_max_ratio: float | None = None

    def __post_init__(self) -> None:
        total = self.train_ratio + self.val_ratio + self.test_ratio
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"split ratios must sum to 1.0, got {total} "
                f"(train={self.train_ratio}, val={self.val_ratio}, test={self.test_ratio})"
            )


def load_config(config_path: Path) -> tuple[DatasetConfig, SplitConfig]:
    """Load and validate dataset_config.yaml into typed configs.

    Raising early on a malformed config (e.g. ratios that don't sum to 1)
    is much cheaper than discovering it after a 10-minute download.
    """
    with config_path.open("r") as f:
        raw = yaml.safe_load(f)

    dataset_cfg = DatasetConfig(**raw["dataset"])
    split_cfg = SplitConfig(**raw["split"])
    return dataset_cfg, split_cfg


def _class_root_is_present(raw_dir: Path, cfg: DatasetConfig) -> Path | None:
    """Return the class-folder root if a valid-looking dataset already exists.

    Returns None if it's missing or looks incomplete (too few classes/images),
    so a partial prior download is treated as "not present" and re-fetched
    rather than silently trained on.
    """
    class_root = raw_dir / cfg.extracted_root_dirname / cfg.variant_subpath
    if not class_root.is_dir():
        return None

    class_dirs = [p for p in class_root.iterdir() if p.is_dir()]
    if len(class_dirs) < cfg.min_expected_classes:
        logger.warning(
            "Found %s at %s but only %d class folders (expected >= %d) — "
            "treating as incomplete and re-downloading.",
            cfg.extracted_root_dirname, class_root, len(class_dirs), cfg.min_expected_classes,
        )
        return None

    image_count = sum(1 for _ in class_root.rglob("*") if _.is_file())
    if image_count < cfg.min_expected_images:
        logger.warning(
            "Found %s but only %d images (expected >= %d) — re-downloading.",
            class_root, image_count, cfg.min_expected_images,
        )
        return None

    return class_root


def _download_with_progress(url: str, dest_zip: Path) -> None:
    """Stream `url` to `dest_zip` with a progress bar.

    Streaming (rather than requests.get(url).content) matters here: the
    PlantVillage archive is on the order of ~2GB. Buffering that fully in
    memory before writing would be wasteful even with 32GB of RAM, and
    gives no progress feedback for what would otherwise look like a hang.
    """
    response = requests.get(url, stream=True, timeout=30)
    response.raise_for_status()

    total_bytes = int(response.headers.get("content-length", 0))
    dest_zip.parent.mkdir(parents=True, exist_ok=True)

    with dest_zip.open("wb") as f, tqdm(
        total=total_bytes, unit="B", unit_scale=True, desc="Downloading PlantVillage"
    ) as bar:
        for chunk in response.iter_content(chunk_size=_DOWNLOAD_CHUNK_BYTES):
            f.write(chunk)
            bar.update(len(chunk))


def ensure_dataset_downloaded(raw_dir: Path, cfg: DatasetConfig) -> Path:
    """Guarantee the PlantVillage color-variant dataset exists under raw_dir.

    Idempotent: if a complete-looking copy is already present, this does
    nothing and makes no network request. Safe to call at the top of every
    notebook/script without worrying about re-downloading 54k images.

    Returns the path to the folder containing one subfolder per class.
    """
    existing = _class_root_is_present(raw_dir, cfg)
    if existing is not None:
        logger.info("Dataset already present at %s — skipping download.", existing)
        return existing

    raw_dir.mkdir(parents=True, exist_ok=True)
    zip_path = raw_dir / "plantvillage_download.zip"

    logger.info("Downloading PlantVillage dataset from %s ...", cfg.source_url)
    _download_with_progress(cfg.source_url, zip_path)

    logger.info("Extracting archive to %s ...", raw_dir)
    variant_prefix = f"{cfg.extracted_root_dirname}/{cfg.variant_subpath}/"
    with zipfile.ZipFile(zip_path) as zf:
        # The repo also ships grayscale/ and segmented/ variants we never use
        # (a real phone photo is neither) — extracting only the color/
        # subtree avoids ~1.5-2GB of dead weight on disk. Zip entries always
        # use forward slashes regardless of OS, so this prefix match is safe.
        members = [m for m in zf.namelist() if m.startswith(variant_prefix)]
        if not members:
            raise RuntimeError(
                f"No archive members found under expected prefix '{variant_prefix}'. "
                f"The mirror's layout may have changed — check dataset_config.yaml."
            )
        zf.extractall(raw_dir, members=members)

    class_root = _class_root_is_present(raw_dir, cfg)
    if class_root is None:
        found = sorted(p.name for p in raw_dir.iterdir())
        raise RuntimeError(
            f"Extraction completed but expected structure not found at "
            f"'{cfg.extracted_root_dirname}/{cfg.variant_subpath}'. "
            f"Top-level contents of {raw_dir}: {found}. "
            f"The mirror's layout may have changed — check dataset_config.yaml."
        )

    # Only delete the zip once extraction is confirmed valid — keeps the
    # archive around for retry/inspection if validation fails, instead of
    # forcing a full ~2GB re-download to debug.
    zip_path.unlink()

    logger.info("Dataset ready at %s", class_root)
    return class_root


def _is_valid_image(path: Path) -> bool:
    """Return True if `path` opens as a valid image.

    PlantVillage is generally clean, but any dataset downloaded as a bulk
    zip can contain a handful of truncated/corrupt files. Catching that here
    means a bad file fails during dataset prep (fast, obvious) instead of
    mid-training an hour in.
    """
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except (UnidentifiedImageError, OSError):
        logger.warning("Skipping unreadable image: %s", path)
        return False


def build_manifest(class_root: Path) -> pd.DataFrame:
    """Walk class_root into a DataFrame of (path, label) rows.

    A manifest DataFrame (rather than acting directly on the filesystem)
    is the point where pandas earns its place: it lets us inspect class
    balance, filter, and reason about the dataset as data before we touch
    a single file on disk.
    """
    rows: list[dict[str, str]] = []
    class_dirs = sorted(p for p in class_root.iterdir() if p.is_dir())

    for class_dir in tqdm(class_dirs, desc="Scanning classes"):
        image_paths = [
            p for p in class_dir.iterdir()
            if p.suffix.lower() in {".jpg", ".jpeg", ".png"}
        ]
        for image_path in image_paths:
            if _is_valid_image(image_path):
                # Store absolute paths — manifest.csv gets read from wherever
                # (a notebook, a future script, a different cwd entirely),
                # and a relative path is only ever valid from the one
                # directory it happened to be written from.
                rows.append({"path": str(image_path.resolve()), "label": class_dir.name})

    manifest = pd.DataFrame(rows)
    logger.info(
        "Built manifest: %d valid images across %d classes.",
        len(manifest), manifest["label"].nunique(),
    )

    class_counts = manifest["label"].value_counts()
    sparse_classes = class_counts[class_counts < 10]
    if not sparse_classes.empty:
        logger.warning(
            "Classes with fewer than 10 images (may be unreliable to train/evaluate): %s",
            sparse_classes.to_dict(),
        )

    return manifest


def split_manifest(manifest: pd.DataFrame, split_cfg: SplitConfig) -> pd.DataFrame:
    """Add a 'split' column (train/val/test) via stratified sampling.

    Two-step split (train vs rest, then rest -> val/test) because
    scikit-learn's train_test_split only does two-way splits. Stratifying
    on both steps keeps class balance consistent across all three sets —
    important with imbalanced classes so val/test remain representative.
    """
    train_df, rest_df = train_test_split(
        manifest,
        train_size=split_cfg.train_ratio,
        stratify=manifest["label"],
        random_state=split_cfg.random_seed,
    )

    # rest_df holds (val_ratio + test_ratio) of the data; split it so the
    # *relative* proportion between val and test is preserved.
    relative_val_size = split_cfg.val_ratio / (split_cfg.val_ratio + split_cfg.test_ratio)
    val_df, test_df = train_test_split(
        rest_df,
        train_size=relative_val_size,
        stratify=rest_df["label"],
        random_state=split_cfg.random_seed,
    )

    train_df = train_df.assign(split="train")
    val_df = val_df.assign(split="val")
    test_df = test_df.assign(split="test")

    result = pd.concat([train_df, val_df, test_df], ignore_index=True)
    logger.info(
        "Split sizes — train: %d, val: %d, test: %d",
        len(train_df), len(val_df), len(test_df),
    )
    return result


def balance_train_split(manifest: pd.DataFrame, max_ratio: float | None, seed: int) -> pd.DataFrame:
    """Oversample under-represented classes within the train split only.

    val/test rows are returned completely untouched — evaluation must stay
    on the true, real data distribution to be an honest measure of accuracy.
    Only train is rebalanced, since it's what actually shapes what the
    model learns.

    max_ratio caps imbalance relative to the largest class (e.g. 5.0 means
    no class's train count may fall below 1/5th of the largest class's).
    Classes already above the floor are left alone — this narrows extreme
    imbalance without fully equalizing every class, which would mean
    training on mostly-duplicated data for the sparsest ones.
    """
    if max_ratio is None:
        logger.info("balance_max_ratio is None — skipping train-split balancing.")
        return manifest

    train_df = manifest[manifest["split"] == "train"]
    other_df = manifest[manifest["split"] != "train"]

    class_counts = train_df["label"].value_counts()
    floor = int(class_counts.max() / max_ratio)

    oversampled_parts = [train_df]
    n_classes_boosted = 0
    for label, count in class_counts.items():
        if count >= floor:
            continue
        class_rows = train_df[train_df["label"] == label]
        extra = class_rows.sample(n=floor - count, replace=True, random_state=seed)
        oversampled_parts.append(extra)
        n_classes_boosted += 1

    balanced_train_df = pd.concat(oversampled_parts, ignore_index=True)
    logger.info(
        "Balanced train split: floor=%d images/class (max_ratio=%.1f), %d classes oversampled.",
        floor, max_ratio, n_classes_boosted,
    )
    return pd.concat([balanced_train_df, other_df], ignore_index=True)


def materialize_split(manifest: pd.DataFrame, processed_dir: Path, force: bool = False) -> None:
    """Lay the split out on disk as processed_dir/<split>/<class>/<image>.

    Uses symlinks, not file copies. PlantVillage's color variant is ~1-2GB;
    copying every image into processed/ as well as keeping it in raw/ would
    double disk usage for zero benefit — Ultralytics only needs a path to
    read from, and a symlink resolves identically. On macOS (APFS) this
    needs no special permissions, unlike on Windows.
    """
    if processed_dir.exists() and any(processed_dir.iterdir()):
        if not force:
            logger.info(
                "%s already populated — skipping (pass force=True to rebuild).",
                processed_dir,
            )
            return
        logger.info("force=True — removing existing %s", processed_dir)
        shutil.rmtree(processed_dir)

    for i, row in enumerate(tqdm(manifest.itertuples(index=False), total=len(manifest), desc="Linking files")):
        # Explicit str() casts: pandas' itertuples() types each field as a
        # broad Scalar union (it can't know our columns are all strings at
        # the type level), which pyright correctly refuses to pass to
        # Path(). str() is a no-op at runtime here and satisfies the checker.
        source = Path(str(row.path))
        target_dir = processed_dir / str(row.split) / str(row.label)
        target_dir.mkdir(parents=True, exist_ok=True)
        # Row index prefix: once balance_train_split() introduces duplicate
        # rows for the same source image, source.name alone would collide
        # and silently collapse duplicates into a single symlink.
        target = target_dir / f"{i}_{source.name}"
        if not target.exists():
            target.symlink_to(source.resolve())

    manifest_csv = processed_dir / "manifest.csv"
    manifest.to_csv(manifest_csv, index=False)
    logger.info("Manifest written to %s for traceability.", manifest_csv)


def prepare_dataset(raw_dir: Path, processed_dir: Path, config_path: Path, force: bool = False) -> Path:
    """End-to-end entry point: download if needed, split, materialize.

    This is the one function a notebook or train.py should actually call.
    """
    dataset_cfg, split_cfg = load_config(config_path)
    class_root = ensure_dataset_downloaded(raw_dir, dataset_cfg)
    manifest = build_manifest(class_root)
    split = split_manifest(manifest, split_cfg)
    split = balance_train_split(split, split_cfg.balance_max_ratio, split_cfg.random_seed)
    materialize_split(split, processed_dir, force=force)
    return processed_dir


def _cli() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    parser = argparse.ArgumentParser(description="Download and prepare the FloraAI training dataset.")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--config", type=Path, default=Path("config/dataset_config.yaml"))
    parser.add_argument("--force", action="store_true", help="Rebuild processed/ even if already populated.")
    args = parser.parse_args()

    prepare_dataset(args.raw_dir, args.processed_dir, args.config, force=args.force)


if __name__ == "__main__":
    _cli()