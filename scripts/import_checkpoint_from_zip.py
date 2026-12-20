"""Safely import the exact M70 checkpoint from an existing recovery ZIP.

The source archive is never changed. The checkpoint is first streamed to a
temporary file, checksum-verified, then atomically moved into models/.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

EXPECTED_BYTES = 10_806_675
EXPECTED_SHA256 = "0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f"
CHECKPOINT_BASENAME = "REPLACEMENT-best.pt"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovery_zip", type=Path, help="Existing M70 recovery ZIP archive")
    parser.add_argument("--destination", type=Path, default=Path("models/REPLACEMENT-best.pt"))
    args = parser.parse_args()

    archive_path = args.recovery_zip.expanduser().resolve()
    destination = args.destination.expanduser().resolve()
    if not archive_path.is_file():
        print(f"FAIL: recovery archive not found: {archive_path}")
        return 2

    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        digest = hashlib.sha256(destination.read_bytes()).hexdigest()
        if destination.stat().st_size == EXPECTED_BYTES and digest == EXPECTED_SHA256:
            print(f"ALREADY VERIFIED: {destination}")
            return 0
        print(f"FAIL: refusing to overwrite existing non-matching file: {destination}")
        return 3

    temporary_path: Path | None = None
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            matches = [
                info for info in archive.infolist()
                if not info.is_dir() and PurePosixPath(info.filename).name == CHECKPOINT_BASENAME
            ]
            if len(matches) != 1:
                raise RuntimeError(
                    f"Expected exactly one {CHECKPOINT_BASENAME} member; found {len(matches)}."
                )
            member = matches[0]
            if member.file_size != EXPECTED_BYTES:
                raise RuntimeError(
                    f"Checkpoint member size mismatch: expected {EXPECTED_BYTES}; got {member.file_size}."
                )

            digest = hashlib.sha256()
            copied = 0
            fd, temp_name = tempfile.mkstemp(
                prefix=f".{CHECKPOINT_BASENAME}.", suffix=".tmp", dir=destination.parent
            )
            temporary_path = Path(temp_name)
            with os.fdopen(fd, "wb") as output, archive.open(member, "r") as source:
                while chunk := source.read(1024 * 1024):
                    copied += len(chunk)
                    digest.update(chunk)
                    output.write(chunk)
                output.flush()
                os.fsync(output.fileno())

            actual = digest.hexdigest()
            if copied != EXPECTED_BYTES or actual != EXPECTED_SHA256:
                raise RuntimeError(
                    "Checkpoint verification failed. "
                    f"Expected {EXPECTED_BYTES} bytes / {EXPECTED_SHA256}; "
                    f"got {copied} bytes / {actual}."
                )

            os.replace(temporary_path, destination)
            temporary_path = None
            print(f"Imported verified M70 checkpoint: {destination}")
            print(f"Bytes: {copied}")
            print(f"SHA-256: {actual}")
            print("Source recovery ZIP: unchanged")
            return 0
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        print(f"FAIL: {exc}")
        return 4
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
