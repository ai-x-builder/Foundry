# Foundry

Where ideas become software.

Foundry is a plugin marketplace for [Codex](.agents/plugins/marketplace.json) and [Claude Code](.claude-plugin/marketplace.json). Both clients use the same 27 skills across five independently installable plugins. The Codex catalog also includes the Foundry coordinator scaffold.

Start with [Codex](#install-and-use-prd) or [Claude Code](#install-with-claude-code). Install Review alongside Bugfix or Feature for independent verification. Repository reviews require Python 3.9 or later and Git.

| Plugin | Available today | Planned work |
| --- | --- | --- |
| [PRD](plugins/prd/README.md) | Combined review, completeness, clarity, evidence gathering, and CEO investment review | Requirements exploration and writing |
| [Foundry](plugins/foundry/plugin.json) | Codex scaffold with no skills yet | Coordinate work and route tasks across plugins |
| [Review](plugins/review/README.md) | Change reviews, requirements acceptance, follow-ups and six independent specialist checks including UX | — |
| [Bugfix](plugins/bugfix/README.md) | Root cause investigation, fixes, independent verification and limited repair rounds | — |
| [Feature](plugins/feature/README.md) | Product and technical specifications, local implementation, simplification, independent verification and delivery with Review | — |
| [Issue](plugins/issue/README.md) | Triage feedback, draft and refine issues, split independent outcomes and check readiness | — |

## Install with Claude Code

We tested local installation and skill loading with Claude Code `2.1.89` and `2.1.357`. Register one source per profile. To use the default branch, run the following command in your shell.

```sh
claude plugin marketplace add ai-x-builder/Foundry
```

For a local development copy, run `claude plugin marketplace add "$PWD"` from the Foundry repository root in place of the GitHub command.

Install the plugins you need in your shell. Check `claude plugin list --json` for the enabled plugins, then open a new Claude Code session in your project and try a prompt from the last column.

| Plugin | Shell command | Claude Code prompt |
| --- | --- | --- |
| PRD | `claude plugin install prd@foundry` | `/prd:reviewer Review docs/prd.md for missing requirements.` |
| Review | `claude plugin install review@foundry` | `/review:review-workflow Check my uncommitted changes for regressions.` |
| Bugfix | `claude plugin install bugfix@foundry` | `/bugfix:bugfix-investigate Why does the parser reject empty input? Stop after diagnosis.` |
| Feature | `claude plugin install feature@foundry` | `/feature:feature-workflow Draft a product specification for tap-to-search. Stop before technical design.` |
| Issue | `claude plugin install issue@foundry` | `/issue:issue-create Draft a bug report. Retrying a timed-out post displays it twice.` |

The detailed examples below use Codex syntax. In Claude Code, replace the leading `$` in a named skill with `/` and keep the plugin and skill names. For example, `$review:review-code` becomes `/review:review-code`. For a Codex `@` mention, choose the corresponding skill from that plugin's table.

To upgrade, refresh the GitHub source with `claude plugin marketplace update foundry` or update your local checkout. Run `claude plugin update issue@foundry` for Issue, substituting the plugin name you installed, then restart Claude Code.

## Install and use PRD

Use a Codex CLI with `codex plugin` support. We tested local installation and skill loading with `codex-cli 0.179.0-alpha.5.1` and `0.180.0`. Choose one marketplace source per profile.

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

For either source, check that `prd@foundry` shows `installed, enabled`. Version `0.2.1` includes the standalone CEO investment review.

### First review

Start a new Codex conversation. Type `@`, select **PRD** from the plugin picker, and describe what you want to know. Replace `docs/prd.md` with your file path or supply the text directly.

```text
@PRD Review the requirements in docs/prd.md.
```

For a separate investment decision, try this prompt.

```text
@PRD From a CEO's perspective, is the proposal in docs/prd.md worth funding this quarter?
```

With `@PRD`, Codex uses your request and the conversation to choose a skill. See the [PRD guide](plugins/prd/README.md#choose-a-review) for examples of all five reviews.

### Choose a skill directly

To specify a particular review, start your request with its `$prd:` skill name.

| Skill | Example prompt |
| --- | --- |
| [Combined review](plugins/prd/skills/reviewer/SKILL.md) | `$prd:reviewer Review docs/prd.md. What can proceed and which decisions are still open?` |
| [Completeness review](plugins/prd/skills/completeness-review/SKILL.md) | `$prd:completeness-review Check docs/prd.md for missing materials. Quote the relevant passages.` |
| [Clarity review](plugins/prd/skills/clarity-review/SKILL.md) | `$prd:clarity-review Check the primary flow, boundaries, and failure cases in docs/prd.md.` |
| [Review evidence](plugins/prd/skills/review-evidence/SKILL.md) | `$prd:review-evidence Check the existing behavior described in docs/prd.md against src/ in read-only mode. Cite the supporting code.` |
| [CEO investment review](plugins/prd/skills/ceo-review/SKILL.md) | `$prd:ceo-review Should we fund the proposal in docs/prd.md this cycle? What should we commit to first, and what evidence would change the decision?` |

A combined review writes `review-report.md`, `completeness-report.md`, and `clarity-report.md` locally. It also writes `evidence-report.md` when it gathers new evidence. These reviews follow the language of your request unless you specify another language.

The CEO review runs independently, uses only the materials you supply, and writes a Chinese recommendation to `ceo-review.md` by default. The combined review does not invoke it. Each skill's report guide includes an English–Chinese terminology table.

### Control access and protect reports

A combined review may consult authorized code, knowledge bases, or documentation to check prior behavior. Runtime records require a specific request and supplied records or explicit authorization. For a review limited to the document, use a prompt like this one.

```text
$prd:reviewer Review only the text in docs/prd.md. Do not open links, inspect code, query knowledge bases, or read runtime records. Save the reports in a new directory outside the repository.
```

Reports can contain quotations, file paths, internal links, and revision details. Keep sensitive reports outside the repository and redact them before sharing. The [PRD guide](plugins/prd/README.md#privacy-and-access) covers access to linked sources, output locations, and safe sharing.

### Upgrades

For a GitHub installation, run `codex plugin marketplace upgrade foundry` to refresh the marketplace. For a local installation, update the checkout. In either case, run `codex plugin add prd@foundry` again, check the installed version, and start a new conversation.

## Install and use Review

Review works independently of PRD. Use a Codex CLI with plugin support, Python 3.9 or later, and Git for repository reviews.

If you already registered Foundry for PRD, reuse that marketplace. Otherwise, choose one source per profile.

- **GitHub** — Run `codex plugin marketplace add ai-x-builder/Foundry` to use the default branch.
- **Local checkout** — For unpublished changes, run `codex plugin marketplace add "$PWD"` from the Foundry repository root.

To upgrade, run `codex plugin marketplace upgrade foundry` for a GitHub source or update your local checkout. Then run the same commands as for a first install.

```sh
codex plugin add review@foundry
codex plugin list -m foundry
```

Check that `review@foundry` is installed and enabled at version `0.2.2`. If you see an older version or use a preview skill name, see the [upgrade guide](plugins/review/README.md#upgrading).

Start a new conversation in the project to inspect. Select **Review** with `@` and try `@Review Check for regressions.` Review asks [which changes to inspect](plugins/review/README.md#quick-start). To skip the question, name the target up front, for example `@Review Check my uncommitted changes for regressions.` To choose a particular check, use an explicit skill.

| Skill | Example prompt |
| --- | --- |
| [Review workflow](plugins/review/skills/review-workflow/SKILL.md) | `$review:review-workflow Review my changes against docs/requirements.md and report what needs fixing.` |
| [Code correctness](plugins/review/skills/review-code/SKILL.md) | `$review:review-code Check the changed parser for wrong results on empty input.` |
| [Interface and state](plugins/review/skills/review-seams/SKILL.md) | `$review:review-seams Can the new reader still load existing records?` |
| [Test effectiveness](plugins/review/skills/review-tests/SKILL.md) | `$review:review-tests Would these tests catch the original regression?` |
| [Error handling](plugins/review/skills/review-errors/SKILL.md) | `$review:review-errors What happens if the second write fails and the caller retries?` |
| [User experience](plugins/review/skills/review-ux/SKILL.md) | `$review:review-ux Check my uncommitted changes. Can users still reach Save with the keyboard open and large text enabled?` |
| [Documentation](plugins/review/skills/review-docs/SKILL.md) | `$review:review-docs Check the setup instructions against the CLI.` |

Review keeps the target read-only. A specialist returns its own report and receipt. The workflow selects specialists by risk. If you supply requirements, it also checks each one against the evidence. To check only the promised outcome, try `$review:review-workflow Run an acceptance-only review against docs/requirements.md.` Keep the entire private report directory in its original location outside the project for a [follow-up review](plugins/review/README.md#verify-a-fix).

## Install and use Bugfix

Use the [same marketplace setup as Review](#install-and-use-review). For unpublished changes, register the local checkout. Install both plugins for the full workflow. Investigation and implementation can run with Bugfix alone.

```sh
codex plugin add bugfix@foundry
codex plugin add review@foundry
codex plugin list -m foundry
```

Check that `bugfix@foundry` is installed and enabled at version `0.2.1` and that Review is enabled. Review 0.2.2 includes UX checks for interface fixes. In a new conversation, select **Bugfix** with `@` and describe the failure, expected behavior and any limits. To select a stage directly, use its full name.

| Skill | Example prompt |
| --- | --- |
| [Bugfix workflow](plugins/bugfix/skills/bugfix-workflow/SKILL.md) | `$bugfix:bugfix-workflow Fix the parser failure on empty input, add a regression test and get an independent review.` |
| [Investigation](plugins/bugfix/skills/bugfix-investigate/SKILL.md) | `$bugfix:bugfix-investigate Why does the parser reject empty input? Stop after diagnosis.` |
| [Implementation](plugins/bugfix/skills/bugfix-implement/SKILL.md) | `$bugfix:bugfix-implement Apply the fix confirmed in investigation.md and rerun the failing test.` |
| [Fix review](plugins/bugfix/skills/bugfix-review/SKILL.md) | `$bugfix:bugfix-review Check the uncommitted fix against the original failure and the reports in this conversation.` |

Bugfix checks review readiness before editing and requests a second independent acceptance assessment alongside the lead's check on every round. It can still investigate and implement a fix when Review is unavailable, but withholds a pass. The default limit is three repair rounds after the initial fix. See the [Bugfix guide](plugins/bugfix/README.md) for follow-ups, interaction evidence and preserving existing edits.

## Install and use Feature

Use the [same marketplace setup as Review](#install-and-use-review). For unpublished changes, register the local checkout. Feature supports individual stages on its own. Install Review too for full delivery.

```sh
codex plugin add feature@foundry
codex plugin add review@foundry
codex plugin list -m foundry
```

Look for `feature@foundry` version `0.2.0`. In a new conversation, select **Feature** with `@` and describe one outcome. Use the full skill name to set a specific stopping point.

| Skill | Example prompt |
| --- | --- |
| [Feature workflow](plugins/feature/skills/feature-workflow/SKILL.md) | `$feature:feature-workflow Implement tap-to-search locally. Show me TECH for approval first, then verify and review the result.` |
| [Product behavior](plugins/feature/skills/feature-product/SKILL.md) | `$feature:feature-product Turn this issue into PRODUCT.md. Preserve the acceptance IDs and flag open product choices.` |
| [Technical design](plugins/feature/skills/feature-tech/SKILL.md) | `$feature:feature-tech Map this approved PRODUCT.md to the current code and checks. Stop after TECH.md.` |
| [Implementation](plugins/feature/skills/feature-implement/SKILL.md) | `$feature:feature-implement Implement the approved specifications and run focused tests.` |
| [Simplification](plugins/feature/skills/feature-simplify/SKILL.md) | `$feature:feature-simplify Can we remove the second copy of the search term without losing user input?` |
| [Runtime verification](plugins/feature/skills/feature-verify/SKILL.md) | `$feature:feature-verify Check that one tap submits exactly one request. Report the evidence without editing.` |

The [Feature guide](plugins/feature/README.md) covers specification reuse, approvals, design comparisons and resumption. Feature keeps development local and requests independent checks before reporting a pass.

## Install and use Issue

Follow the [Issue installation guide](plugins/issue/README.md#install) and run `codex plugin add issue@foundry` after registering the marketplace. Look for `issue@foundry` version `0.2.1` and start a new conversation to use all five skills.

| Skill | Example prompt |
| --- | --- |
| [Draft an issue](plugins/issue/skills/issue-create/SKILL.md) | `$issue:issue-create Draft a bug report. After the upgrade, retrying a timed-out post displays it twice. Two deliberate submissions must still work.` |
| [Triage reports](plugins/issue/skills/issue-triage/SKILL.md) | `$issue:issue-triage Compare these reports for duplicates and explain the known impact. Leave the tickets unchanged.` |
| [Refine an issue](plugins/issue/skills/issue-refine/SKILL.md) | `$issue:issue-refine Update the draft above. Support confirmed the duplicate persists after refresh. Keep the original scope and acceptance criteria.` |
| [Split an issue](plugins/issue/skills/issue-split/SKILL.md) | `$issue:issue-split Separate the retry fix and the new draft recovery feature. Show how each original requirement will be verified.` |
| [Issue readiness review](plugins/issue/skills/issue-review/SKILL.md) | `$issue:issue-review Check the draft above for readiness to investigate. Leave the text unchanged.` |

Issue returns Markdown in the conversation by default. You can [combine triage, splitting and readiness checks](plugins/issue/README.md#triage-and-split-feedback) in one request. Publishing an issue or starting the engineering work requires a separate request.

## Repository structure

```text
.agents/plugins/marketplace.json    Codex marketplace
.claude-plugin/marketplace.json     Claude Code marketplace
plugins/
├── foundry/
├── prd/
│   ├── README.md                   User guide and privacy guidance
│   ├── plugin.json                 PRD manifest
│   └── skills/                     Five skills and their references
├── review/
│   ├── README.md                   Usage, evidence and follow-up reviews
│   ├── plugin.json                 Review manifest
│   ├── skills/                     Review workflow and six specialists
│   ├── references/                 Shared scope, strategy and submission rules
│   └── scripts/                    Shared evidence protocol
├── bugfix/
│   ├── README.md                   Usage, review requirements and repair limits
│   ├── plugin.json                 Bugfix manifest
│   └── skills/                     Workflow, investigation, implementation and fix review
├── feature/
│   ├── README.md                   Feature delivery and standalone usage
│   ├── plugin.json                 Feature manifest
│   ├── skills/                     Workflow, product, tech, implementation, simplification and verification
│   ├── references/                 Handoff, design scope and runtime evidence
│   └── scripts/                    Versioned checkpoints and evidence checks
└── issue/
    ├── README.md                   Issue preparation, report types and examples
    ├── plugin.json                 Issue manifest
    ├── skills/                     Creation, triage, refinement, splitting and review
    └── references/                 Shared rules, report guides and four Markdown templates
docs/workflow.md                    Current roles and planned coordination
tests/marketplace/                  Catalog, package, and documentation checks
tests/feature/                      Feature checkpoints and Review handoff
tests/issue/                        Issue preparation scenarios for manual review
tests/review/                       Local review protocol and regression tests
tools/sync_claude_manifests.py      Generate or check Claude Code manifests
tools/test_codex_install.py         Codex installation and invocation checks
tools/test_claude_install.py        Claude Code installation and invocation checks
```

Each plugin ships its own skills, references and scripts. The [workflow design](docs/workflow.md) explains how the plugins work together.

### Writing shared skills

Use the unprefixed `plugin:skill` identifier in shared instructions, references and the workflow guide. For a sibling skill, use its full identifier as the label of a relative link to its `SKILL.md`. For another plugin, refer to its public identifier alone, such as `review:review-workflow`. Keep client-specific commands and tool names in the READMEs and client metadata such as `agents/openai.yaml`.

### Maintaining both marketplaces

Edit the Codex catalog and each plugin's root `plugin.json` as the source of truth. For a release, increment the affected plugin's version and update its documentation. Run `make sync-claude` and commit the generated `.claude-plugin/marketplace.json` and `plugins/<name>/.claude-plugin/plugin.json` files with the changes. Only plugins with a `skills/<name>/SKILL.md` entry appear in the Claude Code catalog. Run `python3 tools/sync_claude_manifests.py --check` to check for drift without writing files.

## Validation

Run `make check` from the repository root with Python 3.9 or later and Git. These checks use the standard library to validate the catalog, plugin IDs, package structure, skill metadata, README prompts and skill reference links. The Review tests use temporary local repositories to exercise scope selection, evidence, voting, sealing and follow-ups.

The [platform neutrality checks](tests/marketplace/test_skill_neutrality.py) scan shared Markdown for client-specific instructions and prefixes, unknown skill references and mismatched links. Run them alone with `python3 -B -m unittest discover -s tests/marketplace -p test_skill_neutrality.py`.

The [Issue scenarios](tests/issue/cases.md) cover all five skills and their combinations. The automated checks cover the entry points, reference files, links and the structure of the [four templates and example drafts](plugins/issue/README.md#four-report-types).

The [Feature scenarios](tests/feature/cases.md) exercise product decisions and stage boundaries. Automated tests run the checkpoint and Review CLIs against disposable repositories.

Run `make test-codex` or `make test-claude` with the corresponding CLI on your path. Both targets run `make check` first. To test both clients with a single run of the shared checks, use `make test-codex test-claude`.

Each installation test registers the local checkout in a temporary profile. The Codex test installs all six plugins and checks each default prompt. The Claude Code test validates the manifests and checks all slash commands with plugins installed separately and together. Claude Code can load local skills directly from the checkout, so the test also compares the cached files with the originals.

Both tests inspect the loaded skill text through a local loopback server and run regression tests against installed files. They require no model credentials and do not evaluate model responses or reviewer independence.

### Continuous integration

GitHub Actions runs three workflows in parallel on pull requests and pushes to `main`. You can also run each workflow manually from the Actions tab.

- [CI](.github/workflows/ci.yml) runs `make check` on Ubuntu with Python 3.12.
- [Codex integration](.github/workflows/codex-integration.yml) installs a pinned Codex CLI and runs `python3 -Bu tools/test_codex_install.py`.
- [Claude Code integration](.github/workflows/claude-integration.yml) installs a pinned Claude Code CLI and runs `python3 -Bu tools/test_claude_install.py`.

## License

Foundry is available under the [MIT License](LICENSE).
