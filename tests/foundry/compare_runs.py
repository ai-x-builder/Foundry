"""Compare paired W07 captures offline, keeping every requested pair in the report."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from statistics import median

import evaluate


def metadata(root):
    audit = root / "audit"
    client = json.loads((audit / "client.json").read_bytes())
    files = json.loads((audit / "version.json").read_bytes())
    plugins = client.pop("plugins")
    if (not isinstance(client["codex"], str) or not client["codex"].strip()
            or not isinstance(client["settings"], list) or not client["settings"]
            or not all(isinstance(option, str) and option for option in client["settings"])
            or not plugins.get("foundry")
            or client.get("review_profile") != "matched-v1"):
        raise ValueError("Expected client settings and matched-v1 review coverage")
    if (not all(isinstance(version, str) and version and f"plugins/{name}/plugin.json" in files
                for name, version in plugins.items())
            or not all(re.fullmatch("[0-9a-f]{64}", digest) for digest in files.values())):
        raise ValueError("Incomplete plugin snapshot")
    snapshot = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    return client, dict(plugins=plugins, snapshot=snapshot)


def spread(values):
    return dict(min=min(values), median=median(values), max=max(values))


def aggregate(rows, field):
    """Only summarize a metric if both sides measured it in every pair."""
    names = sorted({key for row in rows for side in ("baseline", "candidate") for key in row[side][field]})
    stats = {}
    for key in names:
        values = [(row["baseline"][field].get(key), row["candidate"][field].get(key)) for row in rows]
        count = sum(a is not None and b is not None for a, b in values)
        if count != len(rows):
            stats[key] = dict(measured_pairs=count)
            continue
        base, current = map(spread, zip(*values))
        change = (current["median"] / base["median"] - 1) * 100 if base["median"] else None
        stats[key] = dict(measured_pairs=count, baseline=base, candidate=current,
                          change_of_medians_pct=round(change, 2) if change is not None else None,
                          decreases=sum(b < a for a, b in values), ties=sum(a == b for a, b in values),
                          increases=sum(b > a for a, b in values))
    return stats


def analyze(pairs):
    seen, rows = set(), []
    reference = None
    for number, paths in enumerate(pairs, 1):
        row = dict(pair=number, errors=[])
        rows.append(row)
        runs, settings, versions = {}, {}, {}
        for side, path in zip(("baseline", "candidate"), paths):
            row[side] = dict(directory=str(path))
            try:
                root = Path(path).resolve(strict=True)
                run = evaluate.summary(root)
                evaluate.require_checks(run["checks"])
                if run["review_profile"] != "matched-v1":
                    raise ValueError("Use --matched-review for both versions")
                for tag in ("first", "second"):
                    thread = run[tag]["session"]
                    if not isinstance(thread, str) or not thread.strip() or thread in seen:
                        raise ValueError(f"Missing or reused {tag} session")
                    seen.add(thread)
                for value in (*run["totals"].values(), *run["sampled_seconds"].values()):
                    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                        raise ValueError("Invalid measurement")
                row[side].update(totals=run["totals"], sampled_seconds=run["sampled_seconds"])
                settings[side], versions[side] = metadata(root)
                runs[side] = run
            except (OSError, ValueError, KeyError, AttributeError, TypeError, OverflowError, RuntimeError) as exc:
                row["errors"].append(f"{side}: {exc}")
        if row["errors"]:
            continue
        base, current = runs["baseline"], runs["candidate"]
        try:
            delta = evaluate.compare(current, base)
            if (settings["baseline"] != settings["candidate"]
                    or versions["baseline"]["plugins"].keys() != versions["candidate"]["plugins"].keys()):
                raise ValueError("Different client settings")
            cohort = dict(scenario=base["scenario"], checks=base["checks"], client=settings["baseline"],
                          versions=versions)
            if reference is not None and cohort != reference:
                changed = [key for key in cohort if cohort[key] != reference[key]]
                raise ValueError("Inconsistent across pairs: " + ", ".join(changed))
            reference = cohort
            row["change_pct"] = {key: values["change_pct"] for key, values in delta.items()}
        except (ValueError, KeyError, TypeError) as exc:
            row["errors"].append(str(exc))
    valid = sum(not row["errors"] for row in rows)
    overall = None
    if valid and valid == len(rows):
        overall = dict(totals=aggregate(rows, "totals"), sampled_seconds=aggregate(rows, "sampled_seconds"))
    return dict(requested=len(rows), compared=valid, reference=reference, pairs=rows, aggregate=overall)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pair", nargs=2, action="append", required=True, type=Path,
                     metavar=("BASELINE_DIR", "CANDIDATE_DIR"),
                     help="Repeat for each pair of independent --matched-review runs")
    report = analyze(cli.parse_args(argv).pair)
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if report["aggregate"] is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
