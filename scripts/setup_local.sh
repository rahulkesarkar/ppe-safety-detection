#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install uv first, then rerun this script." >&2
  exit 2
fi

uv venv --python 3.13 .venv
# Install PyTorch/torchvision wheels for the current OS. CPU inference is used
# by default; on Apple Silicon, PyTorch may use CPU or MPS if configured later.
uv pip install --python .venv/bin/python torch torchvision
uv pip install --python .venv/bin/python -r requirements.txt

.venv/bin/python -m compileall -q app run.py scripts tests
.venv/bin/python -m pytest -q
.venv/bin/python - <<'PY'
import flask, numpy, PIL, torch, ultralytics
print("Flask:", flask.__version__ if hasattr(flask, "__version__") else "installed")
print("NumPy:", numpy.__version__)
print("Pillow:", PIL.__version__)
print("PyTorch:", torch.__version__)
print("Ultralytics:", ultralytics.__version__)
PY

if [[ -f "models/REPLACEMENT-best.pt" ]]; then
  .venv/bin/python scripts/verify_checkpoint.py models/REPLACEMENT-best.pt
else
  echo "M70 checkpoint is missing. Setup is installed, but inference is not ready."
  echo "Place the already-verified REPLACEMENT-best.pt in models/ and rerun verification."
fi

echo "Environment setup and mock-based service tests complete."
echo "Start the local app with: .venv/bin/python run.py"
