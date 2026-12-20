# M70 runtime evidence

## Target-Mac verification record

The target Mac verification on 2026-12-20 recorded:

- Automated service tests: **38 passed**.
- Frozen checkpoint: `REPLACEMENT-best.pt`, 10,806,675 bytes, SHA-256 `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f`.
- Real-checkpoint CPU smoke inference: PASS.
- Local Flask health endpoint and browser app: PASS.
- Genuine-image browser inference: 11 detections (5 `helmet`, 6 `vest`, 0 `no_helmet`, 0 `no_vest`) at the displayed confidence filter of 0.25.
- Unsupported file type and invalid image content: controlled API rejections.

These are runtime and service-contract checks. The tests use a deterministic mock detector for application behavior; the smoke test confirms checkpoint loading and one CPU inference call. Neither is an independent model-accuracy evaluation.

## Public screenshot in this repository

[`screenshots/01-interface-controls.jpg`](screenshots/01-interface-controls.jpg) is a people-free crop of the actual UI controls and class legend. It does not show the detection canvas or output. The four-image redacted evidence archive exists separately on the target Mac, but its bytes were not available when this repository snapshot was assembled and it is not claimed as included here.

## Model evaluation boundary

The separate 12-image / 50-box evaluation is exploratory only. The internal 199-image validation split is not independent because provenance/worksite grouping is unresolved for most of the 998-image development corpus. See [`EVALUATION-SUMMARY.md`](EVALUATION-SUMMARY.md) and [`MODEL-CARD.md`](MODEL-CARD.md).

## Limitations

This project does not establish independent field accuracy, production readiness, calibrated compliance thresholds or safety certification. The output is a human-review aid only and must not be the sole basis for safety or employment decisions.
