#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
uvicorn floraai_service.main:app --reload --host 0.0.0.0 --port 8000