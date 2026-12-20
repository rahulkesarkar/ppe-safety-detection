# M70 evaluation and verification summary

## Historical M70 development validation

The historical YOLO11n M70 checkpoint was evaluated on **199 validation images containing 941 instances**. This partition was used during model selection and is not independent test data.

| Metric | Historical value |
|---|---:|
| Precision | 0.9147 |
| Recall | 0.7234 |
| mAP@0.50 | 0.7993 |
| mAP@0.50:0.95 | 0.5845 |

The historical record also includes per-class companion values. The original per-class AP extraction contained a field-selection defect; the corrected AP@0.50 and AP@0.50:0.95 values were reconstructed from displayed original log output. See [historical training and checkpoint record](HISTORICAL-TRAINING-RECORD.md).

These results describe the model-development validation partition only. They do not demonstrate independent-site accuracy or generalization.

## Supplementary exploratory evaluation

A separate exploratory evaluation recorded 12 images and 50 mapped boxes.

| Metric | Recorded value |
|---|---:|
| Precision | 0.5649 |
| Recall | 0.4488 |
| mAP@0.50 | 0.4496 |
| mAP@0.50:0.95 | 0.3066 |

Precision and recall correspond to the maximum-F1 point on the same small evaluation curves. They are descriptive diagnostics, not a separately calibrated operating threshold. The sample is too small to establish generalization across sites or conditions.

## External test-set qualification

The 20 December 2026 R18 decision is **NOT GRANTED** for independent test-set status.

- 410 nearest-candidate pairs across 82 external images were screened; this was not exhaustive 82 × 998 image matching.
- The broader retrieval compared 27,552 external-to-internal recovered crops and 18,224 recovered train-to-validation crops. No exact duplicate groups were found among these recovered crops, but the results do not prove original-population independence.
- The original-image full scan was not run because the original 998 internal images, 82 external images and runtime manifest were absent from the available package.
- 995/998 internal source/worksite group IDs remain unresolved, and likely video-sequence correlation leads were identified in the external collection.

See [qualification status (20 December 2026)](QUALIFICATION-STATUS-2026-12-20.md).

## Local runtime verification (separate from model accuracy)

The target-Mac verification record reports 38 automated service tests passing, real-checkpoint CPU smoke inference completing, a genuine-image browser run returning 11 detections (5 `helmet`, 6 `vest`, 0 `no_helmet`, 0 `no_vest`), and controlled invalid-image handling. These are local runtime results, not accuracy metrics or evidence of PPE compliance. Zero negative-class detections on one image do not establish that workers are compliant.

## Conclusion

The evidence supports a historical CUDA-trained development checkpoint, a working local CPU image-inference prototype, development-validation metrics, and a limited AI-assisted image-similarity screen. It does **not** support independent field accuracy, independent test-set qualification, calibrated compliance decisions, TensorRT performance, live-camera operation, production deployment, or safety certification.
