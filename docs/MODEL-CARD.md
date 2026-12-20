# Model card — M70 PPE development model

## Identity

| Field | Recorded value |
|---|---|
| Architecture | YOLO11n |
| Parameter count | 2,597,780 |
| Checkpoint | `REPLACEMENT-best.pt` (not committed) |
| SHA-256 | `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f` |
| Intended role | Local development / human-review prototype |
| State | Frozen M70 checkpoint; this release does not retrain it |

## Class contract

| ID | Class | Target region |
|---:|---|---|
| 0 | `helmet` | Helmet object region |
| 1 | `vest` | Safety-vest object region |
| 2 | `no_helmet` | Visually assessable head region |
| 3 | `no_vest` | Visually assessable torso region |

Occlusion alone is not proof that PPE is absent. Negative classes refer to visible head/torso regions, not whole-person boxes.

## Data and evaluation boundary

The development corpus is recorded as 998 images / 4,772 boxes (799 train, 199 validation). Source/worksite grouping is unresolved for 995 images, so the validation split is not an independent test set. A separate supplementary evaluation comprised 12 images / 50 boxes and is exploratory only. Reported mAP@0.50 was approximately 0.450 and mAP@0.50:0.95 approximately 0.307. Precision and recall were reported at a maximum-F1 point selected on the same small evaluation curves; this is not an independently calibrated operating threshold.

## Intended use

- Educational and engineering demonstration of a four-class PPE image detector.
- Local inspection of model-generated boxes by a human reviewer.

## Not intended or validated for

- Autonomous PPE enforcement or worker-level decisions.
- Being the sole basis for safety, access, disciplinary or employment decisions.
- Production safety compliance without independent site-based validation, threshold calibration, human oversight and operational acceptance.

## Limitations

- No independent worksite-based final benchmark is established.
- The 12-image supplementary set is too small to represent construction-site diversity.
- Output can miss, misclassify or mislocalize PPE.
- The UI confidence setting is a display filter, not a calibrated compliance threshold.
- The local app does not implement TensorRT, a live camera feed or production MLOps.
- No safety certification or production-readiness assessment is claimed.

## Checkpoint handling

The binary checkpoint is intentionally absent from Git. The acquisition script fetches the named file from the recorded Kaggle dataset version and verifies exact byte size and SHA-256 before installation. Its external acquisition and redistribution permissions are separate from this source-code license; see [`DATASET-PROVENANCE.md`](DATASET-PROVENANCE.md).
