"""Tests for dataset splitting logic.

Deliberately does NOT test ensure_dataset_downloaded() against the real
network — a unit test suite that depends on GitHub being reachable is
flaky by design and slow in CI. Instead we test:
  1. The idempotency check (_class_root_is_present) using a fake folder.
  2. The split/materialize logic using a small synthetic dataset, which
     is what's actually likely to have a bug worth catching.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image
import pandas as pd

from floraai_ai.data.prepare_dataset import (
    DatasetConfig,
    SplitConfig,
    _class_root_is_present,
    balance_train_split,
    build_manifest,
    materialize_split,
    split_manifest,
)


@pytest.fixture
def dataset_cfg() -> DatasetConfig:
    return DatasetConfig(
        name="plantvillage-test",
        source_url="https://example.invalid/never-called.zip",
        extracted_root_dirname="PlantVillage-Dataset-master",
        variant_subpath="raw/color",
        min_expected_classes=2,
        min_expected_images=10,
    )


@pytest.fixture
def split_cfg() -> SplitConfig:
    return SplitConfig(train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, random_seed=42)


def _make_fake_dataset(root: Path, class_names: list[str], images_per_class: int) -> Path:
    """Build a tiny real (but synthetic) image dataset for tests to run against."""
    class_root = root / "PlantVillage-Dataset-master" / "raw" / "color"
    for class_name in class_names:
        class_dir = class_root / class_name
        class_dir.mkdir(parents=True)
        for i in range(images_per_class):
            # A real, valid 8x8 JPEG — not just bytes — so _is_valid_image
            # (PIL.Image.verify) genuinely exercises the check.
            Image.new("RGB", (8, 8), color=(i % 255, 0, 0)).save(class_dir / f"img_{i}.jpg")
    return class_root


class TestSplitConfig:
    def test_rejects_ratios_that_dont_sum_to_one(self) -> None:
        with pytest.raises(ValueError, match="must sum to 1.0"):
            SplitConfig(train_ratio=0.8, val_ratio=0.1, test_ratio=0.5, random_seed=42)


class TestClassRootIsPresent:
    def test_missing_dir_returns_none(self, tmp_path: Path, dataset_cfg: DatasetConfig) -> None:
        assert _class_root_is_present(tmp_path, dataset_cfg) is None

    def test_incomplete_dataset_returns_none(self, tmp_path: Path, dataset_cfg: DatasetConfig) -> None:
        # Only 1 class, min_expected_classes=2 — should be rejected as incomplete.
        _make_fake_dataset(tmp_path, class_names=["only_one_class"], images_per_class=20)
        assert _class_root_is_present(tmp_path, dataset_cfg) is None

    def test_complete_dataset_returns_path(self, tmp_path: Path, dataset_cfg: DatasetConfig) -> None:
        _make_fake_dataset(tmp_path, class_names=["class_a", "class_b"], images_per_class=10)
        result = _class_root_is_present(tmp_path, dataset_cfg)
        assert result is not None
        assert result.name == "color"


class TestSplitAndMaterialize:
    def test_split_covers_every_image_exactly_once(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(
            tmp_path, class_names=["class_a", "class_b", "class_c"], images_per_class=20
        )
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        # No leakage: every source path appears in exactly one split.
        assert split["path"].is_unique
        assert set(split["split"]) == {"train", "val", "test"}
        assert len(split) == len(manifest)

    def test_split_is_stratified_per_class(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(
            tmp_path, class_names=["class_a", "class_b"], images_per_class=20
        )
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        # Every class must appear in every split — a class silently missing
        # from val/test is a real bug (untestable model behavior for that class).
        for class_name in ["class_a", "class_b"]:
            class_splits = set(split[split["label"] == class_name]["split"])
            assert class_splits == {"train", "val", "test"}

    def test_materialize_creates_expected_layout(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(tmp_path, class_names=["class_a"], images_per_class=20)
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        processed_dir = tmp_path / "processed"
        materialize_split(split, processed_dir)

        assert (processed_dir / "train" / "class_a").is_dir()
        assert (processed_dir / "val" / "class_a").is_dir()
        assert (processed_dir / "test" / "class_a").is_dir()
        assert (processed_dir / "manifest.csv").is_file()

        # Confirm real symlinks, not copies — this is the disk-usage guarantee.
        linked_file = next((processed_dir / "train" / "class_a").iterdir())
        assert linked_file.is_symlink()

    def test_materialize_is_idempotent_without_force(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(tmp_path, class_names=["class_a"], images_per_class=10)
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        processed_dir = tmp_path / "processed"
        materialize_split(split, processed_dir)
        marker = processed_dir / "sentinel.txt"
        marker.write_text("do not touch")

        materialize_split(split, processed_dir)  # should skip, not rebuild
        assert marker.exists()
        
class TestBalanceTrainSplit:
    def test_val_and_test_are_never_modified(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(tmp_path, class_names=["common", "rare"], images_per_class=20)
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        rare_train = split[(split["label"] == "rare") & (split["split"] == "train")]
        keep = rare_train.iloc[:2]
        trimmed = pd.concat([split[~split.index.isin(rare_train.index)], keep], ignore_index=True)

        val_test_before = trimmed[trimmed["split"] != "train"].copy()
        balanced = balance_train_split(trimmed, max_ratio=5.0, seed=42)
        val_test_after = balanced[balanced["split"] != "train"]

        assert len(val_test_after) == len(val_test_before)
        assert set(val_test_after["path"]) == set(val_test_before["path"])

    def test_none_max_ratio_is_a_noop(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(tmp_path, class_names=["a", "b"], images_per_class=20)
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)
        result = balance_train_split(split, max_ratio=None, seed=42)
        assert len(result) == len(split)

    def test_minority_class_reaches_floor(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(tmp_path, class_names=["common", "rare"], images_per_class=20)
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        rare_train = split[(split["label"] == "rare") & (split["split"] == "train")]
        keep = rare_train.iloc[:2]
        trimmed = pd.concat([split[~split.index.isin(rare_train.index)], keep], ignore_index=True)

        balanced = balance_train_split(trimmed, max_ratio=2.0, seed=42)
        common_count = len(balanced[(balanced["label"] == "common") & (balanced["split"] == "train")])
        rare_count = len(balanced[(balanced["label"] == "rare") & (balanced["split"] == "train")])

        assert rare_count >= common_count / 2.0


class TestMaterializeHandlesDuplicates:
    def test_duplicate_rows_produce_distinct_symlinks(self, tmp_path: Path, split_cfg: SplitConfig) -> None:
        class_root = _make_fake_dataset(tmp_path, class_names=["class_a"], images_per_class=5)
        manifest = build_manifest(class_root)
        split = split_manifest(manifest, split_cfg)

        train_rows = split[split["split"] == "train"]
        duplicate = train_rows.iloc[[0]]
        split_with_dupe = pd.concat([split, duplicate], ignore_index=True)

        processed_dir = tmp_path / "processed"
        materialize_split(split_with_dupe, processed_dir)

        linked_files = list((processed_dir / "train" / "class_a").iterdir())
        # Every row gets its own symlink — no collision even though two
        # rows point at the same source file.
        assert len(linked_files) == len(train_rows) + 1