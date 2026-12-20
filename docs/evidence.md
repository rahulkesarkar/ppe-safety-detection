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

The repository contains one people-free crop of the actual UI controls and four-class legend at [`screenshots/01-interface-controls.jpg`](screenshots/01-interface-controls.jpg). It is a UI reference, not an inference-output screenshot.

A separate target-Mac public-redacted evidence archive is recorded in the local deployment record with SHA-256 `3f8ac053257cdc58230a53da1381f3cee6f66ff5cec91108c21ef893f72b1187`. Its four screenshot payloads were not available in the Library/source assembly used for this update, so the archive has not been added to this repository. A further image uploaded on 20 December shows an inference session but contains an embedded worksite photo whose source-level reuse rights are not cleared; it has therefore not been republished.

## Model and dataset qualification

Historical training and validation evidence is summarized in [`HISTORICAL-TRAINING-RECORD.md`](HISTORICAL-TRAINING-RECORD.md). The 20 December 2026 R18 qualification decision is **NOT GRANTED** for independent test-set status; the original-image full scan was not run. See [`QUALIFICATION-STATUS-2026-12-20.md`](QUALIFICATION-STATUS-2026-12-20.md).

## Interpretation limits

These records do not establish independent field accuracy, production readiness, calibrated compliance thresholds or safety certification. The output is a human-review aid only and must not be the sole basis for safety, access, disciplinary or employment decisions.
