"""Execution and coverage checks for new reviews, independent of any agent runtime."""
from review_findings import string_list, text

REVIEW_SCHEMA = 3
BALLOT_VERSION = 4
LENSES = ("code", "seams", "tests", "errors", "docs", "ux")
RECEIPT_ROLES = (*LENSES, "contract")
RISKS = ("schema", "concurrency", "isolation", "data_loss", "integration", "lifecycle", "parsing",
         "responsiveness")
INCOMPLETE = ("failed", "not_run", "insufficient_evidence")


def structured(scope):
    # Earlier sealed rounds and caller-owned assignments keep their original wire format.
    if "review_schema" not in scope:
        return False
    version = scope["review_schema"]
    if type(version) is not int or version not in (2, REVIEW_SCHEMA) or scope.get("ballot_version") != BALLOT_VERSION:
        raise ValueError("unsupported review schema or ballot version")
    if workflow(scope):
        validate_workflow_ids(scope)
    return True


def workflow(scope):
    return scope.get("review_schema") == 3


def prior_sources(scope):
    """Only exact IDs and original source names can authorize a historical credit."""
    prior = scope.get("prior", [])
    if string_list(prior, "prior") != prior:
        raise ValueError("prior IDs cannot have surrounding whitespace")
    sources = rows(scope, "prior_sources", prior)
    for key, group in sources.items():
        if not group or string_list(group, f"prior_sources.{key}") != group:
            raise ValueError(f"invalid historical attribution for {key}")
    return sources


def validate_workflow_ids(scope):
    """A frozen caller assignment must authorize exact IDs, never substring matches."""
    for field in ("requirements", "deferred", "protected", "lenses"):
        values = scope.get(field, [])
        if string_list(values, field) != values:
            raise ValueError(f"{field} IDs cannot have surrounding whitespace")
    if not set(scope.get("deferred", [])).issubset(scope["requirements"]):
        raise ValueError("defer only explicitly assigned requirements")
    sources = prior_sources(scope)
    prior = set(scope.get("prior", []))
    protected = set(scope.get("protected", []))
    if not protected.issubset(prior):
        raise ValueError("only prior findings can retain contract protection")
    gaps = scope.get("prior_gaps", {})
    if not isinstance(gaps, dict) or prior.intersection(gaps):
        raise ValueError("prior_gaps must map separate gap IDs to missing checks")
    for key, description in gaps.items():
        text(key, "prior gap ID")
        text(description, f"prior_gaps.{key}")
    for key, group in sources.items():
        if "protected" in scope and ("contract" in group) != (key in protected):
            raise ValueError(f"conflicting historical protection for {key}")


def assignments(scope):
    """Return the domain reviewers and any independent acceptance reviewer."""
    lenses = string_list(scope["lenses"], "lenses")
    if not workflow(scope):
        if not lenses or not set(lenses).issubset(RECEIPT_ROLES):
            raise ValueError(f"select at least one of {RECEIPT_ROLES}")
        return lenses
    only = scope.get("acceptance_only", False)
    independent = scope.get("independent_acceptance", False)
    if type(only) is not bool or type(independent) is not bool:
        raise TypeError("acceptance mode flags must be booleans")
    if (only or independent) and not scope["requirements"]:
        raise ValueError("acceptance requires original criteria")
    if only and (lenses or scope["risks"]):
        raise ValueError("acceptance-only cannot include domain reviews or risk assignments")
    if not only and (not lenses or not set(lenses).issubset(LENSES)):
        raise ValueError(f"select at least one of {LENSES}")
    return [*lenses, "contract"] if independent else lenses


def risk_assignments(pairs, lenses):
    assignments = {}
    for risk, lens in pairs:
        if risk not in RISKS or lens not in lenses:
            raise ValueError(f"invalid risk assignment: {risk} -> {lens}")
        if risk == "responsiveness" and lens != "code":
            raise ValueError("assign responsiveness to code")
        if risk in assignments:
            raise ValueError(f"duplicate risk: {risk}")
        assignments[risk] = lens
    return assignments


def rows(report, field, allowed):
    entries = report.get(field, {})
    if not isinstance(entries, dict) or not set(entries).issubset(allowed):
        raise ValueError(f"{field} must be an object keyed by the frozen assignment")
    return entries


