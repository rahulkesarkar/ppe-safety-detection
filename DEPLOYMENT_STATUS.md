# M70 Local Deployment — Status

## Public demo availability

There is **no public hosted interactive demo** in this release. The Flask application is a local service bound to `127.0.0.1:5000`, not a remotely accessible endpoint. The GitHub repository and portfolio case study provide source code and documentation; neither launches a hosted inference session.

To run locally, use [the one-command launcher](README.md#one-command-launch-macos--linux). It requires Python 3.13, `uv`, Kaggle CLI credentials and access to the pinned checkpoint artifact. The checkpoint binary is not committed; the launcher fetches and verifies it before starting the local app.

## Verified target-Mac integration

- The frozen `REPLACEMENT-best.pt` checkpoint was recorded in Kaggle dataset version 15 and validated against the expected byte size and SHA-256.
- The four-class contract passed: `helmet`, `vest`, `no_helmet`, `no_vest`.
- The final target-Mac regression suite passed with **38 tests**.
- Real M70 CPU smoke inference passed on a blank synthetic frame.
- The Flask service started successfully on `127.0.0.1:5000`.
- The browser accepted a genuine construction-site JPG, returned detections, rendered annotated boxes, and displayed class/confidence results.
- Invalid image content was rejected before model inference with a controlled API error.
- Preview layout and invalid-image UX fixes were validated on the target Mac.

## Historical model-development record

A separate historical M70 record documents YOLO11n fine-tuning on NVIDIA Tesla T4 / CUDA 13.2 using PyTorch 2.15.0+cu132 and Ultralytics 8.4.224. It records 100 configured epochs, 100 result rows, and the selected checkpoint at one-based epoch 98. Historical validation metrics are reported as development validation, not independent test performance. See [`docs/HISTORICAL-TRAINING-RECORD.md`](docs/HISTORICAL-TRAINING-RECORD.md).

## Scope boundaries

- The Flask app defaults to `127.0.0.1`; it is not a public production service.
- The app performs still-image CPU inference. It does not perform training or fine-tuning.
- TensorRT engine export/inference, live/RTSP camera processing and production MLOps deployment are not implemented or verified in this release.
- The public source repository does not include the checkpoint binary, training dataset or the four-image redacted evidence archive.
- The 20 December 2026 R18 review did not grant independent test-set status; the original-image full scan was not run.
- No independent field-validation or PPE safety-certification claim is made.
- Model output must not be used as the sole basis for safety or employment decisions.

## Evidence

The historical target-Mac verification record reports the separate redacted evidence archive SHA-256:

`3f8ac053257cdc58230a53da1381f3cee6f66ff5cec91108c21ef893f72b1187`

The archive bytes were not present in the source assembly used for this repository update, so that four-image archive is not claimed as a repository deliverable.
