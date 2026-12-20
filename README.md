# PPE Safety Detection — M70 Local Inference Prototype

**Portfolio project title:** Fine-Tuned Real-Time PPE Detection and Safety Compliance Monitoring with CUDA-Accelerated Training, TensorRT Optimization, and End-to-End MLOps Deployment.

> **Implementation status:** This repository currently publishes the local Flask inference application and its supporting scripts. The tested demonstration is CPU-first and locally hosted. CUDA-accelerated training, TensorRT optimization, a live/streaming camera pipeline, and production MLOps deployment are not implemented or verified in this application release. The portfolio title is retained as the requested project title, not as a claim that every named capability has shipped.

A local Flask application for image-based inference using a frozen four-class YOLO11n M70 checkpoint. The server defaults to `127.0.0.1`. Uploaded images are decoded in memory and are not intentionally persisted by the application.

## What is included

- Flask backend with `GET /api/v1/health` and `POST /api/v1/predict`.
- JPG/JPEG, PNG and WEBP upload validation; 10 MiB upload limit and 40 MP decoded-image limit by default.
- Four-class JSON predictions with confidence, pixel `xyxy` boxes and normalized `xyxy` boxes.
- Browser UI with local image preview, bounding-box rendering, class counts and a detection table.
- CPU-first inference and serialized inference lock.
- Strict checkpoint SHA-256, byte-size and class-name checks before serving predictions.
- Mock-based automated tests for upload validation, response structure, class mapping, coordinate clipping, error handling and UI rendering.
- Reproducible local setup, checkpoint acquisition and validation scripts.

## Frozen model contract

| ID | Class |
|---:|---|
| 0 | `helmet` |
| 1 | `vest` |
| 2 | `no_helmet` |
| 3 | `no_vest` |

Expected checkpoint: `models/REPLACEMENT-best.pt`  
Expected size: **10,806,675 bytes**  
Expected SHA-256: `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f`

The checkpoint binary and training dataset are not committed to this repository. The fetch script targets the recorded Kaggle dataset version 15 and verifies the exact size and digest before installing the file. Access to that Kaggle artifact remains a separate prerequisite. Do not substitute another checkpoint.

## One-command launch (macOS / Linux)

Prerequisites: Python 3.13, `uv`, Kaggle CLI, and Kaggle credentials with access to the pinned dataset artifact.

```bash
./Launch-M70.command
```

The launcher fetches only `REPLACEMENT-best.pt`, validates the checksum, builds the local environment, runs the mock-based test suite, performs a real-checkpoint CPU smoke test, then starts the Flask application on `http://127.0.0.1:5000`.

Manual setup:

```bash
./scripts/setup_local.sh
python3 scripts/fetch_checkpoint_from_kaggle.py
.venv/bin/python scripts/verify_checkpoint.py models/REPLACEMENT-best.pt
.venv/bin/python scripts/smoke_test_model.py models/REPLACEMENT-best.pt
.venv/bin/python run.py
```

## API

`GET /api/v1/health` reports checkpoint presence and whether the model has been loaded.

`POST /api/v1/predict` accepts `multipart/form-data` with an `image` field. Optional query parameter `confidence` overrides the display confidence filter.

```bash
curl -X POST http://127.0.0.1:5000/api/v1/predict \
  -F 'image=@sample.jpg'
```

The confidence filter defaults to `0.25`. It is an adjustable display filter, **not** a calibrated PPE compliance threshold.

## Verification record

The target-Mac run recorded **38 passing automated tests**, successful real-checkpoint CPU smoke inference, successful local browser inference on a genuine construction-site image, and controlled invalid-image handling. The 38 tests are service/contract tests, not an accuracy benchmark. See [`docs/evidence.md`](docs/evidence.md) and [`BUILD_VERIFICATION.md`](BUILD_VERIFICATION.md).

The screenshot committed at [`docs/screenshots/01-interface-controls.jpg`](docs/screenshots/01-interface-controls.jpg) is a cropped capture of the actual browser interface controls and four-class legend. It does not show prediction output; it is included as a UI reference, not as accuracy evidence. Other local evidence captures and the separate redacted evidence archive are not included in this source snapshot.

## Model evaluation and limitations

- The 998-image development corpus was split into 799 training and 199 validation images. Source/worksite provenance is unresolved for most images; the validation split is **not an independent test set**.
- A separate 12-image / 50-box supplementary evaluation is exploratory only. Reported metrics were approximately Precision 0.565, Recall 0.449, mAP@0.50 0.450 and mAP@0.50:0.95 0.307.
- The precision/recall operating point was selected on the same small evaluation curves and is not a deployment-calibrated threshold.
- There is no independent site-based field benchmark, production acceptance test or safety certification.
- A detection can be missed or incorrectly classified/localized. Absence of a `no_helmet` or `no_vest` detection is not proof of PPE compliance.
- This is a human-review aid only. It must not be the sole basis for safety, access-control or employment decisions.
- The app has no authentication, TLS, user accounts or multi-user security controls. Keep it bound to `127.0.0.1`; do not expose it to a network.

## Data provenance and redistribution

No training images, labels, validation images or dataset archive are distributed in this repository. The project's internal provenance review found unresolved source-level rights/attribution gaps for parts of the upstream development data, including incomplete per-image attribution and some upstream material with unconfirmed reuse permissions. Those gaps are documented as a limitation; this repository does not claim that dataset redistribution rights have been fully cleared. See [`docs/DATASET-PROVENANCE.md`](docs/DATASET-PROVENANCE.md).

## License

This project source is distributed under **GNU Affero General Public License v3.0 (AGPL-3.0)**, consistent with the licensing guidance for projects using Ultralytics YOLO. See [`LICENSE`](LICENSE) and [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md). The model checkpoint is not included; its specific redistribution permissions and the dataset rights remain separate review items. Do not interpret this repository license as resolving third-party data rights.

## Repository layout

```text
app/                 Flask API, browser UI and static assets
scripts/             checkpoint acquisition, verification and setup
models/              empty placeholder; model weights are not committed
tests/               service and checkpoint-acquisition tests
docs/                evidence and provenance disclosures
.github/workflows/   GitHub Actions test workflow
```
