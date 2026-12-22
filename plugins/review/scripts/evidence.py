"""Shared review and verification evidence. No dependency on a delivery workflow."""
import codecs
import errno
import hashlib
import json
import math
import os
from types import MappingProxyType
from typing import NamedTuple

from review_findings import ACTIONS, settled_findings, string_list, text, validate_findings, visible
from review_policy import (
    BALLOT_VERSION, LENSES, acceptance_outcome, assess_risks, assignments, lens_outcome,
    outstanding, prior_sources, rows, structured, workflow,
)

VOTE_FILES = tuple(f"verify-{index}.json" for index in (1, 2, 3))
VERIFICATION_FILES = ("verification.json", "verification-result.json")


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate field {key!r}")
        result[key] = value
    return result


def finite(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("non-finite JSON number")
    return result


def decode_object(data, name):
    record = json.loads(data.decode("utf-8"), object_pairs_hook=unique_pairs,
                        parse_constant=finite, parse_float=finite)
    if not isinstance(record, dict):
        raise TypeError(f"{name} must be an object")
    # JSON strings with lone surrogates cannot be rendered as UTF-8.
    json.dumps(record, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return record


def read_object(path):
    return decode_object(path.read_bytes(), path.name)


def report_text(data):
    value = data.decode("utf-8-sig").replace("\ufeff", "").replace("\r\n", "\n").replace("\r", "\n").strip()
    return value if visible(value) else ""


def has_report(path):
    return path.is_file() and bool(report_text(path.read_bytes()))


def content_hash(data):
    return hashlib.sha256(data).hexdigest()


def normalized_hash(data):
    # Interrupted specialist reports are still archived by both workflows.
    # They have no normalized text and must never count as completed reviews.
    try:
        return content_hash(report_text(data).encode("utf-8"))
    except UnicodeDecodeError:
        return content_hash(data)


def digest(value):
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def check_receipt(scope, record, source):
    if record.get("candidate") != text(scope["candidate"], "scope.candidate"):
        raise ValueError(f"{source} belongs to a different candidate")
    if record.get("acceptance_id") != text(scope["acceptance_id"], "scope.acceptance_id"):
        raise ValueError(f"{source} does not match this acceptance scope")


def implementers(scope):
    people = set(string_list(scope.get("implementers", []), "implementers"))
    if "implementer" in scope:
        people.add(text(scope["implementer"], "implementer"))
    return people


def review_roles(report):
    reviewers = {text(value, f"reviewers.{key}") for key, value in report["reviewers"].items()}
    return reviewers | {text(report["synthesizer"], "synthesizer")}


def current_protocol(scope):
    """Frozen Feature v3 rounds predate lens-bound ballots and attributed coverage."""
    if "ballot_version" in scope:
        if type(scope["ballot_version"]) is not int or scope["ballot_version"] not in (2, 3, BALLOT_VERSION):
            raise ValueError("unsupported review ballot version")
        return True
    return "pass" not in scope or "round" not in scope


def bound_lenses(scope):
    return scope.get("ballot_version") in (3, BALLOT_VERSION)


def assess_coverage(requirements, coverage, gaps, *, scope, code_only=False):
    modern = current_protocol(scope)
    if not isinstance(coverage, dict):
        raise TypeError("coverage must map requirement IDs to evidence")
    if code_only and (requirements or coverage):
        raise ValueError("a code-only scope cannot certify requirements")
    if not requirements and not code_only:
        gaps.append("Original acceptance criteria unavailable")
    for key in requirements:
        if key not in coverage:
            gaps.append(f"Missing acceptance: {key}")
    # Keep requirements recovered from the original request even when absent in the plan.
    protected = []
    for key, row in coverage.items():
        if key != text(key, "requirement ID"):
            raise ValueError("requirement IDs cannot have surrounding whitespace")
        evidence = text(row["evidence"], f"coverage.{key}.evidence")
        status = row["status"]
        if status == "unmet":
            action = row.get("action", "correct")
            if action not in ACTIONS:
                raise ValueError(f"invalid action for {key}")
            sources = string_list(row.get("sources", []), "coverage sources") if modern else []
            if not set(sources).issubset({*scope.get("lenses", []), "contract"}):
                raise ValueError(f"unknown coverage source for {key}")
            protected.append({"id": f"contract/{key}", "sources": list(dict.fromkeys(["contract", *sources])),
                              "action": action, "evidence": evidence})
        elif status == "unverified":
            gaps.append(f"{key}: {evidence}")
        elif status == "deferred":
            text(row["authorization"], f"coverage.{key}.authorization")
        elif status != "met":
            raise ValueError(f"invalid coverage status for {key}")
    return protected


def classify(remaining, gaps):
    actions = {b["action"] for b in remaining}
    if "ask" in actions:
        verdict = "blocked"
    elif "replan" in actions:
        verdict = "needs_replan"
    elif "correct" in actions:
        verdict = "needs_fix"
    elif gaps:
        verdict = "needs_evidence"
    else:
        verdict = "passed"
    return verdict


def next_lenses(review, scope):
    """An absent specialist owes a review even when another finding forced a repair."""
    if workflow(scope) and scope.get("acceptance_only"):
        return []
    selected = scope["lenses"]
    required = {"code", *review["missing_lenses"]}
    required.update(row["lens"] for row in review.get("risk_coverage", {}).values()
                    if row["status"] == "unverified")
    for finding in review["open"]:
        required.update(source for source in finding["sources"] if source in selected)
    if review["verdict"] == "needs_evidence" or review.get("pending_gaps"):
        required.update(selected)
    if workflow(scope):
        required.discard("contract")
    return sorted(required)


def merge_sources(previous, issues):
    """Keep the original reviewers responsible until the issue is closed."""
    sources = dict(previous)
    for issue in issues:
        key = issue["id"]
        sources[key] = list(dict.fromkeys([*sources.get(key, []), *issue["sources"]]))
    return sources


def lens_hashes(artifacts):
    return {value for name, value in artifacts.items() if name.endswith(".md")}


def file_hash(path, *, require_content=False):
    hasher = hashlib.sha256()
    # A source can be a UTF-8 brief (including Unicode spaces) or a binary design file.
    decoder = codecs.getincrementaldecoder("utf-8-sig")(errors="replace") if require_content else None
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
            if decoder is not None and visible(decoder.decode(chunk)):
                decoder = None
    if decoder is not None and not visible(decoder.decode(b"", final=True)):
        raise ValueError(f"empty evidence: {path}")
    return hasher.hexdigest()


def validate_resolutions(report, open_ids, scope=None):
    resolved = report.get("resolved", {})
    if not isinstance(resolved, dict):
        raise TypeError("resolved must map findings to closure evidence")
    if set(open_ids).intersection(resolved):
        raise ValueError("an open finding cannot also be resolved")
    if scope is not None:
        unknown = set(resolved) - set(scope.get("prior", [])) - set(scope.get("prior_gaps", {}))
        if unknown:
            raise ValueError(f"cannot close an unknown prior item: {sorted(unknown)}")
    for key, proof in resolved.items():
        if key != text(key, "resolved ID"):
            raise ValueError("invalid resolved ID")
        text(proof, f"resolved.{key}")
    return resolved


def pending_gaps(scope, report, extra=()):
    """Free-form gaps and unfinished causal inventories require explicit closure evidence."""
    prior = scope.get("prior_gaps", {})
    resolved = report.get("resolved", {})
    if not isinstance(resolved, dict):
        raise TypeError("resolved must map findings to closure evidence")
    active = {key: value for key, value in prior.items() if key not in resolved}
    for key in set(prior).intersection(resolved):
        text(resolved[key], f"closure evidence for {key}")
    for gap in [*string_list(report["gaps"], "gaps"), *extra]:
        key = "gap/" + digest(gap)[:16]
        if key in resolved:
            raise ValueError("a gap cannot be open and resolved at once")
        active[key] = gap
    return active


def input_names(scope):
    lenses = assignments(scope)
    names = ["scope.json", "changeset.json", "findings.json", "shape.json", *VOTE_FILES]
    names.extend(f"{lens}.md" for lens in lenses)
    if bound_lenses(scope):
        names.extend(f"{lens}.json" for lens in lenses)
    return names + list(VERIFICATION_FILES)


class ReviewInputs:
    """One immutable byte snapshot for judgment, rendering, and the evidence manifest."""

    def __init__(self, directory):
        self.directory = directory
        source = directory / "scope.json"
        if source.is_symlink() or not source.is_file():
            raise ValueError("scope.json must be a regular file")
        data = {"scope.json": source.read_bytes()}
        self.scope = decode_object(data["scope.json"], "scope.json")
        self.structured = structured(self.scope)
        for name in input_names(self.scope):
            if name in data:
                continue
            path = directory / name
            if path.is_symlink():
                raise ValueError(f"review evidence cannot be a link: {name}")
            if path.exists():
                if not path.is_file():
                    raise ValueError(f"not a review file: {name}")
                data[name] = path.read_bytes()
        self.files = MappingProxyType(data)
        self.hashes = {name: content_hash(value) for name, value in data.items()}
        if self.scope.get("origin") != "review-workflow" and bound_lenses(self.scope):
            check_receipt(self.scope, self.object("changeset.json"), "caller changeset")

    def object(self, name):
        if name not in self.files:
            raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), str(self.directory / name))
        return decode_object(self.files[name], name)

    def recheck(self):
        if ReviewInputs(self.directory).hashes != self.hashes:
            raise ValueError("review input set or content changed during settlement")


