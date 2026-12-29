"""Preview, seal or verify a local review. Only an intact receipt certifies the report."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from review_policy import RECEIPT_ROLES, assignments, workflow
from evidence import (
    ReviewInputs,
    bound_lenses,
    check_receipt,
    content_hash,
    digest,
    evaluate,
    implementers,
    lens_receipt,
    normalized_hash,
    read_object,
    report_text,
    text,
)
from scope import check_scope, sealed_review


def validate_live(inputs):
    if inputs.scope.get("origin") == "review-workflow":
        check_scope(inputs.directory, inputs.scope, inputs.object("changeset.json"))


def settle(directory, prepare=False):
    inputs = ReviewInputs(directory)
    validate_live(inputs)
    # Reproduce a collected decision exactly, including today's voter exclusions.
    # The caller may have registered the verifier before or after the ballot.
    if not prepare and inputs.scope.get("origin") != "review-workflow":
        receipt = directory / "verdict.json"
        if not receipt.is_symlink() and receipt.is_file():
            recorded = read_object(receipt)
            # Canonical JSON preserves vote types while ignoring object key order.
            # Python dictionary equality alone accepts True as 1 and False as 0.
            recorded_hash = digest(recorded)
            legacy = inputs.scope.get("ballot_version") == 3 and "ballot_version" not in recorded
            replay = evaluate(inputs, archived_v3=legacy, replay=True)
            if digest(replay) == recorded_hash:
                return replay
            if bound_lenses(inputs.scope) and not legacy:
                replay = evaluate(inputs, late_verifier=True, replay=True)
                if digest(replay) == recorded_hash:
                    return replay
    return evaluate(inputs, prepare)


def finding_text(item, *, legacy=False):
    if legacy or item["id"].startswith("contract/"):
        return f"{item['id']} · {item['action']} · {', '.join(item['sources'])} · {item['evidence']}"
    labels = [item["id"]]
    if "disposition" not in item:
        labels.append(item["action"])
    header = " · ".join([*labels, ", ".join(item["sources"])])
    lines = [f"{header} · {item['category']} · {item['claim']}",
             f"  - 位置 · {', '.join(item['locations'])}",
             f"  - 影响 · {item['impact']}", f"  - 证据 · {item['evidence']}"]
    for key, label in (("simplification", "简化方案"), ("preservation", "行为保持证据"),
                       ("regression", "回归场景"), ("assertion", "有效断言")):
        if key in item:
            lines.append(f"  - {label} · {item[key]}")
    if "causal_class" in item:
        group = item["causal_class"]
        lines.append(f"  - 共同约束 · {group['invariant']} · 成因 · {group['mechanism']}")
        lines.append(f"  - 排查方法 · {group['method']}")
        for key, label in (("affected", "受影响"), ("clean", "已检查正常"), ("remaining", "未检查")):
            lines.append(f"  - {label} · {', '.join(group[key]) or '无'}")
    return "\n".join(lines)


def render(scope, changes, report, result):
    target = changes["target"]
    lines = [f"# 本地审查 · 第 {scope['round']} 轮", "",
             f"**{result['verdict']}** · {target['mode']} · {len(changes['files'])} 个文件",
             f"候选 `{scope['candidate']}` · 验收 `{scope['acceptance_id']}`", "",
             "## 范围与证据", "", scope["reason"]]
    if "head" in target:
        lines.append(f"- 基线 `{target['base'] or '空树'}` · 审查提交 `{target['head']}`")
    if "previous" in scope:
        lines.append(f"- 复审变化 {len(changes['delta'])} 个路径，详见 [差异清单](changeset.json)。")
    else:
        lines.append("- [范围与版本](scope.json) · [差异清单](changeset.json)")
    lines.append("- 已登记实施者 · " + ("、".join(scope["implementers"]) or "未提供，无法核对未登记身份"))
    lines.append("- 汇总者 · " + report["synthesizer"])
    if workflow(scope):
        if result["acceptance_only"]:
            lines.append("- 仅验收指定要求，未进行领域质量审查。")
        if "acceptance_outcome" in result:
            outcome = result["acceptance_outcome"]
            lines.append(f"- 工作流逐项验收 · {outcome['status']}" +
                         (f" · {outcome['reason']}" if "reason" in outcome else ""))
            if result["independent_acceptance"]:
                lines.append("- 本轮另需独立验收复核。")
    for lens in assignments(scope):
        if lens in result["missing_lenses"]:
            if "lens_outcomes" in result:
                row = result["lens_outcomes"][lens]
                lines.append(f"- {lens} · {row['status']} · {row['reason']}")
        else:
            lines.append(f"- [{lens}]({lens}.md) · {report['reviewers'][lens]}")
            if "lens_outcomes" in result:
                lines[-1] += " · completed"
    if result.get("risk_coverage"):
        lines.extend(["", "## 高风险检查", ""])
        for risk, check in result["risk_coverage"].items():
            lines.append(f"- {risk} · {check['lens']} · {check['status']}")
            if check["status"] == "checked":
                lines.append(f"  - 约束 · {check['invariant']} · 验证方法 · {check['probe']}")
                for trace in check.get("traces", []):
                    lines.extend([
                        f"  - 调用链 · {trace['call_chain']}",
                        f"    - 执行与等待 · {trace['executor']} · 最终参数 · {trace['parameters']}",
                        f"    - 慢路径 · {trace['slow_path']} · 频率 · {trace['frequency']}",
                        f"    - 回退 · {trace['fallback']} · 反例 · {trace['counterexample']}",
                    ])
            lines.append(f"  - 证据 · {check['evidence']}")
    lines += ["", "## 原始要求", ""]
    if not scope["requirements"]:
        lines.append("仅审查指定变更，未进行需求验收。")
    left = {item["id"]: item for item in result.get("contract_left", [])}
    if left:
        lines.append("- 未结要求 · " + "、".join(left))
    for key in scope["requirements"]:
        row = left.get(key) or report["coverage"].get(key, {"status": "unverified", "evidence": "缺少覆盖记录"})
        lines.append(f"- {key} · {row['status']} · {row['evidence']}")
        if row["status"] == "deferred":
            lines.append(f"  - 延期依据 · {row['authorization']}")
            if "owner" in row:
                lines.append(f"  - 后续负责人 · {row['owner']}")
    ballots = []
    for key, decisions in result["challenges"].items():
        support = sum(vote["real"] and vote["belongs"] for vote in decisions)
        ballots.append(f"{key} · 支持 {support} · 反对 {len(decisions) - support} · 缺票 {3 - len(decisions)}")
        for vote in decisions:
            outcome = "支持" if vote["real"] and vote["belongs"] else "反对"
            ballots.append(f"{vote['reviewer']} · {outcome} · {vote['reason']}")
    notes, discoveries = result["notes"], result["discoveries"]
    if "findings" in result:
        notes = [finding_text(f) for f in result["findings"] if f["disposition"] == "note"]
        discoveries = [finding_text(f) for f in result["findings"] if f["disposition"] == "discovery"]
    sections = [
        ("阻塞项", [finding_text(p, legacy="review_schema" not in scope) for p in result["open"]]),
        ("待补证", result["gaps"]),
        ("旧项复验", [f"{key} · {value}" for key, value in result["resolved"].items()]),
        ("三方复核", ballots + [f"{p['id']} · {p['disposition']} · {p['against']} 票反对"
                  for p in result["demoted"]] + result["warnings"]),
        ("非阻塞建议", notes),
        ("范围外发现", discoveries),
        ("已证伪", [finding_text(f) for f in result.get("findings", []) if f["disposition"] == "disproved"]),
    ]
    for title, records in sections:
        if records:
            lines.extend(["", f"## {title}", ""] + [f"- {record}" for record in records])
    return "\n".join(lines) + "\n"


def encoded(record):
    return (json.dumps(record, allow_nan=False, indent=2) + "\n").encode("utf-8")


def write_once(path, data):
    """Publish a complete file without replacing an existing user-owned path."""
    if path.exists():
        if path.is_symlink() or path.read_bytes() != data:
            raise ValueError(f"refusing to replace {path.name}; preserve it before retrying")
        return None
    fd, staging = tempfile.mkstemp(prefix=".review-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
            owned = os.fstat(output.fileno())
        os.link(staging, path)
        return owned
    finally:
        Path(staging).unlink(missing_ok=True)


def submit(directory, lens, by, candidate, acceptance_id):
    """The specialist supplies their assigned identifiers, not the coordinator's inferred ones."""
    inputs = ReviewInputs(directory)
    scope = inputs.scope
    validate_live(inputs)
    if not bound_lenses(scope) or lens not in assignments(scope):
        raise ValueError("obtain a current review scope that selects this lens")
    if (directory / "verdict.json").exists():
        raise ValueError("review already collected; use a new round")
    check_receipt(scope, {"candidate": candidate, "acceptance_id": acceptance_id}, "assignment")
    reviewer = text(by, "reviewer")
    if reviewer in implementers(scope):
        raise ValueError("an implementer cannot submit an independent review")
    name = f"{lens}.md"
    body = inputs.files.get(name)
    if not body or not report_text(body):
        raise ValueError(f"missing or empty {name}")
    if normalized_hash(body) in scope.get("prior_lens_hashes", []):
        raise ValueError(f"{name} needs a fresh review")
    record = lens_receipt(scope, lens, reviewer, body)
    if (directory / name).read_bytes() != body:
        raise ValueError("expert report changed during submission")
    write_once(directory / f"{lens}.json", encoded(record))
    return record


