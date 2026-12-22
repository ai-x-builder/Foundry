"""Validate structured review findings and preserve their evidence through settlement."""
import re
import unicodedata

ACTIONS = ("correct", "replan", "ask")
CATEGORIES = ("behavior", "documentation", "test_gap", "redundant_test", "ownership", "complexity", "other")


def visible(value):
    return any(unicodedata.category(char)[0] not in "CMZ" for char in value)


def text(value, field):
    normalized = value.strip().strip("\ufeff").strip() if isinstance(value, str) else ""
    if not visible(normalized):
        raise ValueError(f"{field} must be a nonempty string")
    return normalized


def string_list(values, field):
    if not isinstance(values, list):
        raise TypeError(f"{field} must be an array")
    result = [text(value, field) for value in values]
    if len(set(result)) != len(result):
        raise ValueError(f"{field} has duplicate entries")
    return result


def _locations(values, field, *, allow_empty=False):
    """Validate citations without consulting the current checkout during historical replay."""
    if string_list(values, field) != values or (not allow_empty and not values):
        raise ValueError(f"{field} requires repository-relative path:line locations")
    ranges = []
    for value in values:
        match = re.fullmatch(r"([^\\:\x00-\x1f]+):([1-9][0-9]*)(?:-([1-9][0-9]*))?", value)
        if not match:
            raise ValueError(f"invalid location in {field}: {value!r}")
        path, first, last = match.groups()
        start, end = int(first), int(last or first)
        if (path.startswith(("~", "$")) or any(part.strip() in ("", ".", "..") for part in path.split("/"))
                or end < start):
            raise ValueError(f"invalid location in {field}: {value!r}")
        ranges.append((path, start, end))
    return ranges


def _check_class(key, inventory, gaps):
    if not isinstance(inventory, dict):
        raise TypeError(f"{key}.causal_class must be an object")
    for field in ("invariant", "mechanism", "method"):
        text(inventory.get(field), f"{key}.causal_class.{field}")
    ranges = []
    for field in ("affected", "clean", "remaining"):
        ranges.extend(_locations(inventory.get(field), f"{key}.causal_class.{field}",
                                 allow_empty=field != "affected"))
    # Different citations can refer to the same member, e.g. file:3 and file:2-4.
    ranges.sort()
    for (previous, _, end), (path, start, _) in zip(ranges, ranges[1:]):
        if previous == path and end >= start:
            raise ValueError(f"overlapping causal class members in {key}: {path}:{start}")
    if inventory["remaining"]:
        gaps.append(f"{key}: unchecked causal class members: {', '.join(sorted(inventory['remaining']))}")


def _check_blocker(key, item):
    if item["category"] in ("ownership", "complexity", "redundant_test"):
        text(item.get("simplification"), f"{key}.simplification")
        text(item.get("preservation"), f"{key}.preservation")
    elif item["category"] == "test_gap":
        text(item.get("regression"), f"{key}.regression")
        text(item.get("assertion"), f"{key}.assertion")


def validate_findings(scope, report, *, legacy=False, replay=False):
    """Return incomplete checks as gaps, independently of a finding's vote eligibility."""
    allowed = {*scope["lenses"], "synthesis", "contract"}
    protected = scope.get("protected", [])
    if scope.get("review_schema") == 3 and "protected" not in scope:
        protected = {key for key, sources in scope.get("prior_sources", {}).items() if "contract" in sources}
    seen = set(scope.get("prior_gaps", {}))
    gaps = []
    sections = ("blockers",) if legacy else ("blockers", "notes", "discoveries")
    for section in sections:
        entries = report.get(section, None if section == "blockers" else [])
        if not isinstance(entries, list):
            raise TypeError(f"{section} must be an array")
        for entry in entries:
            if not isinstance(entry, dict):
                raise TypeError(f"{section} requires structured findings")
            key = text(entry.get("id"), "finding ID")
            # A pre-schema blocker may already be named gap/... . It keeps that
            # ID on continuation, unless it collides with an actual evidence gap.
            reserved = key.startswith(("contract/", "verify/")) or (
                not legacy and key.startswith("gap/") and key not in scope.get("prior", []))
            if key != entry["id"] or key in seen or reserved:
                raise ValueError(f"invalid or duplicate finding ID: {key}")
            seen.add(key)
            sources = string_list(entry.get("sources"), f"{key}.sources")
            if not sources or sources != entry["sources"] or not allowed.issuperset(sources):
                raise ValueError(f"invalid finding sources for {key}")
            if key in protected and "contract" not in sources:
                raise ValueError(f"prior contract finding cannot become a voting item: {key}")
            if scope.get("review_schema") == 3 and "contract" in sources and key not in protected:
                raise ValueError(f"record requirement failures in coverage, not as a contract finding: {key}")
            text(entry.get("evidence"), f"{key}.evidence")
            if section == "blockers" and entry.get("action") not in ACTIONS:
                raise ValueError(f"invalid finding action for {key}")
            if legacy:
                continue
            if "disposition" in entry:
                raise ValueError(f"settlement owns the disposition for {key}")
            if entry.get("category") not in CATEGORIES and not (replay and entry.get("category") == "ux"):
                raise ValueError(f"invalid finding category for {key}")
            for field in ("claim", "impact"):
                text(entry.get(field), f"{key}.{field}")
            _locations(entry.get("locations"), f"{key}.locations")
            if "causal_class" in entry:
                _check_class(key, entry["causal_class"], gaps)
            if section == "blockers":
                _check_blocker(key, entry)
            elif "action" in entry or key in scope.get("prior", []) or key in report.get("resolved", {}):
                raise ValueError(f"nonblocking finding {key} cannot require action or replace a prior finding")
    return gaps


def settled_findings(report, remaining, demoted):
    """Use the final blocker sources, preserving the original details of demoted findings."""
    active = {item["id"]: item for item in remaining}
    decisions = {item["id"]: item["disposition"] for item in demoted}
    result = []
    for item in report["blockers"]:
        key = item["id"]
        if key in active:
            result.append(dict(active[key], disposition="blocking"))
        else:
            result.append(dict(item, disposition=decisions[key]))
    for section, disposition in (("notes", "note"), ("discoveries", "discovery")):
        result.extend(dict(item, disposition=disposition) for item in report.get(section, []))
    return result
