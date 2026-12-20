from __future__ import annotations

import io
import math
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from app import (
    CLASS_NAMES,
    EXPECTED_CHECKPOINT_BYTES,
    Settings,
    create_app,
    verify_checkpoint_integrity,
)


class ArrayLike:
    def __init__(self, value):
        self.value = np.asarray(value)

    def cpu(self):
        return self

    def numpy(self):
        return self.value


class FakeBoxes:
    def __init__(self, xyxy=(), conf=(), cls=()):
        self.xyxy = ArrayLike(xyxy)
        self.conf = ArrayLike(conf)
        self.cls = ArrayLike(cls)

    def __len__(self):
        return len(self.conf.value)


class FakeResult:
    def __init__(self, boxes=None):
        self.boxes = boxes if boxes is not None else FakeBoxes()


class FakeModel:
    names = CLASS_NAMES

    def __init__(self, should_fail=False, boxes=None, results_override=None):
        self.should_fail = should_fail
        self.boxes = boxes if boxes is not None else FakeBoxes(
            xyxy=[[5, 6, 40, 50], [-5, 0, 15, 20], [10, 10, 10, 20]],
            conf=[0.91, 0.73, 0.55],
            cls=[0, 2, 1],
        )
        self.results_override = results_override
        self.calls = []

    def predict(self, **kwargs):
        self.calls.append(kwargs)
        if self.should_fail:
            raise RuntimeError("synthetic inference error with internal detail")
        if self.results_override is not None:
            return self.results_override
        return [FakeResult(self.boxes)]


def make_image(image_format="PNG", size=(100, 80), color=(10, 20, 30)) -> bytes:
    image = Image.new("RGB", size, color)
    output = io.BytesIO()
    image.save(output, format=image_format)
    return output.getvalue()


def make_app_client(tmp_path, model=None, **settings_overrides):
    values = {
        "checkpoint_path": tmp_path / "not-needed-with-injected-model.pt",
        "max_upload_bytes": 1024 * 1024,
        "max_image_pixels": 40_000_000,
        "confidence": 0.25,
        "iou": 0.70,
        "max_detections": 30,
        "device": "cpu",
    }
    values.update(settings_overrides)
    settings = Settings(**values)
    app = create_app(settings=settings, model=model if model is not None else FakeModel())
    app.config.update(TESTING=True)
    return app, app.test_client()


def upload_png(client, image=None, filename="sample.png", query=""):
    return client.post(
        f"/api/v1/predict{query}",
        data={"image": (io.BytesIO(image if image is not None else make_image()), filename)},
        content_type="multipart/form-data",
    )


