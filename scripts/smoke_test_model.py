"""Verify and perform a minimal local smoke inference with the exact M70 model.

This uses a generated blank image in memory. It validates checkpoint loading,
class metadata, and the prediction call only; it is not an accuracy test.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from app import CLASS_NAMES, _load_ultralytics_model, verify_checkpoint_integrity


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", nargs="?", default="models/REPLACEMENT-best.pt")
    args = parser.parse_args()
    checkpoint = Path(args.checkpoint)

    size, digest = verify_checkpoint_integrity(checkpoint)
    print(f"Checkpoint integrity: PASS ({size:,} bytes; SHA-256 {digest})")

    model = _load_ultralytics_model(checkpoint)
    names = {int(key): str(value) for key, value in model.names.items()}
    if names != CLASS_NAMES:
        raise RuntimeError(f"Unexpected class names: {names}")
    print(f"Class contract: PASS ({names})")

    synthetic_bgr = np.zeros((640, 640, 3), dtype=np.uint8)
    results = model.predict(
        source=synthetic_bgr,
        conf=0.001,
        iou=0.70,
        max_det=300,
        device="cpu",
        verbose=False,
    )
    if not isinstance(results, (list, tuple)) or len(results) != 1:
        raise RuntimeError("M70 smoke inference returned an unexpected result structure.")

    boxes = getattr(results[0], "boxes", None)
    detection_count = 0 if boxes is None else len(boxes)
    print("M70 CPU smoke inference: PASS")
    print(f"Result structure: one result; detections on blank synthetic frame={detection_count}")
    print("Interpretation: runtime smoke test only; no accuracy or safety claim.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
