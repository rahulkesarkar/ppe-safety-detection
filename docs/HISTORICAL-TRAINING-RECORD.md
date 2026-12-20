# Historical CUDA training and checkpoint record

**Record scope:** historical M70 training and validation artifacts. This is not a new training run or a reproduced experiment.

## Recorded training environment

| Field | Recorded value |
|---|---|
| Detector | YOLO11n, four-class PPE detector |
| Ultralytics | 8.4.224 |
| PyTorch | 2.15.0+cu132 |
| TorchVision | 0.29.2+cu132 |
| CUDA | 13.2 |
| GPU | NVIDIA Tesla T4 (GPU 0) |
| Training history | 100 configured epochs and 100 results rows |
| Selected checkpoint | Internal epoch index 97 (one-based epoch 98) |
| Checkpoint size | 10,806,675 bytes |
| Checkpoint SHA-256 | `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe9f2e2e3f` |

The original historical run used a 998-image dataset manifest: 799 training images and 199 validation images, with 4,772 selected boxes. This must not be conflated with a later canonical 1,000-image manifest that contains 801 train and 199 validation records. The two manifests are reconciled in the historical record, but they are not interchangeable.

## Historical development-validation results

The selected checkpoint was evaluated on the 199-image validation partition containing 941 instances. These are validation results from the model-development process, not independent test results.

| Metric | Recorded value |
|---|---:|
| Precision | 0.9147328170 |
| Recall | 0.7234036330 |
| mAP@0.50 | 0.7993327679 |
| mAP@0.50:0.95 | 0.5844841045 |

The historical per-class companion record reports the following values. AP values were reconstructed from displayed log output at three-decimal precision; they should not be represented as newly computed metrics.

| Class | Precision | Recall | F1 | AP@0.50 | AP@0.50:0.95 |
|---|---:|---:|---:|---:|---:|
| helmet | 0.932 | 0.794 | 0.857490 | 0.848 | 0.669 |
| vest | 0.951 | 0.912 | 0.930987 | 0.946 | 0.757 |
| no_helmet | 0.874 | 0.544 | 0.670303 | 0.661 | 0.400 |
| no_vest | 0.902 | 0.644 | 0.751608 | 0.743 | 0.512 |

The original validation runner had a per-class AP extraction defect: it treated Ultralytics `box.ap` as a per-class-by-IoU matrix rather than using `box.all_ap`. The companion record corrects the displayed AP@0.50 and AP@0.50:0.95 values from the original log, and F1 from the original full-precision precision/recall values. Per-class AP@0.75 is not asserted.

## Data and checkpoint integrity boundaries

- The historical checkpoint was recorded in Kaggle dataset `rahulkesarkar/ppe-safety-baseline-checkpoint-v1`, version 15.
- Its expected SHA-256 and byte size are pinned above. The checkpoint binary is not part of this GitHub source repository.
- The historical 199-image validation cohort was used during model selection. It is not an independent test set.
- The historical dataset manifest contains 998 records (799/199). A later canonical manifest contains 1,000 records (801/199); 199 validation image hashes match, 799 historical train images are included in canonical train, and two canonical-only training records have zero selected four-class boxes.
- Source/worksite grouping remains unresolved for most images. See [dataset provenance](DATASET-PROVENANCE.md) and the [20 December qualification decision](QUALIFICATION-STATUS-2026-12-20.md).
- This repository's M70 Flask application loads the frozen checkpoint for local CPU inference. It does not reproduce the historical training run.

## What this record does not establish

This historical record supports the statement that CUDA-based YOLO11n fine-tuning was performed on a Tesla T4. It does **not** establish TensorRT export, TensorRT engine inference, speedup or accuracy parity; a live-camera/RTSP pipeline; a production-hosted inference service; or an end-to-end production MLOps deployment. Those capabilities are not implemented or accepted in the current release.

No independent field benchmark, calibrated safety threshold, production-readiness sign-off or safety certification is claimed.
