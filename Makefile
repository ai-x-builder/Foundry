PYTHON ?= python3

.PHONY: check test test-codex test-claude sync-claude sync-routes
check:
	$(PYTHON) -B -m unittest discover -s tests/marketplace -v
	$(PYTHON) -B -m unittest discover -s tests/bugfix -v
	$(PYTHON) -B -m unittest discover -s tests/feature -v
	$(PYTHON) -B -m unittest discover -s tests/review -v

test: check

test-codex: check
	$(PYTHON) -B tools/test_codex_install.py

test-claude: check
	$(PYTHON) -B tools/test_claude_install.py

sync-claude:
	$(PYTHON) -B tools/sync_claude_manifests.py

sync-routes:
	$(PYTHON) -B tools/sync_foundry_routes.py
