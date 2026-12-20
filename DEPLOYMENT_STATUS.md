# M70 Local Deployment — Status

## Verified target-Mac integration

- Frozen `REPLACEMENT-best.pt` was retrieved from Kaggle dataset version 15 and passed the exact byte-size and SHA-256 gate.
- The four-class contract passed: `helmet`, `vest`, `no_helmet`, `no_vest`.
- The final target-Mac regression suite passed with **38 tests**.
- Real M70 CPU smoke inference passed on a blank synthetic frame.
- The Flask service started successfully on `127.0.0.1:5000`.
- The browser accepted a genuine construction-site JPG, returned detections, rendered annotated boxes, and displayed class/confidence results.
- Invalid image content was rejected before model inference with a controlled API error and a clear browser message.
- The preview layout and invalid-image UX fixes were validated on the target Mac.

## Evidence

A frozen local runtime evidence archive was created and independently checksum-verified. A public-redacted evidence copy was then created after confirming and redacting one real face visible in `04-running-detection.png`.

Public-redacted evidence SHA-256:

`3f8ac053257cdc58230a53da1381f3cee6f66ff5cec91108c21ef893f72b1187`

## Scope boundaries

- Runs on `127.0.0.1` by default; this is not a public production service.
- No training, fine-tuning, checkpoint replacement, or training-dataset download is part of the local deployment.
- CUDA training, TensorRT optimization and broader MLOps architecture remain project-level engineering scope rather than verified capabilities of this local deployment.
- No independent field-validation or PPE safety-certification claim is made.
- Model output must not be used as the sole basis for safety or employment decisions.
