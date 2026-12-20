# M70 Invalid-Image UX Test Hotfix

## What changed

- Corrected one stale assertion in `tests/test_app.py` so it checks the exact unsupported-extension message already implemented in `app/static/app.js`.
- Added a static source-validation check that compares the required unsupported-file feedback string against the frontend source.
- No inference code, model settings, checkpoint, API behavior, or UI implementation was changed in this hotfix.

## Why

The prior invalid-image UX patch contained the right frontend message but one test expected an older, shorter wording. That produced 37 passing tests and one false-negative test failure. This hotfix aligns the assertion with the shipped message.

## Expected local verification

Run the full local suite from the project root:

```bash
.venv/bin/python -m pytest -q
```

Expected result: 38 passed, 0 failed.
