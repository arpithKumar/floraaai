"""Tests for evaluate.py's pure manifest-loading logic.

Deliberately does NOT test _run_predictions() or evaluate() end-to-end —
both require a real trained model and real images, which is what
scripts/evaluate.sh itself is for, not a fast unit test suite.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from floraai_ai.evaluation.evaluate import _load_test_manifest


class TestLoadTestManifest:
    def test_raises_when_manifest_missing(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            _load_test_manifest(tmp_path, "test")

    def test_raises_when_split_empty(self, tmp_path: Path) -> None:
        manifest = pd.DataFrame({"path": ["a.jpg"], "label": ["x"], "split": ["train"]})
        manifest.to_csv(tmp_path / "manifest.csv", index=False)
        with pytest.raises(ValueError, match="No rows found"):
            _load_test_manifest(tmp_path, "test")

    def test_filters_to_requested_split(self, tmp_path: Path) -> None:
        manifest = pd.DataFrame({
            "path": ["a.jpg", "b.jpg", "c.jpg"],
            "label": ["x", "y", "z"],
            "split": ["train", "test", "test"],
        })
        manifest.to_csv(tmp_path / "manifest.csv", index=False)
        result = _load_test_manifest(tmp_path, "test")
        assert len(result) == 2
        assert set(result["path"]) == {"b.jpg", "c.jpg"}