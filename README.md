# Foundry

Where ideas become software.

Foundry packages software development skills for **Codex**, **Claude Code** and **Antigravity**. Pick a task below and install just the plugins you need.

[Install](#install) · [Antigravity](#antigravity) · [Try a plugin](#try-a-plugin) · [Update](#updates-and-troubleshooting)

## Install

### 1. Register the marketplace

For Codex and Claude Code, register one source per profile. Skip this step if Foundry is already registered. [Antigravity](#antigravity) installs from the checkout directly.

| Source | Codex | Claude Code |
| --- | --- | --- |
| GitHub | `codex plugin marketplace add ai-x-builder/Foundry` | `claude plugin marketplace add ai-x-builder/Foundry` |
| Local copy, from the Foundry repository root | `codex plugin marketplace add "$PWD"` | `claude plugin marketplace add "$PWD"` |

#### Antigravity

Foundry uses [Agent Plugins 1.0.0](https://antigravity.google/docs/build-plugins/), supported in Antigravity App 2.29.0+ and CLI 1.5.9+. We test with [Antigravity CLI](https://antigravity.google/docs/install/?tab=cli) 1.6.4.

**For all projects**, clone Foundry once. From the checkout root, run the `agy` commands in the [installation table](#2-install-the-plugins-you-need). The CLI copies each selected plugin into your user profile, shared with the App. For example, the following commands install Issue and list its three skills.

```sh
git clone https://github.com/ai-x-builder/Foundry.git
cd Foundry
agy plugin install ./plugins/issue
agy plugin list --json
```

**For one workspace**, opening Foundry in Antigravity loads its plugins through [`.agents/plugins.json`](.agents/plugins.json). To use selected plugins in another project, [inherit this manifest](https://antigravity.google/docs/customization-discovery/#discovery-manifests) in that project's `.agents/plugins.json`. Replace the path below with your checkout path. Merge the entry into any existing `inherits` list.

```json
{
  "inherits": [
    { "path": "/path/to/Foundry/.agents/plugins.json", "include_only": ["foundry", "issue"] }
  ]
}
```

### 2. Install the plugins you need

| Task | Codex | Claude Code | Antigravity (from the checkout root) |
| --- | --- | --- | --- |
| Plan from evidence, run or resume related work | `codex plugin add foundry@foundry` | `claude plugin install foundry@foundry` | `agy plugin install ./plugins/foundry` |
| Draft or revise a ticket | `codex plugin add issue@foundry` | `claude plugin install issue@foundry` | `agy plugin install ./plugins/issue` |
| Review product requirements | `codex plugin add prd@foundry` | `claude plugin install prd@foundry` | `agy plugin install ./plugins/prd` |
| Check local changes | `codex plugin add review@foundry` | `claude plugin install review@foundry` | `agy plugin install ./plugins/review` |
| Find a cause, research a system or analyze data | `codex plugin add investigate@foundry` | `claude plugin install investigate@foundry` | `agy plugin install ./plugins/investigate` |
| Assess or fix a defect | `codex plugin add bugfix@foundry` | `claude plugin install bugfix@foundry` | `agy plugin install ./plugins/bugfix` |
| Specify or build a feature | `codex plugin add feature@foundry` | `claude plugin install feature@foundry` | `agy plugin install ./plugins/feature` |

For one known task, install its plugin directly. **Foundry** can plan from the information you supply. If the next step depends on an investigation, enable **Investigate**. To execute a plan, enable the plugins responsible for the work. For example, a repair and a new feature need **Bugfix** and **Feature**.

Install **Investigate** alongside **Bugfix** when starting from symptoms. Bugfix can reuse a current diagnosis with supporting evidence. Feature can draft specifications on its own. For independent verification, install **Review** alongside **Bugfix** or **Feature**.

Checkpoints in **Foundry** and **Feature** require Python 3.9 or later. Repository reviews require Python 3.9 or later and Git.

### 3. Check your installation

Run `codex plugin list -m foundry`, `claude plugin list --json` or `agy plugin list --json`. Confirm the plugins you chose are enabled, then start a new session in your project. For Antigravity workspace discovery, type `/` in the project to check the available skills. The CLI list shows user installations.

## Try a plugin

Try the example for your plugin. Select the plugin name for the full guide.

- **Codex** — Paste the prompt as shown, or type `@` and select the plugin to let Codex choose a skill.
- **Claude Code** — Replace the leading `$` with `/` and keep the rest of the prompt unchanged.
- **Antigravity** — Use [`/skill-name`](https://antigravity.google/docs/slash-commands/#custom-and-plugin-skill-commands). For example, replace `$issue:issue-create` with `/issue-create` and keep the rest of the prompt.

| Plugin guide | Example prompt | What to expect |
| --- | --- | --- |
| [Foundry](plugins/foundry/README.md) | `$foundry:foundry-plan Fix duplicate posts on retry and let authors recover failed drafts. Retrying a recovered draft must also create just one post. Who owns each check?` | A plan in chat with two tasks, their owners and a joint check. No implementation starts. |
| [Issue](plugins/issue/README.md) | `$issue:issue-create Draft a bug report. One retry after a timeout creates two posts. Expect one on retry and two for deliberate submissions.` | A Markdown draft in chat with both checks. The tracker stays unchanged. |
| [PRD](plugins/prd/README.md) | `$prd:prd-reviewer Review only the text in docs/prd.md. What is missing or ambiguous?` | A local summary in `review-report.md` with links to the supporting reports. |
| [Review](plugins/review/README.md) | `$review:review-workflow Check my uncommitted changes for regressions.` | Findings and supporting evidence. Your files stay untouched. |
| [Investigate](plugins/investigate/README.md) | `$investigate:investigate-cause Why does the CSV importer reject a blank quantity?` | A diagnosis with evidence or the missing check needed to confirm it. |
| [Bugfix](plugins/bugfix/README.md) | `$bugfix:bugfix-workflow The importer rejects blank quantities. They should default to 1. Keep explicit zeros unchanged. Does this project need a fix? Stop before editing.` | A repair decision, scope and checks, or the evidence still needed. |
| [Feature](plugins/feature/README.md) | `$feature:feature-product Specify how tapping a recent search should submit exactly one request. Flag open decisions.` | A behavior specification you can review before implementation. |

The Foundry and Issue examples work with the sample text alone. For the other examples, adapt paths and behavior to your project. For sensitive material, specify the permitted sources and a private output directory outside the repository. See [privacy and access](plugins/prd/README.md#privacy-and-access).

## Updates and troubleshooting

For GitHub installations, refresh the marketplace first. For local installations, update your checkout instead.

| Client | Refresh the source | Update a plugin |
| --- | --- | --- |
| Codex | `codex plugin marketplace upgrade foundry` | Repeat the [install command](#2-install-the-plugins-you-need) for that plugin. |
| Claude Code | `claude plugin marketplace update foundry` | Replace `NAME` with the plugin name in `claude plugin update NAME@foundry`. |
| Antigravity | Update the Foundry checkout. | Repeat the local install command for each user installation. Workspace discovery reads the checkout directly. |

Start a new session after updating. If a skill is missing, [check your installation](#3-check-your-installation) and compare the installed version with the `version` field in `plugins/<name>/plugin.json`.

In Codex, run `codex plugin marketplace list` to check the source. GitHub installations use the default branch. To try unpublished changes, register a [local copy](#1-register-the-marketplace).

<details>
<summary>Update saved prompts that use retired skill names</summary>

- **Foundry** — For prompts that used `foundry-route`, call the [plugin for your task](#try-a-plugin) directly. Use [Foundry Plan](plugins/foundry/README.md#feature) to decide what to do or Foundry Workflow to coordinate investigation and delivery.
- **Issue** — Replace `issue-refine` with `issue-create` and identify the draft to revise. For `issue-split`, decide the scope of each ticket yourself or ask Foundry for a plan, then ask `issue-create` to draft them together.
- **PRD** — Use the `prd-` prefix on each skill name, as in `prd:prd-reviewer` for a combined review.
- **Review** — Replace `review-combined` with `review-workflow`. For `review-contract`, use the same workflow and request acceptance only.

</details>

## More information

[Plugin workflows](docs/workflow.md) · [Security and reporting](SECURITY.md) · [Contributing](AGENTS.md) · [Antigravity marketplace builds](AGENTS.md#antigravity-discovery-and-distribution) · [MIT License](LICENSE)
