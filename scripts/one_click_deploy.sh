#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v kaggle >/dev/null 2>&1; then
  echo "Kaggle CLI is required to fetch the pinned M70 checkpoint." >&2
  echo "Install once with: uv tool install kaggle" >&2
  echo "Then configure Kaggle CLI credentials for your account." >&2
  exit 2
fi

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required for the zero-cost local Python environment." >&2
  echo "Install uv, then rerun this launcher." >&2
  exit 2
fi

python3 scripts/fetch_checkpoint_from_kaggle.py
./scripts/setup_local.sh
.venv/bin/python scripts/verify_checkpoint.py models/REPLACEMENT-best.pt
.venv/bin/python scripts/smoke_test_model.py models/REPLACEMENT-best.pt

echo
echo "M70 checkpoint loading and CPU smoke inference passed."
echo "Starting the local Flask app at http://127.0.0.1:5000"
echo "Keep this terminal open. Press Ctrl+C to stop the server."
exec .venv/bin/python run.py