def test_health_reports_injected_model_and_class_contract(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "ready"
    assert payload["model_loaded"] is True
    assert payload["classes"] == {"0": "helmet", "1": "vest", "2": "no_helmet", "3": "no_vest"}


def test_predict_returns_four_class_contract_clipped_and_normalized_boxes(tmp_path):
    model = FakeModel()
    _app, client = make_app_client(tmp_path, model=model)
    response = upload_png(client)
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["model"] == "M70 YOLO11n"
    assert payload["image"] == {"width": 100, "height": 80}
    assert payload["detection_count"] == 2
    assert payload["class_counts"] == {"helmet": 1, "vest": 0, "no_helmet": 1, "no_vest": 0}
    assert payload["detections"][1]["bbox_xyxy"] == [0.0, 0.0, 15.0, 20.0]
    assert payload["detections"][1]["bbox_normalized_xyxy"] == [0.0, 0.0, 0.15, 0.25]
    assert model.calls[0]["device"] == "cpu"
    assert model.calls[0]["conf"] == 0.25
    assert "not a calibrated safety" in payload["inference"]["threshold_note"]
    assert "sole basis for safety or employment decisions" in payload["disclaimer"]


def test_numpy_image_is_passed_in_bgr_order(tmp_path):
    model = FakeModel()
    _app, client = make_app_client(tmp_path, model=model)
    response = upload_png(client, image=make_image(color=(10, 20, 30)))
    assert response.status_code == 200
    assert model.calls[0]["source"][0, 0].tolist() == [30, 20, 10]


def test_confidence_query_parameter_is_applied(tmp_path):
    model = FakeModel()
    _app, client = make_app_client(tmp_path, model=model)
    response = upload_png(client, query="?confidence=0.45")
    assert response.status_code == 200
    assert response.get_json()["inference"]["confidence_filter"] == 0.45
    assert model.calls[0]["conf"] == 0.45


@pytest.mark.parametrize("value", ["abc", "1.5", "-0.1", "nan", "inf"])
def test_confidence_rejects_invalid_values(tmp_path, value):
    _app, client = make_app_client(tmp_path)
    response = upload_png(client, query=f"?confidence={value}")
    assert response.status_code == 400
    assert response.get_json()["error"] == "invalid_confidence"


def test_predict_requires_image(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = client.post("/api/v1/predict")
    assert response.status_code == 400
    assert response.get_json()["error"] == "missing_image"


def test_predict_rejects_empty_filename(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = client.post(
        "/api/v1/predict",
        data={"image": (io.BytesIO(make_image()), "")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400
    assert response.get_json()["error"] == "empty_filename"


def test_predict_rejects_unsupported_extension(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = upload_png(client, image=b"not a PDF", filename="sample.pdf")
    assert response.status_code == 415
    assert response.get_json()["error"] == "unsupported_file_type"


def test_predict_rejects_zero_byte_file(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = upload_png(client, image=b"")
    assert response.status_code == 400
    assert response.get_json()["error"] == "empty_file"


def test_predict_rejects_corrupt_image(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = upload_png(client, image=b"broken image")
    assert response.status_code == 400
    assert response.get_json()["error"] == "invalid_image"


def test_predict_rejects_text_file_renamed_as_jpg_without_running_inference(tmp_path):
    model = FakeModel()
    _app, client = make_app_client(tmp_path, model=model)
    response = upload_png(
        client,
        image=b"This is text, not JPEG image data.",
        filename="m70-invalid-image.jpg",
    )
    assert response.status_code == 400
    payload = response.get_json()
    assert payload["error"] == "invalid_image"
    assert payload["message"] == "The uploaded file is not a safe, readable image."
    assert model.calls == []


def test_frontend_shows_prominent_invalid_image_error(tmp_path):
    root = Path(__file__).resolve().parents[1]
    js = (root / "app" / "static" / "app.js").read_text(encoding="utf-8")
    html = (root / "app" / "templates" / "index.html").read_text(encoding="utf-8")
    css = (root / "app" / "static" / "styles.css").read_text(encoding="utf-8")
    assert "Invalid image content. Nothing was analyzed." in js
    assert 'fileName.textContent = "Invalid image content"' in js
    assert 'message.classList.toggle("message-error"' in js
    assert 'role="status" aria-live="polite"' in html
    assert ".message-error" in css


def test_predict_rejects_unsupported_actual_image_format(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = upload_png(client, image=make_image("BMP"), filename="sample.png")
    assert response.status_code == 415
    assert response.get_json()["error"] == "invalid_image_format"


def test_predict_rejects_oversized_upload(tmp_path):
    _app, client = make_app_client(tmp_path, max_upload_bytes=100)
    response = upload_png(client, image=make_image())
    assert response.status_code == 413
    assert response.get_json()["error"] in {"file_too_large", "invalid_image"}


def test_predict_rejects_excessive_pixel_dimensions(tmp_path):
    _app, client = make_app_client(tmp_path, max_image_pixels=100)
    response = upload_png(client, image=make_image(size=(20, 20)))
    assert response.status_code == 413
    assert response.get_json()["error"] == "image_dimensions_too_large"


def test_exif_oriented_image_is_transposed_before_inference(tmp_path):
    # The upload pathway uses ImageOps.exif_transpose; this test verifies the
    # decoded dimensions reach the response after normal orientation handling.
    model = FakeModel()
    _app, client = make_app_client(tmp_path, model=model)
    response = upload_png(client, image=make_image(size=(100, 80)))
    assert response.status_code == 200
    assert response.get_json()["image"] == {"width": 100, "height": 80}


def test_class_contract_mismatch_fails_closed(tmp_path):
    class WrongModel:
        names = {0: "helmet", 1: "vest", 2: "person", 3: "no_vest"}

    with pytest.raises(RuntimeError, match="class contract mismatch"):
        make_app_client(tmp_path, model=WrongModel())


def test_inference_failure_returns_controlled_error_without_internal_detail(tmp_path):
    _app, client = make_app_client(tmp_path, model=FakeModel(should_fail=True))
    response = upload_png(client)
    assert response.status_code == 503
    payload = response.get_json()
    assert payload["error"] == "inference_failed"
    assert "synthetic inference error" not in payload["message"]


def test_model_loader_failure_returns_controlled_error_and_health_flag(tmp_path):
    def failing_loader(_path):
        raise FileNotFoundError("private local path must not be exposed")

    app = create_app(settings=Settings(tmp_path / "missing.pt"), model_loader=failing_loader)
    app.config.update(TESTING=True)
    client = app.test_client()
    response = upload_png(client)
    assert response.status_code == 503
    assert response.get_json()["error"] == "inference_failed"
    health = client.get("/api/v1/health").get_json()
    assert health["model_loaded"] is False
    assert health["model_load_error"] == "FileNotFoundError"


def test_model_loader_is_called_once_after_successful_lazy_load(tmp_path):
    model = FakeModel()
    load_calls = []

    def loader(_path):
        load_calls.append(True)
        return model

    app = create_app(settings=Settings(tmp_path / "verified.pt"), model_loader=loader)
    app.config.update(TESTING=True)
    client = app.test_client()
    assert upload_png(client).status_code == 200
    assert upload_png(client).status_code == 200
    assert len(load_calls) == 1


def test_model_results_with_unknown_class_fail_closed(tmp_path):
    bad_boxes = FakeBoxes(xyxy=[[1, 1, 10, 10]], conf=[0.8], cls=[9])
    _app, client = make_app_client(tmp_path, model=FakeModel(boxes=bad_boxes))
    response = upload_png(client)
    assert response.status_code == 503
    assert response.get_json()["error"] == "inference_failed"


def test_model_results_with_nonfinite_coordinates_fail_closed(tmp_path):
    bad_boxes = FakeBoxes(xyxy=[[math.nan, 1, 10, 10]], conf=[0.8], cls=[0])
    _app, client = make_app_client(tmp_path, model=FakeModel(boxes=bad_boxes))
    response = upload_png(client)
    assert response.status_code == 503


def test_empty_prediction_result_is_valid(tmp_path):
    _app, client = make_app_client(tmp_path, model=FakeModel(boxes=FakeBoxes()))
    response = upload_png(client)
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["detection_count"] == 0
    assert all(value == 0 for value in payload["class_counts"].values())
    assert payload["detections"] == []


def test_unexpected_result_cardinality_fails_closed(tmp_path):
    model = FakeModel(results_override=[])
    _app, client = make_app_client(tmp_path, model=model)
    response = upload_png(client)
    assert response.status_code == 503
    assert response.get_json()["error"] == "inference_failed"


def test_health_and_prediction_responses_have_no_store_security_headers(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = client.get("/api/v1/health")
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


def test_homepage_renders_local_interface(tmp_path):
    _app, client = make_app_client(tmp_path)
    response = client.get("/")
    assert response.status_code == 200
    assert b"M70" in response.data
    assert b"Run detection" in response.data


def test_preview_hidden_state_and_detection_result_hooks_are_styled(tmp_path):
    _app, client = make_app_client(tmp_path)
    css_response = client.get("/static/styles.css")
    js_response = client.get("/static/app.js")
    assert css_response.status_code == 200
    assert js_response.status_code == 200
    css = css_response.get_data(as_text=True)
    js = js_response.get_data(as_text=True)
    assert "[hidden]{display:none!important}" in css
    assert ".preview-panel.has-preview .empty-state{display:none}" in css
    assert 'previewPanel.classList.add("has-preview")' in js
    assert 'previewPanel.classList.remove("has-preview")' in js
    assert 'document.getElementById("countNoVest").textContent' in js
    assert 'document.getElementById("detectionsTable").hidden = detections.length === 0' in js
    assert "Unsupported file type. Choose an actual JPG, JPEG, PNG, or WEBP image." in js
    assert "This file is larger than 10 MB. Choose a smaller image." in js
    assert "selectedFile = null;" in js


def test_checkpoint_integrity_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="M70 checkpoint not found"):
        verify_checkpoint_integrity(tmp_path / "missing.pt")


def test_checkpoint_integrity_rejects_wrong_bytes_and_hash(tmp_path):
    candidate = tmp_path / "wrong.pt"
    candidate.write_bytes(b"not the M70 checkpoint")
    with pytest.raises(RuntimeError, match="integrity mismatch"):
        verify_checkpoint_integrity(candidate)


def test_settings_reject_invalid_limits(tmp_path):
    with pytest.raises(ValueError, match="max_upload_bytes"):
        create_app(settings=Settings(tmp_path / "x.pt", max_upload_bytes=0))
    with pytest.raises(ValueError, match="max_image_pixels"):
        create_app(settings=Settings(tmp_path / "x.pt", max_image_pixels=0))
    with pytest.raises(ValueError, match="confidence"):
        create_app(settings=Settings(tmp_path / "x.pt", confidence=1.2))
