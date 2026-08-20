"""Tests for train.py's pure validation logic.

Deliberately does NOT test the full train() orchestration end-to-end —
that would mean actually running Ultralytics training (downloading a
pretrained checkpoint, running real epochs), which is slow, network-
dependent, and not what a fast unit test suite is for. What's tested here
is the fail-fast validation logic — exactly the kind of thing that should
be caught before a training run even starts, not discovered ten minutes in.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from floraai_ai.training.train import _validate_device, _validate_processed_dir


class TestValidateProcessedDir:
    def test_raises_when_directory_missing(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError, match="does not exist"):
            _validate_processed_dir(tmp_path / "nonexistent")

    def test_raises_when_train_or_val_missing(self, tmp_path: Path) -> None:
        (tmp_path / "train").mkdir()
        with pytest.raises(FileNotFoundError, match="train/.*val/"):
            _validate_processed_dir(tmp_path)

    def test_passes_when_train_and_val_present(self, tmp_path: Path) -> None:
        (tmp_path / "train").mkdir()
        (tmp_path / "val").mkdir()
        _validate_processed_dir(tmp_path)  # should not raise


class TestValidateDevice:
    def test_passes_for_non_mps_devices(self) -> None:
        _validate_device("cpu")  # should not raise regardless of MPS availability

    def test_raises_when_mps_requested_but_unavailable(self) -> None:
        with patch("torch.backends.mps.is_available", return_value=False):
            with pytest.raises(RuntimeError, match="MPS is not available"):
                _validate_device("mps")

    def test_passes_when_mps_requested_and_available(self) -> None:
        with patch("torch.backends.mps.is_available", return_value=True):
            _validate_device("mps")  # should not raise