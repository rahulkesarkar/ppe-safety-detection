from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from scripts.fetch_checkpoint_from_kaggle import verify_and_install


def _expected(data: bytes) -> tuple[int, str]:
    return len(data), hashlib.sha256(data).hexdigest()


def test_verified_checkpoint_is_installed_atomically(tmp_path: Path) -> None:
    payload = b"known-good-checkpoint-payload"
    source = tmp_path / "download" / "REPLACEMENT-best.pt"
    destination = tmp_path / "models" / "REPLACEMENT-best.pt"
    source.parent.mkdir()
    source.write_bytes(payload)
    size, digest = _expected(payload)

    result = verify_and_install(
        source, destination, expected_bytes=size, expected_sha256=digest
    )

    assert result == "installed"
    assert destination.read_bytes() == payload
    assert not list(destination.parent.glob("*.tmp"))


def test_wrong_checkpoint_is_rejected_without_creating_destination(tmp_path: Path) -> None:
    source = tmp_path / "wrong.pt"
    destination = tmp_path / "models" / "REPLACEMENT-best.pt"
    source.write_bytes(b"not-m70")

    with pytest.raises(RuntimeError, match="failed the M70 integrity gate"):
        verify_and_install(
            source,
            destination,
            expected_bytes=10,
            expected_sha256="0" * 64,
        )

    assert not destination.exists()


def test_existing_valid_checkpoint_is_not_rewritten(tmp_path: Path) -> None:
    payload = b"known-good-checkpoint-payload"
    path = tmp_path / "models" / "REPLACEMENT-best.pt"
    path.parent.mkdir()
    path.write_bytes(payload)
    size, digest = _expected(payload)
    before = path.stat().st_mtime_ns

    result = verify_and_install(
        path, path, expected_bytes=size, expected_sha256=digest
    )

    assert result == "already_verified"
    assert path.stat().st_mtime_ns == before


def test_existing_non_matching_file_is_never_overwritten(tmp_path: Path) -> None:
    source = tmp_path / "good.pt"
    destination = tmp_path / "models" / "REPLACEMENT-best.pt"
    source.write_bytes(b"good")
    destination.parent.mkdir()
    destination.write_bytes(b"keep-existing")
    original = destination.read_bytes()
    size, digest = _expected(b"good")

    with pytest.raises(RuntimeError, match="Refusing to overwrite"):
        verify_and_install(
            source, destination, expected_bytes=size, expected_sha256=digest
        )

    assert destination.read_bytes() == original