def lens_receipt(scope, lens, reviewer, body):
    return {"candidate": scope["candidate"], "acceptance_id": scope["acceptance_id"],
            "lens": lens, "reviewer": text(reviewer, "reviewer"), "report_sha256": content_hash(body)}


def expert_error(inputs, lens, reviewer):
    scope = inputs.scope
    body = inputs.files.get(f"{lens}.md")
    try:
        readable = body and report_text(body)
    except UnicodeDecodeError:
        return f"Invalid UTF-8 in {lens}.md; obtain a complete report"
    if not reviewer or not readable:
        return f"Missing completed review: {lens}"
    old = scope.get("prior_lens_hashes", [])
    if content_hash(body) in old or normalized_hash(body) in old:
        return f"Prior report reused without a fresh review: {lens}"
    if bound_lenses(scope):
        try:
            recorded = inputs.object(f"{lens}.json")
        except (OSError, ValueError, TypeError):
            return f"Missing or invalid expert receipt: {lens}"
        if recorded != lens_receipt(scope, lens, reviewer, body):
            return f"Expert receipt does not match this scope, reviewer or report: {lens}"
    return None


def submitted_reviewers(inputs, lenses):
    """A specialist still participated even if synthesis declined their report."""
    authors, gaps = set(), []
    if bound_lenses(inputs.scope):
        for lens in lenses:
            if f"{lens}.json" in inputs.files:
                try:
                    submitted = inputs.object(f"{lens}.json")
                    check_receipt(inputs.scope, submitted, lens)
                    authors.add(text(submitted["reviewer"], "expert"))
                except (KeyError, TypeError, ValueError):
                    gaps.append(f"Invalid assignment for {lens}")
    return authors, gaps


