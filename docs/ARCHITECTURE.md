# System architecture

## Inference application included in this repository

```mermaid
flowchart TD
  A[Browser image upload] --> B[Flask request validation]
  B --> C[Image decode and orientation]
  C --> D[Verify pinned M70 checkpoint integrity]
  D --> E[YOLO11n CPU inference]
  E --> F[Validate classes, confidence and boxes]
  F --> G[JSON prediction response]
  G --> H[Browser overlay, counts and detections table]
```

The Flask service defaults to `127.0.0.1`. Uploaded image data is decoded in memory and is not intentionally written to disk. The model loads lazily and inference is serialized with a lock. The backend returns class labels, confidence, pixel coordinates and normalized coordinates.

## Model-development context

The frozen M70 checkpoint came from a separately managed development/training workflow. This inference repository does not contain training datasets or the training notebook history, and its setup path does not retrain the model. The prior development record includes training on a Kaggle T4 runtime; this does not mean the local Flask application performs CUDA training.

## Not implemented in the shipped local app

- TensorRT export or TensorRT inference.
- Live/RTSP camera ingestion or continuous real-time video analytics.
- Production deployment, authentication, TLS, multi-user access, centralized logging or MLOps orchestration.

These are potential future engineering directions only, not verified release features.
