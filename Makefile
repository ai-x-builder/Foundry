PYTHON ?= python3

.PHONY: check test eval-prd test-codex test-claude test-antigravity sync-claude sync-routes sync-antigravity package-antigravity
check:
	$(PYTHON) -B -m unittest discover -s tests/marketplace -v
	$(PYTHON) -B -m unittest discover -s tests/bugfix -v
	$(PYTHON) -B -m unittest discover -s tests/feature -v
	$(PYTHON) -B -m unittest discover -s tests/review -v
	$(PYTHON) -B -m unittest discover -s tests/prd -v

test: check

eval-prd:
	$(PYTHON) -B tests/prd/evaluate.py

test-codex: check
	$(PYTHON) -B tools/test_codex_install.py

test-claude: check
	$(PYTHON) -B tools/test_claude_install.py

test-antigravity: check
	$(PYTHON) -B tools/test_antigravity_install.py

sync-antigravity:
	$(PYTHON) -B tools/sync_antigravity.py

package-antigravity:
	$(PYTHON) -B tools/sync_antigravity.py --package

sync-claude:
	$(PYTHON) -B tools/sync_claude_manifests.py

sync-routes:
	$(PYTHON) -B tools/sync_foundry_routes.py
