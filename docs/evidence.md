# M70 runtime and qualification evidence

## Target-Mac runtime verification

The target Mac verification on 2026-12-20 recorded:

- Automated service tests: **38 passed**.
- Frozen checkpoint: `REPLACEMENT-best.pt`, 10,806,675 bytes, SHA-256 `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe9f2e2e3f`.
- Real-checkpoint CPU smoke inference: PASS.
- Local Flask health endpoint and browser app: PASS.
- Genuine-image browser inference: 11 detections (5 `helmet`, 6 `vest`, 0 `no_helmet`, 0 `no_vest`) at the displayed confidence filter of 0.25.
- Unsupported file type and invalid image content: controlled API rejections.

These are runtime and service-contract checks. The 38 tests use a deterministic mock detector for application behaviour; the smoke test confirms checkpoint loading and one CPU inference call. Neither is an independent model-accuracy evaluation.

## Screenshots and evidence archive

Two selected screenshots are published under [`evidence/screenshots/`](evidence/screenshots/README.md): the app-ready state and invalid-image handling. Two additional local captures document genuine-image inference and a running detection. They are intentionally **not displayed or included in the current public release** because redistribution rights for the embedded source photograph could not be established. This is a publication-rights restriction, not a failed inference result. The two captures are retained as local project evidence; the evidence ZIP, logs, checkpoint and dataset files are not published.

## Model and dataset qualification

Historical training and validation evidence is summarized in [`HISTORICAL-TRAINING-RECORD.md`](HISTORICAL-TRAINING-RECORD.md). The 20 December 2026 R18 qualification decision is **NOT GRANTED** for independent test-set status; the original-image full scan was not run. See [`QUALIFICATION-STATUS-2026-12-20.md`](QUALIFICATION-STATUS-2026-12-20.md).

## Interpretation limits

These records do not establish independent field accuracy, production readiness, calibrated compliance thresholds or safety certification. The output is a human-review aid only and must not be the sole basis for safety, access, disciplinary or employment decisions.