def runtime_verifiers(inputs):
    people = set()
    for name in VERIFICATION_FILES:
        if name in inputs.files:
            receipt = inputs.object(name)
            check_receipt(inputs.scope, receipt, name)
            people.add(text(receipt["verifier"], "verifier"))
    if len(people) > 1:
        raise ValueError("conflicting verifier identities")
    return people


class Review(NamedTuple):
    report: dict
    gaps: list
    protected: list
    excluded: set
    missing: list
    details: dict


def load_review(inputs):
    scope = inputs.scope
    standalone = scope.get("origin") == "review-workflow"
    if not standalone and ("changeset_hash" in scope or "selector" in scope):
        raise ValueError("invalid origin for a standalone scope")
    report = inputs.object("findings.json")
    check_receipt(scope, report, "findings")
    lenses = assignments(scope)
    gaps = string_list(report["gaps"], "gaps")
    reviewers = report["reviewers"]
    if not isinstance(reviewers, dict) or not set(reviewers).issubset(lenses):
        raise ValueError("reviewers must map selected lenses to their reviewers")
    coders = implementers(scope)
    excluded = coders | review_roles(report) | set(string_list(report.get("participants", []), "participants"))
    if workflow(scope):
        string_list(list(reviewers.values()), "assigned reviewers")
        lead = text(report["synthesizer"], "synthesizer")
        if "contract" in reviewers and text(reviewers["contract"], "contract") == lead:
            raise ValueError("independent acceptance needs a separate reviewer")
    if "shape.json" in inputs.files:
        shape = inputs.object("shape.json")
        check_receipt(scope, shape, "shape.json")
        excluded.add(text(shape["reviewer"], "shape.reviewer"))
    submitted, invalid = submitted_reviewers(inputs, lenses)
    excluded.update(submitted)
    gaps.extend(invalid)
    missing = []
    details = {}
    outcomes = {}
    if inputs.structured:
        declared = rows(report, "lens_outcomes", lenses)
    for lens in lenses:
        if lens in reviewers and text(reviewers[lens], lens) in coders:
            raise ValueError(f"{lens} reviewer participated in implementation")
        error = expert_error(inputs, lens, reviewers.get(lens))
        if inputs.structured:
            outcome = lens_outcome(lens, declared, error)
            outcomes[lens] = outcome
            if outcome["status"] != "completed" and not error:
                error = f"{lens} ({outcome['status']}): {outcome['reason']}"
        if error:
            gaps.append(error)
            missing.append(lens)

    requirements = string_list(scope["requirements"], "requirements")
    coverage = report["coverage"]
    acceptance_incomplete = "contract" in missing
    if workflow(scope):
        details.update(acceptance_only=scope.get("acceptance_only", False),
                       independent_acceptance=scope.get("independent_acceptance", False))
        if requirements:
            status = acceptance_outcome(report, coders)
            details["acceptance_outcome"] = status
            if status["status"] != "completed":
                gaps.append(f"Workflow acceptance ({status['status']}): {status['reason']}")
                acceptance_incomplete = True
        elif "acceptance_outcome" in report:
            raise ValueError("a quality-only review cannot declare an acceptance outcome")
    protected = assess_coverage(requirements, coverage, gaps, scope=scope,
                                code_only=standalone and not requirements)
    if standalone or workflow(scope):
        if set(coverage).difference(requirements):
            raise ValueError("add recovered requirements to the original scope and review again")
        for key, row in coverage.items():
            if row["status"] == "deferred" and key not in scope.get("deferred", []):
                raise ValueError(f"deferral was not authorized in the scope: {key}")

    inventory_gaps = validate_findings(scope, report, legacy=not inputs.structured)
    ids = {item["id"] for item in [*protected, *report["blockers"]]}
    if inputs.structured:
        details.update(review_schema=scope["review_schema"], lens_outcomes=outcomes,
                       risk_coverage=assess_risks(scope, report, missing, gaps),
                       contract_left=outstanding(requirements, coverage, acceptance_incomplete))
    if standalone or inputs.structured:
        details["contract_reviewed"] = bool(requirements)
        if bound_lenses(scope):
            details["contract_requested"] = bool(requirements)
            details["contract_reviewed"] = bool(requirements) and not acceptance_incomplete and all(
                coverage.get(item, {}).get("status") in ("met", "unmet", "deferred")
                for item in requirements)
    # Validate synthesis before voting. Demotion cannot legalize a contradictory closure.
    closed = validate_resolutions(report, ids, scope)
    if standalone or workflow(scope):
        unresolved = set(scope.get("prior", [])) - ids - set(closed)
        if unresolved:
            raise ValueError(f"missing prior disposition: {sorted(unresolved)}")
    if current_protocol(scope):
        pending = pending_gaps(scope, report, inventory_gaps)
        if ids.intersection(pending):
            raise ValueError("a finding cannot reuse an evidence gap ID")
        gaps.extend(gap for gap in pending.values() if gap not in gaps)
        details["pending_gaps"] = pending
    return Review(report, gaps, protected, excluded, missing, details)


