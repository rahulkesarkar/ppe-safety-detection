# M70 evaluation summary

## Development data

- Internal corpus: 998 images and 4,772 boxes.
- Development split: 799 training images and 199 validation images.
- The project provenance review recorded unresolved source/worksite grouping for 995 images. The 199-image validation split is therefore treated as provisional development validation, not as independent test data.

## Supplementary evaluation

A separate exploratory evaluation recorded 12 images and 50 mapped boxes. Reported aggregate metrics:

| Metric | Recorded value |
|---|---:|
| Precision | 0.5649 |
| Recall | 0.4488 |
| mAP@0.50 | 0.4496 |
| mAP@0.50:0.95 | 0.3066 |

Precision and recall correspond to the maximum-F1 point on the same evaluation curves. They are descriptive diagnostics and not a separately calibrated threshold. The sample size is not sufficient to establish generalization across sites or conditions.

## Local runtime verification (separate from model accuracy)

The target-Mac verification record reports 38 automated service tests passing, real-checkpoint CPU smoke inference completing, a genuine-image browser run returning 11 detections (5 `helmet`, 6 `vest`, 0 `no_helmet`, 0 `no_vest`), and invalid-image requests being rejected. These are local runtime results, not accuracy metrics or evidence of PPE compliance. Zero negative-class detections on one image do not establish that workers are compliant.

## Conclusion

The evidence supports a frozen development checkpoint with a working local inference prototype and a small exploratory evaluation. It does not support a claim of independent field accuracy, calibrated compliance decisions, production readiness or safety certification.
