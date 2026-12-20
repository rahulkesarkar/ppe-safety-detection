# Third-party software notices

This repository does not vendor or redistribute the Python packages listed below; they are installed from their package distributions by the setup instructions.

| Component | Pinned version | Project use | Upstream license / notice |
|---|---:|---|---|
| Ultralytics | 8.4.224 | YOLO model loading and prediction | AGPL-3.0; see <https://github.com/ultralytics/ultralytics/blob/main/LICENSE> and <https://www.ultralytics.com/license> |
| Flask | 3.1.2 | HTTP application framework | BSD-3-Clause; see <https://github.com/pallets/flask/blob/main/LICENSE.txt> |
| Pillow | 12.3.0 | Image decoding and orientation handling | MIT-CMU; see <https://github.com/python-pillow/Pillow/blob/main/LICENSE> |
| NumPy | 2.3.5 | Array handling and image conversion | BSD-3-Clause; see <https://github.com/numpy/numpy/blob/main/LICENSE.txt> |
| pytest | 9.0.2 | Automated tests | MIT; see <https://github.com/pytest-dev/pytest/blob/main/LICENSE> |
| PyTorch / torchvision | Installed by setup script | Runtime tensor/model support | See <https://github.com/pytorch/pytorch/blob/main/LICENSE> and <https://github.com/pytorch/vision/blob/main/LICENSE> |

Transitive dependencies are resolved by the package manager. Their licenses remain those declared by their respective upstream projects. This table is a release-level summary, not a complete SBOM.