def load_votes(record, ballot, eligible, excluded):
    if record["ballot"] != ballot:
        raise ValueError("stale ballot")
    reviewer = text(record["reviewer"], "reviewer")
    if reviewer in excluded:
        raise ValueError("verifier already participated")
    if not isinstance(record["votes"], list):
        raise TypeError("votes must be an array")
    votes = {}
    for vote in record["votes"]:
        key = text(vote["id"], "vote ID")
        if key not in eligible or key in votes or key != vote["id"]:
            raise ValueError(f"unexpected or duplicate vote: {key}")
        if type(vote["real"]) is not bool or type(vote["belongs"]) is not bool:
            raise ValueError("real and belongs must be booleans")
        text(vote["reason"], "reason")
        votes[key] = vote
    return reviewer, votes


def tally(inputs, ballot, eligible, excluded):
    by_person = {}
    warnings = []
    decisions = {key: [] for key in eligible}
    if eligible:
        for name in VOTE_FILES:
            try:
                person, votes = load_votes(inputs.object(name), ballot, eligible, excluded)
            except (OSError, ValueError, KeyError, TypeError) as error:
                warnings.append(f"{name}: {error}")
                continue
            per_item = by_person.setdefault(person, {})
            for key in eligible:
                if key not in votes:
                    warnings.append(f"{name}: missing vote for {key}")
                    continue
                per_item.setdefault(key, []).append(votes[key])
    # Resolve duplicates per issue, never by the order the files arrived in.
    for person, items in by_person.items():
        for key, votes in items.items():
            if len({(vote["real"], vote["belongs"]) for vote in votes}) != 1:
                warnings.append(f"{person}: conflicting votes for {key}; abstained")
                continue
            if len(votes) > 1:
                warnings.append(f"{person}: duplicate votes for {key}; counted once")
            choice = min(votes, key=digest)
            decisions[key].append(dict(choice, reviewer=person))
    return decisions, warnings, list(by_person)


