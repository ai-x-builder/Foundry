PYTHON ?= python3

.PHONY: check test test-codex
check:
	$(PYTHON) -B -m unittest discover -s tests/marketplace -v
	$(PYTHON) -B -m unittest discover -s tests/bugfix -v
	$(PYTHON) -B -m unittest discover -s tests/feature -v
	$(PYTHON) -B -m unittest discover -s tests/review -v

test: check

test-codex: check
	$(PYTHON) -B tools/test_codex_install.py
