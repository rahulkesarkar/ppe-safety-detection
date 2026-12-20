"""Offline static validation for the local deployment source tree.

This script intentionally does not import Flask or Ultralytics. It checks Python
syntax, required routes, UI hooks, and deployment guardrails when dependencies
cannot be installed in the current environment.
"""
from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_FILES = [
    ROOT / "app" / "__init__.py",
    ROOT / "run.py",
    *sorted((ROOT / "scripts").glob("*.py")),
    ROOT / "tests" / "test_app.py",
]
REQUIRED_ROUTES = [
    '@app.get("/")',
    '@app.get("/api/v1/health")',
    '@app.post("/api/v1/predict")',
]
REQUIRED_UI_IDS = [
    'id="imageInput"',
    'id="analyzeButton"',
    'id="previewCanvas"',
    'id="detectionsBody"',
    'id="healthBadge"',
]


def check(condition: bool, label: str) -> bool:
    print(f"[{ 'PASS' if condition else 'FAIL' }] {label}")
    return condition


def main() -> int:
    passed = True
    for path in PYTHON_FILES:
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            passed &= check(True, f"Python syntax: {path.relative_to(ROOT)}")
        except (OSError, SyntaxError) as exc:
            passed &= check(False, f"Python syntax: {path.relative_to(ROOT)} ({exc})")

    app_source = (ROOT / "app" / "__init__.py").read_text(encoding="utf-8")
    for route in REQUIRED_ROUTES:
        passed &= check(route in app_source, f"Required route: {route}")

    ui_source = (ROOT / "app" / "templates" / "index.html").read_text(encoding="utf-8")
    for element_id in REQUIRED_UI_IDS:
        passed &= check(element_id in ui_source, f"UI element: {element_id}")

    css_source = (ROOT / "app" / "static" / "styles.css").read_text(encoding="utf-8")
    passed &= check("[hidden]{display:none!important}" in css_source, "Hidden UI elements are forcibly hidden")
    passed &= check(".preview-panel.has-preview .empty-state{display:none}" in css_source, "Preview empty state is hidden after image load")

    js_source = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
    passed &= check("Invalid image content. Nothing was analyzed." in js_source, "Corrupt image gets explicit browser error")
    passed &= check("Unsupported file type. Choose an actual JPG, JPEG, PNG, or WEBP image." in js_source, "Unsupported extension gets explicit browser error")
    passed &= check("message-error" in js_source and 'role", kind === "error" ? "alert"' in js_source, "Frontend errors use prominent alert semantics")
    passed &= check(".message-error" in css_source, "Frontend error message has high-contrast styling")

    js_path = ROOT / "app" / "static" / "app.js"
    try:
        result = subprocess.run(
            ["node", "--check", str(js_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        passed &= check(result.returncode == 0, "JavaScript syntax (node --check)")
        if result.returncode != 0:
            print(result.stderr.strip())
    except FileNotFoundError:
        print("[WARN] Node.js unavailable; JavaScript syntax check skipped.")

    passed &= check("EXPECTED_CHECKPOINT_SHA256" in app_source, "Strict checkpoint checksum gate present")
    passed &= check("Image.DecompressionBombWarning" in app_source, "Image decompression guard present")
    passed &= check('"inference_failed"' in app_source, "Controlled inference error response present")
    passed &= check("no-store" in app_source, "No-store response header present")
    passed &= check("threaded=True" in (ROOT / "run.py").read_text(encoding="utf-8"), "Local threaded server entry point present")

    print("\nSOURCE VALIDATION:", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