def ballot_digest(inputs, report, missing, excluded=None, *, archived_v3=False):
    scope = inputs.scope
    parts = [scope, report]
    if bound_lenses(scope) and not (archived_v3 and scope["ballot_version"] == 3):
        # Include all submitted evidence, even when synthesis omitted a reviewer.
        # The set of keys also binds absence. Votes cannot bind themselves.
        evidence = {k: v for k, v in inputs.hashes.items() if k not in VOTE_FILES}
        if scope.get("origin") != "review-workflow":
            # The caller can collect runtime verification after the review.
            # Bind eligibility, not two successive receipts for the same verifier.
            for name in VERIFICATION_FILES:
                evidence.pop(name, None)
            if any("contract" not in item["sources"] for item in report["blockers"]):
                if excluded is None:
                    excluded = load_review(inputs).excluded | runtime_verifiers(inputs)
                parts.append(sorted(excluded))
        parts.append(evidence)
    elif current_protocol(scope):
        # Replay historical ballots against the evidence their version covered.
        extensions = ("md", "json") if bound_lenses(scope) else ("md",)
        parts.append({lens if ext == "md" else f"{lens}.json": inputs.hashes[f"{lens}.{ext}"]
                      for lens in scope["lenses"] if lens not in missing for ext in extensions})
    return digest(parts)


