#!/usr/bin/env bash
# Thin CLI entry point — the real logic lives in
# src/floraai_ai/data/prepare_dataset.py so it stays importable/testable.
# This script exists only for people who want a one-liner without opening
# a notebook or writing Python.
set -euo pipefail

cd "$(dirname "$0")/.."
python -m floraai_ai.data.prepare_dataset "$@"