"""Local Flask application for the frozen PPE-T4 M70 detector.

The server is intentionally local-first. Uploaded images are decoded in memory,
never written to disk by this application, and are passed to a checksum-verified
M70 checkpoint. The model class contract is validated before predictions are served.
"""

from __future__ import annotations

import hashlib
import io
import math
import os
import threading
import time
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
from flask import Flask, jsonify, render_template, request
from PIL import Image, ImageOps, UnidentifiedImageError

EXPECTED_CHECKPOINT_BYTES = 10_806_675
EXPECTED_CHECKPOINT_SHA256 = "0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f"

CLASS_NAMES = {
    0: "helmet",
    1: "vest",
    2: "no_helmet",
    3: "no_vest",
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


@dataclass(frozen=True)
class Settings:
    checkpoint_path: Path
    max_upload_bytes: int = 10 * 1024 * 1024
    max_image_pixels: int = 40_000_000
    confidence: float = 0.25
    iou: float = 0.70
    max_detections: int = 300
    device: str = "cpu"


def _as_numpy(value: Any) -> np.ndarray:
    """Convert torch tensors or array-like values into NumPy arrays."""
    if hasattr(value, "detach"):
        value = value.detach()
    if hasattr(value, "cpu"):
        value = value.cpu()
    if hasattr(value, "numpy"):
        value = value.numpy()
    return np.asarray(value)


def _normalize_names(names: Any) -> dict[int, str]:
    if isinstance(names, dict):
        return {int(key): str(value) for key, value in names.items()}
    if isinstance(names, (list, tuple)):
        return {index: str(value) for index, value in enumerate(names)}
    raise RuntimeError("Checkpoint does not expose a supported class-name mapping.")


def _validate_model_contract(model: Any) -> None:
    observed = _normalize_names(getattr(model, "names", None))
    if observed != CLASS_NAMES:
        raise RuntimeError(
            "Checkpoint class contract mismatch. "
            f"Expected {CLASS_NAMES}; observed {observed}. Refusing to serve predictions."
        )


def verify_checkpoint_integrity(checkpoint_path: Path) -> tuple[int, str]:
    """Require the exact preserved M70 file before loading it."""
    if not checkpoint_path.is_file():
        raise FileNotFoundError(
            f"M70 checkpoint not found: {checkpoint_path}. "
            "Place the verified REPLACEMENT-best.pt file at this path."
        )

    digest = hashlib.sha256()
    size = 0
    with checkpoint_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)

    actual = digest.hexdigest()
    if size != EXPECTED_CHECKPOINT_BYTES or actual != EXPECTED_CHECKPOINT_SHA256:
        raise RuntimeError(
            "M70 checkpoint integrity mismatch. Refusing to load a different or modified file. "
            f"Expected {EXPECTED_CHECKPOINT_BYTES} bytes / {EXPECTED_CHECKPOINT_SHA256}; "
            f"observed {size} bytes / {actual}."
        )
    return size, actual


def _load_ultralytics_model(checkpoint_path: Path) -> Any:
    verify_checkpoint_integrity(checkpoint_path)
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError(
            "Ultralytics is not installed. Install the pinned deployment requirements."
        ) from exc

    model = YOLO(str(checkpoint_path))
    _validate_model_contract(model)
    return model


def _extract_detections(result: Any, image_width: int, image_height: int) -> list[dict[str, Any]]:
    boxes = getattr(result, "boxes", None)
    if boxes is None or len(boxes) == 0:
        return []

    xyxy = _as_numpy(boxes.xyxy).reshape(-1, 4)
    confidences = _as_numpy(boxes.conf).reshape(-1)
    class_ids = _as_numpy(boxes.cls).reshape(-1)

    if not (len(xyxy) == len(confidences) == len(class_ids)):
        raise RuntimeError("Model returned inconsistent detection array lengths.")

    detections: list[dict[str, Any]] = []
    for coordinates, confidence, class_id in zip(xyxy, confidences, class_ids):
        class_id_value = float(class_id)
        if not math.isfinite(class_id_value) or not class_id_value.is_integer():
            raise RuntimeError("Model returned an invalid class ID.")
        class_id_int = int(class_id_value)
        if class_id_int not in CLASS_NAMES:
            raise RuntimeError(f"Model returned unexpected class ID {class_id_int}.")

        confidence_value = float(confidence)
        if not math.isfinite(confidence_value) or not 0.0 <= confidence_value <= 1.0:
            raise RuntimeError("Model returned an invalid confidence value.")

        values = [float(item) for item in coordinates]
        if not all(math.isfinite(item) for item in values):
            raise RuntimeError("Model returned non-finite bounding-box coordinates.")
        x1, y1, x2, y2 = values

        # Clip only the serialized prediction to the source image canvas. This
        # never writes to source labels or changes the frozen checkpoint.
        x1 = min(max(x1, 0.0), float(image_width))
        x2 = min(max(x2, 0.0), float(image_width))
        y1 = min(max(y1, 0.0), float(image_height))
        y2 = min(max(y2, 0.0), float(image_height))
        if x2 <= x1 or y2 <= y1:
            continue

        detections.append(
            {
                "class_id": class_id_int,
                "class_name": CLASS_NAMES[class_id_int],
                "confidence": round(confidence_value, 6),
                "bbox_xyxy": [round(x1, 2), round(y1, 2), round(x2, 2), round(y2, 2)],
                "bbox_normalized_xyxy": [
                    round(x1 / image_width, 6),
                    round(y1 / image_height, 6),
                    round(x2 / image_width, 6),
                    round(y2 / image_height, 6),
                ],
            }
        )
    return detections


