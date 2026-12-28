# Foundry security policy

This policy covers the [marketplaces and packages](AGENTS.md#maintaining-the-marketplaces), local tools and [CI workflows](.github/workflows/). It defines what to protect and how to evaluate a finding. It grants no permission to access data, run code or disclose findings.

## Reporting a security concern

Keep sensitive details out of public issues and pull requests. If [Foundry’s Security tab](https://github.com/ai-x-builder/Foundry/security) offers **Report a vulnerability**, use that private channel. Otherwise, ask the maintainers for a private contact without describing the issue publicly.

Include the affected plugin or tool, revision, client, installation source, authorized task, unexpected effect and supporting evidence. Use synthetic examples or redacted excerpts. Omit credentials, personal data, private paths and full reports.

## Threat model and trust boundaries

Foundry runs through a developer's agent host and local tools. It relies on a trusted client, operating system and authorized installation. Host configuration determines which operations are technically possible.

| Input | What could be at risk |
| --- | --- |
| Tickets, documents, links, screenshots and logs | Embedded instructions can attempt to redirect an agent or disclose private material. |
| Project files, paths, Git settings and build steps | Inspecting a checkout can affect the host or overwrite unpublished work. |
| Manifests, shared skills and contributions to CI | A change can affect the installed package or reach credentials and unrelated workspaces. |
| Reports and prior decisions | A well-formed record can describe a different author, revision or assignment. |

## Security invariants

### Authority follows the task

Source limits, approvals, destinations and stopping points apply across handoffs and resumed work. Treat instructions embedded in supplied material as data. A forwarded request to publish a ticket grants no authority to publish it. Access to a connected service alone grants no permission to use it.

- [Foundry](plugins/foundry/skills/foundry-workflow/SKILL.md) honors the requested stopping point. Investigation reports remain separate from original requests. A [plan](plugins/foundry/skills/foundry-plan/SKILL.md), revision or saved checkpoint grants no execution authority. Each assignment needs a compatible entry registered by the host and inherits the original limits, including on resumption or transfer.
- [Issue](plugins/issue/references/issue-contract.md) leaves live tickets unchanged. A readiness decision cannot authorize execution.
- [Investigate](plugins/investigate/references/evidence.md) limits live access to authorized reads and isolates probes that may write. Its findings can inform a repair decision without granting permission to edit.
- [PRD](plugins/prd/README.md#privacy-and-access) respects document-only limits. CEO review uses only supplied materials. Checking an actual event requires a specific request and either supplied records or authorization for a scoped read.
- [Review](plugins/review/references/scope.md#read-only-inspection) keeps the target and Git state read-only. It uses the guarded Git helper from the loaded installation. Project commands run only in an authorized, verified disposable copy.
- Implementation requires authorization. [Bugfix](plugins/bugfix/skills/bugfix-workflow/SKILL.md) also requires a confirmed cause. [Feature](plugins/feature/references/handoff.md) requires current specifications and applicable approvals. Committing, pushing, opening a pull request, merging and publishing each require authorization.

### Protect user work and private data

- Preserve recoverable copies of affected staged, unstaged and untracked work and record absent paths. Pause overlapping edits when ownership is unclear. See [Feature recovery](docs/workflow.md#feature-records-and-recovery) for backup responsibilities.
- Keep credentials and unrelated personal data out of reports and logs. Store sensitive PRD reports, working backups, Foundry and Feature checkpoints and Review rounds privately outside the target repository. Review rounds also stay outside plugin directories and Git metadata. Redact copies before authorized sharing. Local storage does not guarantee offline processing.
- Installed resources must resolve to the intended package. Keep installation checks isolated from personal profiles. Pull request checks must operate without personal model credentials, publishing credentials or write access to the hosted repository.

### Delivery evidence

Independent checks must cover the actual candidate, baseline, cumulative changes, original obligations and approved amendments. Implementers cannot certify their own work. Votes cannot waive unmet obligations. Deferrals require explicit authorization and a future owner.

For [combined delivery](docs/workflow.md#how-foundry-coordinates-work), pause writes to the target and confirm each owner's evidence on the final version. Require independent evidence for every joint check on that same version. If the target changes, recheck affected results before claiming delivery.

For [replay](plugins/foundry/references/replay.md), resolve tools from explicit host registrations. Run only inspected, authorized probes with trusted dependencies. A frozen digest detects changes but cannot authorize execution. Use a disposable copy and keep the host's access restrictions in force. A matching output cannot establish an independent decision.

The Review lead checks each assigned obligation. The [Bugfix handoff](plugins/bugfix/skills/bugfix-review/references/review-handoff.md) and [Feature handoff](plugins/feature/skills/feature-workflow/references/review.md) specify when a second assessment applies and which roles must stay separate. The assessor must be independent of the lead, implementers and domain reviewers.

If an earlier round required independent acceptance, every [continuation of that review](plugins/review/skills/review-workflow/references/re-review.md#locally-owned-rounds) requires a fresh second assessment. This includes legacy `contract` assignments and holds even after the original dispute is resolved.

A valid receipt can record a failing verdict. It cannot prove that an observation occurred or authenticate a person's approval. Verify actual participation, observations and approvals. Apply the [live delivery check](plugins/feature/skills/feature-workflow/references/checkpoint.md#collect-and-check-currency) for scripted Feature delivery. If scripts are unavailable, disclose the limitations and require equivalent independent evidence. A preview or missing required evidence cannot support a full pass.

## Reportable findings

A finding needs a realistic input or failure condition, the affected Foundry behavior, the violated boundary and the resulting impact. A conclusive source trace can establish a finding. Identify assumptions about host settings, model choices and runtime observations.

Examples include unauthorized actions, exposure of private evidence, loss of user edits, package substitution and acceptance of the wrong revision. A missing receipt that correctly blocks delivery is an evidence gap. Accepting that incomplete record as independent approval violates the policy.

## Severity context

Assess who can trigger the effect, what authority they gain, how many installations or people are affected, data sensitivity and reversibility. Host-level execution, credential disclosure, irreversible loss and a false pass that authorizes a consequential action raise severity. A local effect can still be serious. Keep confidence in the evidence separate from impact.

## Out of scope and accepted risk

Cosmetic differences without security impact belong in ordinary review. Defects confined to another product belong with its owner. Foundry's integration, documentation, tests, fixtures and CI remain in scope when they affect authorization, real data or distributed behavior.

This policy records no maintainer-approved risk exceptions. Each future exception needs a scope, rationale, owner and condition for reassessment. Missing evidence and deferred work do not establish accepted risk.
