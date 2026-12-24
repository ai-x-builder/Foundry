# Foundry

Where ideas become software.

Foundry is a plugin marketplace for **Codex** and **Claude Code**. Pick a task below and install just the plugins you need.

[Install](#install) · [Try a plugin](#try-a-plugin) · [Update](#updates-and-troubleshooting)

## Install

Use a terminal and a client with plugin support. Follow the column for your client.

### 1. Register the marketplace

Register one source per profile. Skip this step if Foundry is already registered.

| Source | Codex | Claude Code |
| --- | --- | --- |
| GitHub | `codex plugin marketplace add ai-x-builder/Foundry` | `claude plugin marketplace add ai-x-builder/Foundry` |
| Local copy, from the Foundry repository root | `codex plugin marketplace add "$PWD"` | `claude plugin marketplace add "$PWD"` |

### 2. Install the plugins you need

| Task | Codex | Claude Code |
| --- | --- | --- |
| Let Foundry choose a skill | `codex plugin add foundry@foundry` | `claude plugin install foundry@foundry` |
| Draft or revise a ticket | `codex plugin add issue@foundry` | `claude plugin install issue@foundry` |
| Review product requirements | `codex plugin add prd@foundry` | `claude plugin install prd@foundry` |
| Check local changes | `codex plugin add review@foundry` | `claude plugin install review@foundry` |
| Diagnose or fix a bug | `codex plugin add bugfix@foundry` | `claude plugin install bugfix@foundry` |
| Specify or build a feature | `codex plugin add feature@foundry` | `claude plugin install feature@foundry` |

The **Foundry** plugin can recommend a skill on its own. To run the task through Foundry, install the plugin that provides that skill too. For example, add **Issue** for ticket drafts. You can also call each plugin directly.

Bugfix can diagnose failures on its own. Feature can draft specifications on its own. For independent verification, install **Review** alongside **Bugfix** or **Feature**.

Feature checkpoints and repository reviews require Python 3.9 or later. Repository reviews also require Git.

### 3. Check your installation

Run `codex plugin list -m foundry` or `claude plugin list --json`. Confirm the plugins you chose are enabled, then start a new session in your project.

## Try a plugin

Try the example for your plugin. Select the plugin name for the full guide.

- **Codex** — Paste the prompt as shown, or type `@` and select the plugin to let Codex choose a skill.
- **Claude Code** — Replace the leading `$` with `/` and keep the rest of the prompt unchanged.

| Plugin guide | Example prompt | What to expect |
| --- | --- | --- |
| [Foundry](plugins/foundry/README.md) | `$foundry:foundry-route Which skill can explain why one retry creates two posts?` | Foundry recommends `bugfix:bugfix-investigate` and leaves your project untouched. |
| [Issue](plugins/issue/README.md) | `$issue:issue-create Draft a bug report. One retry after a timeout creates two posts. Expect one on retry and two for deliberate submissions.` | A Markdown draft in chat with both checks. The tracker stays unchanged. |
| [PRD](plugins/prd/README.md) | `$prd:prd-reviewer Review only the text in docs/prd.md. What is missing or ambiguous?` | A local summary in `review-report.md` with links to the supporting reports. |
| [Review](plugins/review/README.md) | `$review:review-workflow Check my uncommitted changes for regressions.` | Findings and supporting evidence. Your files stay untouched. |
| [Bugfix](plugins/bugfix/README.md) | `$bugfix:bugfix-investigate Why does the CSV importer reject a blank quantity? Stop after diagnosis.` | A cause with evidence or the missing check needed to confirm it. |
| [Feature](plugins/feature/README.md) | `$feature:feature-product Specify how tapping a recent search should submit exactly one request. Flag open decisions.` | A behavior specification you can review before implementation. |

The Foundry and Issue examples work with the sample text alone. For the other examples, adapt paths and behavior to your project. For sensitive material, specify the permitted sources and a private output directory outside the repository. See [privacy and access](plugins/prd/README.md#privacy-and-access).

## Updates and troubleshooting

For GitHub installations, refresh the marketplace first. For local installations, update your checkout instead.

| Client | Refresh GitHub source | Update a plugin |
| --- | --- | --- |
| Codex | `codex plugin marketplace upgrade foundry` | Repeat the [install command](#2-install-the-plugins-you-need) for that plugin. |
| Claude Code | `claude plugin marketplace update foundry` | Replace `NAME` with the plugin name in `claude plugin update NAME@foundry`. |

Start a new session after updating. If a skill is missing, [check your installation](#3-check-your-installation) and compare the installed version with the one in the plugin guide.

## More information

[Plugin workflows](docs/workflow.md) · [Security and reporting](SECURITY.md) · [Contributing](AGENTS.md) · [MIT License](LICENSE)
