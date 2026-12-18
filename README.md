# Foundry

Where ideas become software.

Foundry is a [plugin marketplace](.agents/plugins/marketplace.json) for Codex. Its five plugins install independently. The [PRD plugin](plugins/prd/README.md) reviews product requirements documents, identifies decisions that block progress, and checks evidence about existing behavior.

| Plugin | Available today | Planned work |
| --- | --- | --- |
| [PRD](plugins/prd/README.md) | Combined review, completeness, clarity, and evidence gathering | Requirements exploration and writing |
| [Foundry](plugins/foundry/plugin.json) | Scaffold | Coordinate work and route tasks across plugins |
| [Review](plugins/review/plugin.json) | Scaffold | Conduct independent reviews and follow-up reviews |
| [Bugfix](plugins/bugfix/plugin.json) | Scaffold | Investigate and fix bugs |
| [Feature](plugins/feature/plugin.json) | Scaffold | Plan, implement, and verify features |

## Install and use PRD

Use a Codex CLI with `codex plugin` support. The commands below were tested with `codex-cli 0.179.0-alpha.5.1`. Choose one marketplace source per profile.

### From GitHub

Run these commands from any directory to install the version on the repository's default branch.

```sh
codex plugin marketplace add ai-x-builder/Foundry
codex plugin add prd@foundry
codex plugin list -m foundry
```

### From a local checkout

For unpublished changes or a local development copy, run these commands from the Foundry repository root.

```sh
codex plugin marketplace add "$PWD"
codex plugin add prd@foundry
codex plugin list -m foundry
```

Look for `prd@foundry` with status `installed, enabled`. Version `0.2.0` introduces all four skills below. Version `0.1.0` contains only the plugin scaffold.

### First review

Start a new Codex conversation in a workspace containing your PRD. Paste one of these prompts and replace the example paths with your own.

| Skill | Example prompt |
| --- | --- |
| [Combined review](plugins/prd/skills/reviewer/SKILL.md) | `$prd:reviewer Review docs/prd.md. What can proceed and which decisions are still open?` |
| [Completeness review](plugins/prd/skills/completeness-review/SKILL.md) | `$prd:completeness-review Check docs/prd.md for missing materials. Quote the relevant passages.` |
| [Clarity review](plugins/prd/skills/clarity-review/SKILL.md) | `$prd:clarity-review Check the primary flow, boundaries, and failure cases in docs/prd.md.` |
| [Review evidence](plugins/prd/skills/review-evidence/SKILL.md) | `$prd:review-evidence Check the existing behavior described in docs/prd.md against src/ in read-only mode. Cite the supporting code.` |

A combined review writes `review-report.md`, `completeness-report.md`, and `clarity-report.md` locally. It also writes `evidence-report.md` when it gathers new evidence. Reports follow the language of your request unless you specify another language. Each skill's report guide includes an English–Chinese terminology table.

### Control access and protect reports

A combined review may consult authorized code, knowledge bases, or documentation to check prior behavior. Runtime records require a specific request and supplied records or explicit authorization. For a review limited to the document, use a prompt like this one.

```text
$prd:reviewer Review only the text in docs/prd.md. Do not open links, inspect code, query knowledge bases, or read runtime records. Save the reports in a new directory outside the repository.
```

Reports can contain quotations, file paths, internal links, and revision details. Keep sensitive reports outside the repository and redact them before sharing. The [PRD guide](plugins/prd/README.md#privacy-and-access) covers access to linked sources, output locations, and safe sharing.

### Upgrades

For a GitHub installation, run `codex plugin marketplace upgrade foundry` to refresh the marketplace. For a local installation, update the checkout. In either case, run `codex plugin add prd@foundry` again, check the installed version, and start a new conversation.

## Repository structure

```text
.agents/plugins/marketplace.json    Marketplace manifest
plugins/
├── foundry/
├── prd/
│   ├── README.md                   User guide and privacy guidance
│   ├── plugin.json                 PRD manifest
│   └── skills/                     Four skills and their references
├── review/
├── bugfix/
└── feature/
docs/workflow.md                    Current roles and planned coordination
tests/marketplace/                  Catalog, package, and documentation checks
tools/test_codex_install.py         Isolated installation and invocation checks
```

Each plugin has its own version and a `plugin.json` manifest. Skills and their reference files ship with the plugin. The [workflow design](docs/workflow.md) explains how the plugins will work together.

## Validation

Run `make check` from the repository root with Python 3.9 or later. These checks use the standard library to validate the catalog, plugin IDs, package structure, skill metadata, README prompts, and skill reference links.

Run `make test-codex` to repeat those checks and install all five plugins in a temporary profile. A local loopback server checks the name, path, and full skill text that `codex exec` loads for each default prompt. This test makes no model calls and leaves your personal installation unchanged.

## License

Foundry is available under the [MIT License](LICENSE).
