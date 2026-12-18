# Foundry

Where ideas become software.

Foundry is a [plugin marketplace](.agents/plugins/marketplace.json) for Codex. It currently provides five plugin scaffolds that you can install independently. None of the plugins include skills yet.

| Plugin | Planned responsibilities |
| --- | --- |
| [Foundry](plugins/foundry/plugin.json) | Coordinate workflows and route tasks across plugins |
| [PRD](plugins/prd/plugin.json) | Explore, write, and review product requirements |
| [Review](plugins/review/plugin.json) | Conduct independent and follow-up reviews |
| [Bugfix](plugins/bugfix/plugin.json) | Investigate and fix bugs |
| [Feature](plugins/feature/plugin.json) | Plan, implement, and verify features |

## Repository structure

```text
.agents/plugins/marketplace.json    Marketplace manifest
plugins/
├── foundry/
├── prd/
├── review/
├── bugfix/
└── feature/
docs/workflow.md                    Draft workflow design
tests/marketplace/                  Manifest and directory checks
tools/test_codex_install.py         Isolated installation test
```

Each plugin has its own version and a `plugin.json` manifest at the root of its directory. Each `skills/` directory currently contains only a `.gitkeep` placeholder.

The marketplace handles plugin registration and distribution. The [workflow design](docs/workflow.md) describes how the Foundry plugin will coordinate work across plugins.

## Validation

Run `make check` from the repository root to validate the marketplace manifest, plugin IDs, and directory structure. The checks use only the Python 3.9+ standard library.

If your CLI supports `codex plugin`, run `make test-codex` to register the marketplace, install the plugins, and check which skills Codex discovers. The test uses a temporary profile and leaves your personal installation unchanged. The expected result is five installed plugins and zero skills.
