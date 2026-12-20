# PPE Safety Detection — M70 Local Inference Prototype

**Portfolio project title:** Fine-Tuned Real-Time PPE Detection and Safety Compliance Monitoring with CUDA-Accelerated Training, TensorRT Optimization, and End-to-End MLOps Deployment.

> **Implementation status:** Historical records document CUDA fine-tuning of the M70 YOLO11n checkpoint on an NVIDIA Tesla T4. That was a separate Kaggle training workflow. This repository publishes the local Flask still-image inference application, which defaults to CPU. TensorRT engine export/inference, live or RTSP camera processing, and production MLOps orchestration/deployment are **not implemented or verified in this release**. The full portfolio title is retained as the requested project title; it must not be read as proof that every named capability has shipped.

## Interactive demo availability

**There is no publicly hosted interactive demo at this time.** The portfolio page is a case study, not a running inference server. The Flask application runs locally on the computer that starts it and binds to `http://127.0.0.1:5000`; that address is not a public link other visitors can open.

To run the application locally, follow [One-command launch (macOS / Linux)](#one-command-launch-macos--linux) below. The launcher requires Python 3.13, `uv`, Kaggle CLI credentials, and access to the pinned Kaggle checkpoint artifact. The checkpoint is not stored in this repository; the launcher fetches the single pinned checkpoint and verifies its byte size and SHA-256 before starting the app.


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

## Historical CUDA training record

Historical M70 artifacts document a YOLO11n fine-tuning run on NVIDIA Tesla T4 (GPU 0), CUDA 13.2, PyTorch 2.15.0+cu132, TorchVision 0.29.2+cu132 and Ultralytics 8.4.224. The history records 100 configured epochs and 100 results rows; the selected checkpoint was saved at internal epoch index 97 (one-based epoch 98). The 199-image / 941-instance validation record reports Precision 0.9147, Recall 0.7234, mAP@0.50 0.7993 and mAP@0.50:0.95 0.5845. This is development validation used during model selection, not independent test performance.

The local Flask app does not perform this training run. Its source release does not include the checkpoint binary, raw training dataset, labels or complete original training notebook. See [the historical record](docs/HISTORICAL-TRAINING-RECORD.md).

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

Two selected M70 UI-evidence screenshots are published under [`docs/evidence/screenshots/`](docs/evidence/screenshots/README.md): the app-ready state and invalid-image handling path. Two additional captures document genuine-image inference and a running detection, but they are **not displayed or included in the current public release** because redistribution rights for the embedded source photograph could not be established. This is a publication-rights restriction, not an indication that the inference workflow failed. The complete evidence ZIP, logs, checkpoint and training datasets are not published. The original cropped interface-controls screenshot remains under `docs/screenshots/`.

## Model evaluation and qualification

- Historical M70 validation used 199 images / 941 instances and reported Precision 0.9147, Recall 0.7234, mAP@0.50 0.7993 and mAP@0.50:0.95 0.5845. It was used during model selection and is not an independent test set.
- A separate 12-image / 50-box supplementary evaluation is exploratory only (Precision 0.5649, Recall 0.4488, mAP@0.50 0.4496, mAP@0.50:0.95 0.3066). Precision/recall are reported at the maximum-F1 point on those same small curves, not a calibrated operating threshold.
- On 20 December 2026, the R18 qualification decision was **NOT GRANTED** for independent test-set status. It completed a 410-pair nearest-candidate screen across 82 external images and limited crop-based retrieval; the original-image full scan was not run because the original datasets and runtime manifest were absent.
- Internal source/worksite grouping remains unresolved for 995 of the historical 998 images. External reuse/redistribution rights are not fully cleared.
- The target-Mac runtime record reports 38 service tests, real-checkpoint CPU smoke inference, one genuine-image browser run (11 detections: 5 helmet, 6 vest, zero no_helmet/no_vest) and controlled invalid-image handling. These are runtime checks, not model accuracy results.
- No independent field benchmark, production acceptance test or safety certification is established. A missed or absent negative-class detection does not prove PPE compliance.
- This is a human-review aid only. It must not be the sole basis for safety, access-control or employment decisions.
- The app has no authentication, TLS, user accounts or multi-user security controls. Keep it bound to `127.0.0.1`; do not expose it to a network.

See [the evaluation summary](docs/EVALUATION-SUMMARY.md) and [the R18 qualification record](docs/QUALIFICATION-STATUS-2026-12-20.md).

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
