# M70 Local Deployment — Build and Runtime Verification

## Target-Mac results verified on 2026-12-20

| Check | Result | Evidence boundary |
|---|---|---|
| Pinned M70 checkpoint retrieval | PASS | Retrieved only `REPLACEMENT-best.pt` from Kaggle dataset version 15. |
| Checkpoint byte size and SHA-256 | PASS | 10,806,675 bytes; SHA-256 `0df5c3d6681a7409e2f45fe420c954adc9d47fe4a0489a9ec2be4cbe2f9e2e3f`. |
| Four-class model contract | PASS | `{0: helmet, 1: vest, 2: no_helmet, 3: no_vest}`. |
| Automated test suite | PASS | 38 tests passed on the target Mac after the final UX test hotfix. |
| Real M70 CPU smoke inference | PASS | Real frozen checkpoint loaded and completed inference on a blank synthetic frame; zero detections. Runtime verification only. |
| Browser upload and annotated result | PASS | Target-Mac browser evidence shows a genuine worksite image with annotated boxes, labels, confidence values and a detections table. |
| Invalid-image API handling | PASS | Unsupported/invalid image content is rejected without model inference; target evidence records a 400 `invalid_image` contract for fake-image bytes. |
| Preview UI regression | PASS | Empty-state placeholder is hidden when a rendered image preview is active. |
| Public evidence archive | PASS | Frozen public-redacted evidence copy created after face redaction; original evidence archive preserved unchanged. |

## Public evidence record

Public-redacted evidence archive SHA-256:

`3f8ac053257cdc58230a53da1381f3cee6f66ff5cec91108c21ef893f72b1187`

The public-redacted archive contains runtime evidence, four screenshots, checksums and the associated verification records. The original unredacted evidence archive is preserved separately and is not part of this repository.

## Static checks in the release source

| Check | Result |
|---|---|
| Python compilation | PASS |
| JavaScript syntax (`node --check`) | PASS |
| Shell syntax | PASS |
| Offline source validation | PASS |

## Interpretation and limitations

- The blank-frame smoke test proves checkpoint load and one CPU inference call; it does not establish model accuracy.
- The browser evidence demonstrates successful local upload/inference behaviour on the recorded demonstration image; it is not an independent field benchmark.
- Confidence scores are model outputs and are not calibrated PPE compliance thresholds.
- The local app is a development prototype, not certified workplace safety equipment.
