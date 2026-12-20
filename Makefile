PYTHON ?= .venv/bin/python

.PHONY: setup test source-check verify-checkpoint model-smoke run

setup:
	./scripts/setup_local.sh

test:
	$(PYTHON) -m pytest -q

source-check:
	$(PYTHON) scripts/source_validation.py

verify-checkpoint:
	$(PYTHON) scripts/verify_checkpoint.py models/REPLACEMENT-best.pt

model-smoke: verify-checkpoint
	$(PYTHON) scripts/smoke_test_model.py models/REPLACEMENT-best.pt

run: verify-checkpoint
	$(PYTHON) run.py