def verify_seal(directory):
    """Require a complete seal, replay its evidence, then check current project and sources."""
    inputs = ReviewInputs(directory)
    if inputs.scope.get("origin") != "review-workflow":
        raise ValueError("the calling workflow verifies its own receipts")
    record = sealed_review(directory)
    validate_live(inputs)
    inputs.recheck()
    return record


@contextmanager
def publisher(directory):
    """One attempt owns publication and rollback until its final validation."""
    if os.name == "nt":
        import msvcrt
        with (directory / ".publish.lock").open("a+b") as lock:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            yield
        return
    import fcntl
    fd = os.open(directory, os.O_RDONLY)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("another finalization is active; verify after it completes") from error
        yield
    finally:
        os.close(fd)


def finalize(directory, result=None):
    with publisher(directory):
        return publish(directory, result)


def publish(directory, result):
    inputs = ReviewInputs(directory)
    scope = inputs.scope
    if scope.get("origin") != "review-workflow":
        raise ValueError("the calling workflow owns this scope; return evidence to its coordinator")
    if (directory / "verdict.json").exists():
        return verify_seal(directory)
    if not bound_lenses(scope):
        raise ValueError("create a new review scope to submit expert receipts before sealing")
    validate_live(inputs)
    decision = evaluate(inputs)
    if result is not None and digest(result) != digest(decision):
        raise ValueError("evidence changed during settlement")
    body = render(scope, inputs.object("changeset.json"), inputs.object("findings.json"), decision)
    markdown = body.encode("utf-8")
    decision["artifacts"] = {**inputs.hashes, "review.md": content_hash(markdown)}
    decision["sealed"] = True
    decision["receipt_hash"] = digest(decision)
    # No publication until all inputs, both encodings, and all digests are known.
    files = (("review.md", markdown), ("verdict.json", encoded(decision)))
    created = []
    try:
        inputs.recheck()
        for name, data in files:
            path = directory / name
            owned = write_once(path, data)
            if owned:
                created.append((path, data, owned))
            inputs.recheck()
            if (directory / "review.md").read_bytes() != markdown:
                raise ValueError("report changed during publication")
            validate_live(inputs)
        if digest(sealed_review(directory)) != digest(decision):
            raise ValueError("published receipt differs from the decision")
        return decision
    except BaseException:
        # Roll back only files created by this attempt and still byte-for-byte ours.
        for path, data, owned in reversed(created):
            if path.is_file() and os.path.samestat(path.lstat(), owned) and path.read_bytes() == data:
                path.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit", choices=RECEIPT_ROLES, help="bind a reviewer's report to its assignment")
    mode.add_argument("--ballot", action="store_true", help="prepare a ballot after synthesis")
    mode.add_argument("--preview", action="store_true", help="compute a draft without certifying a seal")
    mode.add_argument("--finalize", action="store_true", help="publish the report and commit receipt")
    mode.add_argument("--verify", action="store_true", help="require a complete, current sealed review")
    parser.add_argument("--by")
    parser.add_argument("--candidate")
    parser.add_argument("--acceptance-id")
    args = parser.parse_args()
    directory = args.directory.resolve()
    try:
        if not args.submit and any(value is not None for value in (args.by, args.candidate, args.acceptance_id)):
            raise ValueError("assignment arguments are only accepted with --submit")
        if args.submit:
            result = submit(directory, args.submit, args.by, args.candidate, args.acceptance_id)
        elif args.finalize:
            result = finalize(directory)
        elif args.verify:
            result = verify_seal(directory)
        elif args.ballot:
            result = settle(directory, True)
        else:
            inputs = ReviewInputs(directory)
            standalone = inputs.scope.get("origin") == "review-workflow"
            if standalone and not args.preview and any((directory / name).exists()
                                                       for name in ("review.md", "verdict.json")):
                result = verify_seal(directory)
            else:
                validate_live(inputs)
                result = evaluate(inputs)
                if standalone:
                    result["sealed"] = False
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Cannot settle review: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
