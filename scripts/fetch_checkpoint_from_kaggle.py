#!/usr/bin/env python3
"""Fetch only the frozen M70 checkpoint from its pinned Kaggle dataset version.

The Kaggle CLI credentials must already be configured on this computer. The
script never downloads the full dataset and never accepts a different model.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DATASET = "rahulkesarkar/ppe-safety-baseline-checkpoint-v1/15"
REMOTE_FILE = "REPLACEMENT-best.pt"
EXPECTED_BYTES = 10_806_675
EXPECTED_SHA256 = "0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f"


def digest_file(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return size, digest.hexdigest()


def verify_and_install(
    source: Path,
    destination: Path,
    *,
    expected_bytes: int = EXPECTED_BYTES,
    expected_sha256: str = EXPECTED_SHA256,
) -> str:
    """Verify source bytes, then atomically install without overwriting mismatch."""
    source = source.expanduser().resolve()
    destination = destination.expanduser().resolve()

    if destination.exists():
        existing_size, existing_hash = digest_file(destination)
        if existing_size == expected_bytes and existing_hash == expected_sha256:
            return "already_verified"
        raise RuntimeError(
            f"Refusing to overwrite an existing non-matching file: {destination}"
        )

    if not source.is_file():
        raise FileNotFoundError(f"Checkpoint source file not found: {source}")

    source_size, source_hash = digest_file(source)
    if source_size != expected_bytes or source_hash != expected_sha256:
        raise RuntimeError(
            "Downloaded checkpoint failed the M70 integrity gate. "
            f"Expected {expected_bytes} bytes / {expected_sha256}; "
            f"observed {source_size} bytes / {source_hash}."
        )

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
        )
        temporary = Path(temp_name)
        with os.fdopen(fd, "wb") as output, source.open("rb") as input_file:
            shutil.copyfileobj(input_file, output, length=1024 * 1024)
            output.flush()
            os.fsync(output.fileno())

        copied_size, copied_hash = digest_file(temporary)
        if copied_size != expected_bytes or copied_hash != expected_sha256:
            raise RuntimeError("Checkpoint changed during installation; refusing to install.")
        os.replace(temporary, destination)
        temporary = None
        return "installed"
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def fetch_from_kaggle(destination: Path) -> str:
    kaggle = shutil.which("kaggle")
    if not kaggle:
        raise RuntimeError(
            "Kaggle CLI was not found. Install it with `uv tool install kaggle`, "
            "then configure your Kaggle account credentials and rerun the launcher."
        )

    destination = destination.expanduser().resolve()
    if destination.exists():
        status = verify_and_install(destination, destination)
        return status

    with tempfile.TemporaryDirectory(prefix="ppe-m70-kaggle-") as temp_dir:
        temp_path = Path(temp_dir)
        command = [
            kaggle,
            "datasets",
            "download",
            DATASET,
            "--file",
            REMOTE_FILE,
            "--path",
            str(temp_path),
            "--unzip",
            "--quiet",
        ]
        print("Downloading only the pinned M70 checkpoint from Kaggle dataset version 15...")
        try:
            completed = subprocess.run(
                command,
                check=False,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        except OSError as exc:
            raise RuntimeError(f"Could not execute Kaggle CLI: {exc}") from exc

        if completed.returncode != 0:
            output = (completed.stdout or "").strip()
            if len(output) > 3000:
                output = output[-3000:]
            raise RuntimeError(
                "Kaggle download failed. Check Kaggle CLI authentication and access "
                "to the pinned dataset version. CLI output:\n" + (output or "(no output)")
            )

        candidates = [
            item for item in temp_path.rglob(REMOTE_FILE)
            if item.is_file()
        ]
        if len(candidates) != 1:
            raise RuntimeError(
                f"Expected exactly one extracted {REMOTE_FILE}; found {len(candidates)}."
            )
        return verify_and_install(candidates[0], destination)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--destination",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "models" / REMOTE_FILE,
    )
    args = parser.parse_args()

    try:
        status = fetch_from_kaggle(args.destination)
    except (OSError, RuntimeError) as exc:
        print(f"CHECKPOINT FETCH FAILED: {exc}", file=sys.stderr)
        return 1

    size, digest = digest_file(args.destination)
    print(f"M70 checkpoint: {status.upper()}")
    print(f"Path: {args.destination.expanduser().resolve()}")
    print(f"Bytes: {size:,}")
    print(f"SHA-256: {digest}")
    print("Pinned Kaggle source:", DATASET)
    print("Full training dataset downloaded: NO")
    print("Checkpoint modified: NO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
