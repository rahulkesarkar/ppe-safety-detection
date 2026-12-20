"""Verify the supplied M70 checkpoint against the preserved digest."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

EXPECTED_BYTES = 10_806_675
EXPECTED_SHA256 = "0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint", nargs="?", default="models/REPLACEMENT-best.pt")
    args = parser.parse_args()
    path = Path(args.checkpoint)
    if not path.is_file():
        print(f"FAIL: checkpoint not found: {path}")
        return 2
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    actual = digest.hexdigest()
    print(f"Path: {path}")
    print(f"Bytes: {size}")
    print(f"SHA-256: {actual}")
    passed = size == EXPECTED_BYTES and actual == EXPECTED_SHA256
    print("M70 checkpoint integrity:", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