def execution_outcome(row, field, error=None):
    """Both an observed completion and valid evidence are required."""
    if not isinstance(row, dict):
        raise TypeError(f"{field} must be an object")
    state = row.get("status")
    if state in INCOMPLETE:
        reason = text(row.get("reason"), f"{field}.reason")
        return {"status": state, "reason": reason}
    if state != "completed" or "reason" in row:
        raise ValueError(f"invalid execution outcome for {field}")
    if error:
        return {"status": "insufficient_evidence", "reason": error}
    return {"status": state}


def lens_outcome(lens, entries, error):
    if lens not in entries:
        return {"status": "insufficient_evidence", "reason": error or "No execution outcome recorded"}
    return execution_outcome(entries[lens], f"lens_outcomes.{lens}", error)


def acceptance_outcome(report, coders):
    if "acceptance_outcome" not in report:
        return {"status": "insufficient_evidence", "reason": "No workflow acceptance check recorded"}
    error = None
    if text(report["synthesizer"], "synthesizer") in coders:
        error = "An implementer cannot certify their own delivery"
    return execution_outcome(report["acceptance_outcome"], "acceptance_outcome", error)


def _responsiveness_traces(traces):
    """Require a reviewer's account of each path without inferring defects from syntax."""
    field = "risk_coverage.responsiveness.traces"
    if not isinstance(traces, list) or not traces:
        raise ValueError(f"{field} must be a nonempty array")
    fields = ("call_chain", "executor", "parameters", "slow_path", "frequency", "fallback", "counterexample")
    result = []
    for index, trace in enumerate(traces):
        if not isinstance(trace, dict):
            raise TypeError(f"{field}[{index}] must be an object")
        result.append({key: text(trace.get(key), f"{field}[{index}].{key}") for key in fields})
    return result


def assess_risks(scope, report, missing, gaps):
    risks = scope["risks"]
    if not isinstance(risks, dict):
        raise TypeError("risks must map each engaged risk to a selected lens")
    risk_assignments(risks.items(), scope["lenses"])
    checks = rows(report, "risk_coverage", risks)
    if not risks and "risk_coverage" not in report:
        gaps.append("Missing risk assessment")
    coverage = {}
    for risk, lens in risks.items():
        row = checks.get(risk, {"status": "unverified", "evidence": "No check recorded"})
        if not isinstance(row, dict) or row.get("status") not in ("checked", "unverified"):
            raise ValueError(f"invalid risk coverage for {risk}")
        if row.get("lens", lens) != lens:
            raise ValueError(f"wrong risk owner for {risk}")
        entry = {"lens": lens, "status": row["status"],
                 "evidence": text(row.get("evidence"), f"risk_coverage.{risk}.evidence")}
        if entry["status"] == "checked":
            for field in ("invariant", "probe"):
                entry[field] = text(row.get(field), f"risk_coverage.{risk}.{field}")
            if risk == "responsiveness":
                entry["traces"] = _responsiveness_traces(row.get("traces"))
            if lens in missing:
                entry.update(status="unverified", evidence=f"Incomplete {lens} review")
        if entry["status"] == "unverified":
            gaps.append(f"Unverified risk {risk} ({lens}): {entry['evidence']}")
        coverage[risk] = entry
    return coverage


def outstanding(requirements, coverage, incomplete):
    """A deferred obligation may coexist with a passing review of this delivery."""
    result = []
    for key in dict.fromkeys([*requirements, *coverage]):
        row = coverage.get(key, {"status": "unverified", "evidence": "Missing acceptance record"})
        if row["status"] == "met":
            if not incomplete:
                continue
            row = {"status": "unverified", "evidence": "Incomplete contract review"}
        item = {"id": key, "status": row["status"], "evidence": row["evidence"]}
        if row["status"] == "deferred":
            item.update(authorization=row["authorization"], owner=text(row.get("owner"), f"coverage.{key}.owner"))
        elif row["status"] == "unmet":
            item.update(action=row.get("action", "correct"), finding=f"contract/{key}")
        result.append(item)
    return result
