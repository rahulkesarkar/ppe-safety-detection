# Model card — M70 PPE development model

## Identity

| Field | Recorded value |
|---|---|
| Architecture | YOLO11n |
| Parameter count | 2,597,780 |
| GFLOPs | 6.4 |
| Checkpoint | `REPLACEMENT-best.pt` (not committed) |
| SHA-256 | `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe9f2e2e3f` |
| Intended role | Local development / human-review prototype |
| State | Frozen M70 checkpoint; this release does not retrain it |

## Historical training context

The historical record documents YOLO11n fine-tuning on an NVIDIA Tesla T4 using CUDA 13.2, PyTorch 2.15.0+cu132 and Ultralytics 8.4.224. The training history records 100 configured epochs and 100 result rows; the selected checkpoint's internal best-epoch index is 97 (one-based epoch 98). See [historical training record](HISTORICAL-TRAINING-RECORD.md).

This was a separate Kaggle training workflow. The Flask application in this repository is an inference application and defaults to CPU. It does not reproduce that training run.

## Class contract

| ID | Class | Target region |
|---:|---|---|
| 0 | `helmet` | Helmet object region |
| 1 | `vest` | Safety-vest object region |
| 2 | `no_helmet` | Visually assessable head region |
| 3 | `no_vest` | Visually assessable torso region |

Occlusion alone is not proof that PPE is absent. Negative classes refer to visible head/torso regions, not whole-person boxes.

## Data and evaluation boundary

The historical development corpus contains 998 images / 4,772 selected boxes (799 train, 199 validation). The validation partition was used for model selection and is not independent test data. Source/worksite grouping remains unresolved for 995 of 998 images.

Historical validation metrics were Precision 0.9147, Recall 0.7234, mAP@0.50 0.7993 and mAP@0.50:0.95 0.5845 on 199 validation images / 941 instances. A separate 12-image / 50-box evaluation is exploratory only (mAP@0.50 approximately 0.450; mAP@0.50:0.95 approximately 0.307).

The 20 December 2026 R18 review did not grant independent test-set status. Its crop-based retrieval was partial; the original-image scan was not run. See [qualification status](QUALIFICATION-STATUS-2026-12-20.md).

## Intended use

- Educational and engineering demonstration of a four-class PPE image detector.
- Local inspection of model-generated boxes by a human reviewer.

## Not intended or validated for

- Autonomous PPE enforcement or worker-level decisions.
- Being the sole basis for safety, access, disciplinary or employment decisions.
- Production safety compliance without independent site-based validation, threshold calibration, human oversight and operational acceptance.

## Implementation status and limitations

- Historical CUDA fine-tuning on a Tesla T4 is documented.
- The current Flask app performs local still-image inference and defaults to CPU.
- TensorRT engine export, engine inference, latency/throughput optimization and accuracy-parity validation are not implemented or verified in this release.
- Live camera/RTSP processing is not implemented in this release.
- Production MLOps orchestration and production-hosted deployment are not implemented in this release. GitHub Actions currently runs source tests and static validation only.
- No independent worksite-based final benchmark or safety certification is established.
- The confidence setting is a display filter, not a calibrated compliance threshold.

## Checkpoint handling

The binary checkpoint is intentionally absent from Git. The acquisition script fetches the named file from the recorded Kaggle dataset version and verifies exact byte size and SHA-256 before installation. Its external acquisition and redistribution permissions are separate from this source-code license; see [dataset provenance](DATASET-PROVENANCE.md).