def validate_attribution(scope, review):
    """A missing domain can retain an existing credit but cannot supply a new one."""
    prior = prior_sources(scope)
    missing = set(review.missing).intersection(LENSES)
    if not missing:
        return
    entries = [*review.protected, *review.report["blockers"]]
    if "review_schema" in scope:
        # Earlier notes and discoveries are plain text without attribution.
        entries.extend(review.report.get("notes", []))
        entries.extend(review.report.get("discoveries", []))
    for entry in entries:
        key = entry["id"]
        unsupported = missing.intersection(entry["sources"]).difference(prior.get(key, ()))
        if unsupported:
            raise ValueError(f"{key}: incomplete reviews cannot supply new evidence: {sorted(unsupported)}")


def evaluate(inputs, prepare=False, *, archived_v3=False, late_verifier=False, replay=False):
    """Judge only the supplied snapshot. Historical replay never reads today's checkout."""
    scope = inputs.scope
    review = load_review(inputs)
    # Verify older decisions under their original attribution rules. Live ballots,
    # previews and publication always check the current reports before voting.
    if not replay:
        validate_attribution(scope, review)
    report, gaps, protected, excluded, missing, details = review
    # A late verifier can change who is excluded today, never who was assigned
    # when a caller collected the review. Enforce today's exclusions at tally.
    voters_to_exclude = excluded | runtime_verifiers(inputs)
    ballot = ballot_digest(inputs, report, missing, excluded if late_verifier else voters_to_exclude,
                           archived_v3=archived_v3)
    eligible = [b["id"] for b in report["blockers"] if "contract" not in b["sources"]]
    if prepare:
        return {"candidate": scope["candidate"], "ballot": ballot, "eligible": eligible}
    decisions, warnings, voters = tally(inputs, ballot, eligible, voters_to_exclude)
    remaining = list(protected)
    demoted = []
    for entry in report["blockers"]:
        against = [vote for vote in decisions.get(entry["id"], []) if not (vote["real"] and vote["belongs"])]
        if len(against) < 2:
            remaining.append(entry)
            continue
        if sum(not vote["real"] for vote in against) >= 2:
            disposition = "disproved"
        elif sum(vote["real"] and not vote["belongs"] for vote in against) >= 2:
            disposition = "discovery"
        else:
            disposition = "note"
        demoted.append({"id": entry["id"], "disposition": disposition, "against": len(against)})

    if scope.get("prior_sources"):
        sources = merge_sources(scope["prior_sources"], remaining)
        remaining = [dict(item, sources=sources[item["id"]]) for item in remaining]
    verdict = classify(remaining, gaps)
    result = {"candidate": scope["candidate"], "acceptance_id": scope["acceptance_id"],
            "ballot": ballot, "verdict": verdict, "missing_lenses": missing,
            "open": remaining, "demoted": demoted, "gaps": gaps,
            "voters": voters, "warnings": warnings}
    if scope.get("ballot_version") == 3 and not archived_v3:
        # An uncollected v3 assignment can finish without rewriting its scope.
        result["ballot_version"] = BALLOT_VERSION
    if current_protocol(scope):
        result.update(details, challenges=decisions)
    if inputs.structured:
        result["findings"] = settled_findings(report, remaining, demoted)
    standalone = scope.get("origin") == "review-workflow"
    if standalone and not current_protocol(scope):
        result["contract_reviewed"] = bool(scope["requirements"])
    if standalone:
        result.update(required_lenses=next_lenses(result, scope), resolved=report.get("resolved", {}))
        if inputs.structured:
            # Keep the existing text lists for readers that do not consume structured findings.
            for name, disposition in (("notes", "note"), ("discoveries", "discovery")):
                result[name] = [f"{f['id']} · {f['claim']} · {f['evidence']}" for f in result["findings"]
                                if f["disposition"] == disposition]
            return result
        result.update(notes=string_list(report.get("notes", []), "notes"),
                      discoveries=string_list(report.get("discoveries", []), "discoveries"))
        evidence = {entry["id"]: entry["evidence"] for entry in report["blockers"]}
        for item in demoted:
            if item["disposition"] != "disproved":
                section = "discoveries" if item["disposition"] == "discovery" else "notes"
                result[section].append(f"{item['id']} · {evidence[item['id']]}")
    return result
