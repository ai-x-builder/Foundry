# Working on Foundry

## Where guidance belongs

Keep each rule in one place and link to it elsewhere. Before editing, check the working tree and read the material relevant to your change.

| Change | Source |
| --- | --- |
| Plugin selection and first use | [Root README](README.md) for users. Keep one example per active plugin and link to its guide. |
| Plugin introduction and usage | Organize the plugin README around Overview, Requirement and Feature. Add Workflow when useful. Include an example and result for each skill. Link to the relevant `SKILL.md` entries and references for details. |
| Handoffs, saved records or decision ownership | [Workflow guide](docs/workflow.md#how-foundry-coordinates-work) and the participating skills. Keep future plans separate from current behavior. |
| Permissions, user files, private data or delivery evidence | [Security policy](SECURITY.md#security-invariants) |
| Packages, catalogs or releases | [Marketplace maintenance](#maintaining-the-marketplaces) below |

## Product principles

- Deliver the result the user requested. Drafting a ticket for someone to investigate ends with a draft. Investigating now ends with a diagnosis or the evidence still needed.
- Preserve requirement IDs, intent, sources and exclusions. Apply amendments only to the affected clauses. The [retry cases](tests/issue/cases.md#inputs) show how a fix can suppress legitimate repeat submissions.
- Split work by independently useful outcomes. Keep diagnosis, correction and regression coverage for one fix together. Keep joint checks with the parent request.
- Automate repeated work while leaving consequential choices with the user. Keep individual stages available in a larger workflow.

## Skill design

- Define each skill's inputs, output and stopping point. Align the description, picker label, default prompt and example. Distinguish similar requests before acting.
- Reuse prior decisions. Ask only when the answer changes behavior, scope, permission or acceptance. Explain the consequence. If questions are ruled out, identify the gap.
- Lead with the answer. Keep drafts separate from assessments. Localize prose, preserve filenames and status codes, and respect fixed formats such as the [CEO report](plugins/prd/skills/prd-ceo-review/references/report-format.md).
- Distinguish [observations, previews and decisions](docs/workflow.md#review-ownership). Name the version checked, missing evidence and next owner.

## Package structure

Use a plugin for an independently installable capability, a skill for one result and a workflow to coordinate stages. Share guidance in package-local `references/`. Put repeatable checks in tested `scripts/` and leave interpretation to reviewers. Resolve all runtime resources from the installed package.

All three clients load `plugins/<name>/skills/<skill>/SKILL.md`. Keep shared instructions, references and the workflow guide client-neutral. Use unprefixed `plugin:skill` IDs. Link a sibling by its full ID and relative `SKILL.md` path. Across packages, use public IDs and documented outputs. Keep client syntax in READMEs and metadata such as `agents/openai.yaml`.

## Maintaining the marketplaces

The [Claude Code generator](tools/sync_claude_manifests.py) writes the [Claude Code catalog](.claude-plugin/marketplace.json) and `plugins/<name>/.claude-plugin/plugin.json` for packages with at least one `skills/*/SKILL.md`. The [Antigravity generator](tools/sync_antigravity.py) lists available skill packages in the [workspace discovery manifest](.agents/plugins.json). Edit the sources below.

| Field | Where to edit |
| --- | --- |
| Marketplace name, membership, policy and paths | [Codex catalog](.agents/plugins/marketplace.json) |
| Plugin identity | Align catalog name and `source.path`, package directory and `plugin.json` name. |
| Codex category | Update both the catalog entry and `extensions.com.openai.interface.category` in the plugin manifest. |
| Plugin version, description, author, repository and license | `plugins/<name>/plugin.json` |
| Claude Code marketplace `owner.name` and `metadata.description` | The Claude Code generator |

On release, bump the version in the plugin manifest. Keep plugin release numbers and history out of plugin READMEs. Run `make sync-claude` after metadata changes or when adding the first or removing the last skill. Inspect and include the generated changes.

On `Review obsolete manifest`, the generator leaves the named file in place and exits with an error even if other files changed. Check the package list and local edits before removing a confirmed obsolete file. Verify with `python3 tools/sync_claude_manifests.py --check`.

Keep each skill's `name` identical to its directory and write `description` as a double-quoted JSON string on one line. The [catalog tests](tests/marketplace/test_catalog.py) check the header through the first closing `---`, including delimiters with trailing spaces or tabs.

### Antigravity discovery and distribution

After changing availability, package membership or the first or last skill in a package, run `make sync-antigravity`. Include the generated file and verify it with `python3 -B tools/sync_antigravity.py --check`. For everyday use, follow the [local install instructions](README.md#antigravity).

If an available plugin's `skills/` directory is missing or a skill directory cannot be read, the generator exits with code 2 and preserves the discovery manifest. Restore the directory or its permissions before retrying. An empty `skills/` directory is valid.

To prepare a hosted catalog, use a clean checkout with all release files tracked by Git. Replace the example URL with the HTTPS directory where the ZIPs will be hosted.

```sh
make package-antigravity ANTIGRAVITY_BASE_URL=https://downloads.example.org/foundry/v1
```

The build writes `dist/antigravity/marketplace.json` and one ZIP per plugin using working tree contents at tracked paths. Each entry includes the plugin version, download URL and SHA-256 of the exact ZIP. If the build reports obsolete archives, check those files before moving them out of the output directory. The command does not upload anything or list Foundry in Google's marketplace.

After an authorized release, verify the hosted ZIPs with `agy plugin validate --strict dist/antigravity/marketplace.json`. For local verification before publication, `make test-antigravity` serves the same package format over loopback HTTPS with a temporary certificate.

## Verification

Update the owning guide, examples and tests for behavior changes. Run applicable checks from the repository root with Python 3.9+ and Git.

| Change | Check |
| --- | --- |
| Documentation | Resolve links and anchors and check examples. For README changes run `python3 -B -m unittest discover -s tests/marketplace`. |
| Package, script or workflow behavior | Add regression coverage and run `make check`. |
| Shared skills or installation | Run `make test-codex test-claude test-antigravity` with all three clients and OpenSSL on PATH. This includes `make check`. |

[Installation checks](tools/installed_checks.py) use disposable profiles, local loopback endpoints and packaged files. They cannot establish model judgment or reviewer independence.

For a [Foundry evaluation](tests/foundry/README.md), run `make eval-foundry` on a trusted checkout with a signed-in Codex CLI. Two real sessions and their independent agents may incur usage charges. Keep this target out of pull request CI. Use `--reports` for offline checks.

For PRD changes, `make check` runs the [offline regression tests](tests/prd/test_reports.py). To evaluate generated reports on a trusted checkout, run `make eval-prd` locally with a signed-in Codex CLI. This sends [synthetic requests](tests/prd/evaluate.py) and skill content to the model in four separate sessions and may incur usage charges. Each session uses a fresh temporary directory. Keep this target out of pull request CI. To check saved reports offline, run `python3 -B tests/prd/evaluate.py --reports DIR` with the three reports under each of `DIR/{r1,r2,daily,monthly}/`.

For intent or stopping points, replay relevant [Foundry](tests/foundry/cases.md), [Investigate](tests/investigate/cases.md), [Issue](tests/issue/cases.md) or [Feature](tests/feature/cases.md) scenarios in a disposable workspace. If none fits, give two fresh conversations the same synthetic input with different requests. Compare skill selection, sources read, files written, result and stopping point.

Review the final diff. Report changes, checks run and remaining gaps.