def create_app(
    settings: Settings | None = None,
    model: Any | None = None,
    model_loader: Callable[[Path], Any] = _load_ultralytics_model,
) -> Flask:
    """Application factory. Tests inject a deterministic mock model."""
    app = Flask(__name__)
    configured = settings or Settings(
        checkpoint_path=Path(
            os.environ.get(
                "PPE_M70_CHECKPOINT",
                Path(__file__).resolve().parents[1] / "models" / "REPLACEMENT-best.pt",
            )
        ),
        max_upload_bytes=int(os.environ.get("PPE_MAX_UPLOAD_BYTES", 10 * 1024 * 1024)),
        max_image_pixels=int(os.environ.get("PPE_MAX_IMAGE_PIXELS", 40_000_000)),
        confidence=float(os.environ.get("PPE_CONFIDENCE", "0.25")),
        iou=float(os.environ.get("PPE_IOU", "0.70")),
        max_detections=int(os.environ.get("PPE_MAX_DETECTIONS", "300")),
        device=os.environ.get("PPE_DEVICE", "cpu"),
    )

    if configured.max_upload_bytes <= 0:
        raise ValueError("max_upload_bytes must be positive.")
    if configured.max_image_pixels <= 0:
        raise ValueError("max_image_pixels must be positive.")
    if not 0.0 <= configured.confidence <= 1.0:
        raise ValueError("confidence must be between 0 and 1.")
    if not 0.0 < configured.iou <= 1.0:
        raise ValueError("iou must be greater than 0 and at most 1.")
    if configured.max_detections <= 0:
        raise ValueError("max_detections must be positive.")
    if not configured.device:
        raise ValueError("device must be a non-empty Ultralytics device selector.")

    # Allow multipart boundaries and form headers in addition to the file limit.
    app.config["MAX_CONTENT_LENGTH"] = configured.max_upload_bytes + 64 * 1024
    app.config["PPE_SETTINGS"] = configured
    model_state: dict[str, Any] = {"model": model, "error": None}
    model_lock = threading.Lock()
    inference_lock = threading.Lock()

    if model is not None:
        _validate_model_contract(model)

    def get_model() -> Any:
        if model_state["model"] is not None:
            return model_state["model"]
        with model_lock:
            if model_state["model"] is None:
                try:
                    loaded = model_loader(configured.checkpoint_path)
                    _validate_model_contract(loaded)
                    model_state["model"] = loaded
                    model_state["error"] = None
                except Exception as exc:
                    # Keep details in process memory for diagnostics, not in API responses.
                    model_state["error"] = type(exc).__name__
                    raise
        return model_state["model"]

    app.extensions["ppe_get_model"] = get_model
    app.extensions["ppe_model_state"] = model_state

    @app.after_request
    def add_security_and_privacy_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' blob: data:; "
            "style-src 'self'; script-src 'self'; base-uri 'self'; frame-ancestors 'none'"
        )
        return response

    @app.get("/")
    def index():
        return render_template("index.html", class_names=list(CLASS_NAMES.values()))

    @app.get("/api/v1/health")
    def health():
        checkpoint_exists = configured.checkpoint_path.is_file()
        model_loaded = model_state["model"] is not None
        return jsonify(
            {
                "service": "ppe-t4-m70-local-inference",
                "status": "ready" if model_loaded else "not_loaded",
                "model_loaded": model_loaded,
                "checkpoint_present": checkpoint_exists,
                "checkpoint_name": configured.checkpoint_path.name,
                "model_load_error": model_state["error"],
                "device": configured.device,
                "classes": CLASS_NAMES,
                "note": "Readiness does not imply field validation or safety certification.",
            }
        ), 200

    @app.post("/api/v1/predict")
    def predict():
        uploaded = request.files.get("image")
        if uploaded is None:
            return jsonify({"error": "missing_image", "message": "Upload a file using form field 'image'."}), 400
        if not uploaded.filename:
            return jsonify({"error": "empty_filename", "message": "Choose an image file."}), 400

        suffix = Path(uploaded.filename).suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            return jsonify({"error": "unsupported_file_type", "message": "Use JPG, JPEG, PNG, or WEBP."}), 415

        raw = uploaded.read(configured.max_upload_bytes + 1)
        if not raw:
            return jsonify({"error": "empty_file", "message": "The uploaded file is empty."}), 400
        if len(raw) > configured.max_upload_bytes:
            return jsonify({"error": "file_too_large", "message": "The uploaded image exceeds the configured size limit."}), 413

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(raw)) as opened:
                    source_format = opened.format
                    if source_format not in ALLOWED_IMAGE_FORMATS:
                        return jsonify({"error": "invalid_image_format", "message": "Image content must be JPG, PNG, or WEBP."}), 415
                    if opened.width * opened.height > configured.max_image_pixels:
                        return jsonify({"error": "image_dimensions_too_large", "message": "The image dimensions exceed the configured pixel limit."}), 413

                    oriented = ImageOps.exif_transpose(opened)
                    try:
                        oriented.load()
                        rgb_image = oriented.convert("RGB")
                        try:
                            image_width, image_height = rgb_image.size
                            if image_width < 1 or image_height < 1:
                                raise ValueError("Image dimensions are invalid.")
                            # Ultralytics accepts NumPy HWC images in BGR channel order.
                            image_array = np.asarray(rgb_image)[:, :, ::-1].copy()
                        finally:
                            rgb_image.close()
                    finally:
                        if oriented is not opened:
                            oriented.close()
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
            return jsonify({"error": "invalid_image", "message": "The uploaded file is not a safe, readable image."}), 400

        try:
            confidence = float(request.args.get("confidence", configured.confidence))
        except (TypeError, ValueError):
            return jsonify({"error": "invalid_confidence", "message": "Confidence must be a number between 0 and 1."}), 400
        if not math.isfinite(confidence) or not 0.0 <= confidence <= 1.0:
            return jsonify({"error": "invalid_confidence", "message": "Confidence must be between 0 and 1."}), 400

        started = time.perf_counter()
        try:
            detector = get_model()
            with inference_lock:
                results = detector.predict(
                    source=image_array,
                    conf=confidence,
                    iou=configured.iou,
                    max_det=configured.max_detections,
                    device=configured.device,
                    verbose=False,
                )
            if not isinstance(results, (list, tuple)) or len(results) != 1:
                raise RuntimeError("Model returned an unexpected number of result objects.")
            detections = _extract_detections(results[0], image_width, image_height)
        except Exception:
            app.logger.exception("PPE prediction failed")
            return jsonify(
                {
                    "error": "inference_failed",
                    "message": "The model could not process this image. Check the local server log for details.",
                }
            ), 503

        elapsed_ms = (time.perf_counter() - started) * 1000.0
        counts = {name: 0 for name in CLASS_NAMES.values()}
        for detection in detections:
            counts[detection["class_name"]] += 1

        return jsonify(
            {
                "model": "M70 YOLO11n",
                "image": {"width": image_width, "height": image_height},
                "inference": {
                    "device": configured.device,
                    "confidence_filter": confidence,
                    "iou_filter": configured.iou,
                    "latency_ms": round(elapsed_ms, 2),
                    "threshold_note": "Confidence is an adjustable display filter, not a calibrated safety decision threshold.",
                },
                "detection_count": len(detections),
                "class_counts": counts,
                "detections": detections,
                "disclaimer": "Prototype assistance only. Do not use as the sole basis for safety or employment decisions.",
            }
        ), 200

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"error": "file_too_large", "message": "The request exceeds the configured upload limit."}), 413

    @app.errorhandler(500)
    def internal_error(_error):
        app.logger.exception("Unhandled application error")
        return jsonify({"error": "internal_server_error", "message": "The server encountered an unexpected error."}), 500

    return app
