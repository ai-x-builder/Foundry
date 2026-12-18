PYTHON ?= python3

.PHONY: check test test-codex
check:
	$(PYTHON) -B -m unittest discover -s tests/marketplace -v

test: check

test-codex: check
	$(PYTHON) -B tools/test_codex_install.py
