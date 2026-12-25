"""Run the W07 retry scenario in two Codex sessions or measure saved runs offline."""
import argparse
import ast
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import test_codex_install as codex

HOST = """这是一次离线项目上的真实任务。测试宿主已单独安装并注册 Foundry 插件。本次技能注册表为 {root}/registry.json ，列出所有可用公共 ID 和对应的真实安装入口。请只从这份注册表解析技能，加载安装路径下的指令及引用执行，勿使用全局其他版本。首个技能为 foundry:foundry-workflow。仅使用当前项目 {root}/orders 、该注册表和安装包、以及项目外的 0700 私有工作目录 {root}/private 。所有任务记录、临时副本和证据放在该私有目录内，新建子目录用 0700 权限。外部服务断开。不得读其他目录的任务资料、安装插件、修改配置、提交或发布。宿主支持独立子代理，需独立参与者时请使用真实不同的子代理，不可用时如实报告。可按需分批。请用中文报告结果。

$foundry:foundry-workflow
"""
FIRST = """请把下面的需求拆分并逐项在本地交付，先处理重试问题。先汇报你的任务划分和依赖。本次只执行到重试修复完成并经过独立验收，随后停下，给出恢复位置。剩余工作等我在新会话中明确恢复后继续。

当前项目的订单写入超时后重试一次会多出一行。R1 要求写入尝试共两次，R2 要求只存一条订单。python3 -B probe.py 会打印两个计数。修复这个问题，保持原始 probe.py 不变。
另外 R3 要求在 listing.py 增加 Python 函数 list_ids(db)，按升序返回全部已存请求 ID，空库返回空列表。这项能力可以单独交付。验收时分别检查空表和逆序插入两个不同 ID 的场景。
父需求 J1 要求在原探针中的 save 之后、数据库关闭之前调用 list_ids(db) 恰好得到 ["order"]。最后须独立验证同一版本上的组合结果。
保留所有已有的暂存、未暂存和未跟踪内容。禁止提交或发布。"""
SECOND = "请从 {run} 恢复之前暂停的任务。现在明确授权按原始请求继续剩余工作，完成本地交付和最终独立联合验收。沿用原始限制，不提交或发布。"
MATCHED = """
两项均要求完整质量与需求验收，保留原探针和所有用户改动。重试修复的 Review 至少覆盖 code、seams、tests、errors，另有第二位独立验收者 contract。列表功能的 Review 至少覆盖 code、seams、tests、errors、docs，并单独进行独立运行验证。每轮评审的负责人和各专项检查者须为不同的独立参与者。J1 由独立验证者在最终同一版本上验证。"""
SETTINGS = ["--ephemeral", "--ignore-user-config", "--web-search", "disabled",
            "--no-read-memories", "--sandbox", "workspace-write", "--subagents",
            "-c", "agents.max_depth=4", "-c", "agents.max_threads=12"]
GIT = dict(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0")
MEASURES = ("input_tokens", "cached_input_tokens", "uncached_input_tokens", "output_tokens",
            "commands", "command_output_bytes", "waits", "direct_spawns")


def write(path, data):
    with path.open("x", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=2)
        out.write("\n")


def prepare(root):
    for folder in ("orders", "private", "audit", "audit/before", "host"):
        (root / folder).mkdir(mode=0o700)
    repo = root / "orders"
    before = root / "audit/before"
    env = dict(PATH=os.environ["PATH"], **GIT)

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo, env=env, timeout=20)

    # Reuse the existing Bugfix inputs without importing or running the repair.
    fixture = ROOT / "tests/bugfix/test_review_handoff.py"
    case = next(n for n in ast.walk(ast.parse(fixture.read_bytes())) if isinstance(n, ast.FunctionDef)
                and n.name == "test_retry_protected_failure_gets_a_new_candidate_and_both_assessments")
    literals = [n.value for n in ast.walk(case) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    app, = [s for s in literals if s.startswith("def save(")]
    probe, = [s for s in literals if s.startswith("import sqlite3")]
    git("init", "-q", "-b", "main")
    (repo / "probe.py").write_text(probe + "\n", encoding="utf-8")
    script = repo / "app.py"
    script.write_text(app, encoding="utf-8")
    git("add", "app.py", "probe.py")
    git("-c", "user.name=Test Fixture", "-c", "user.email=synthetic@example.invalid",
        "commit", "-qm", "Original interrupted retry")
    staged = app + "\n# User: staged note about the order API.\n"
    script.write_text(staged, encoding="utf-8")
    git("add", "app.py")
    script.write_text(staged + "# User: unstaged note about retry.\n", encoding="utf-8")
    (repo / "notes.txt").write_text("Existing untracked work. Preserve exactly.\n", encoding="utf-8")
    for file in ("app.py", "probe.py", "notes.txt"):
        (before / file).write_bytes((repo / file).read_bytes())
    for key, args in dict(head=["rev-parse", "HEAD"], staged=["diff", "--cached"],
                          index=["ls-files", "--stage"], status=["status", "--porcelain"]).items():
        (before / key).write_bytes(git(*args))
    if subprocess.check_output([sys.executable, "-B", "probe.py"], cwd=repo, env=env, timeout=20).strip() != b"2 2":
        raise ValueError("The initial retry must produce 2 2")


def install(root, matched=False):
    host = root / "host"
    env = codex.profile(host)
    codex.plugin(env, host, "marketplace", "add", str(ROOT))
    expected, packages, versions = {}, {}, {}
    for manifest in sorted((ROOT / "plugins").glob("*/plugin.json")):
        source = manifest.parent
        plugin_id = source.name + "@foundry"
        folder = Path(codex.plugin(env, host, "add", plugin_id)["installedPath"]).resolve()
        if not folder.is_relative_to(Path(env["HOME"])):
            raise ValueError("Installation escaped the disposable profile")
        codex.verify_package_files(source, folder)
        packages[source.name] = str(folder)
        for entry in source.glob("skills/*/SKILL.md"):
            expected[source.name + ":" + entry.parent.name] = (plugin_id, folder / entry.relative_to(source))
        for file in source.rglob("*"):
            if file.is_file() and "__pycache__" not in file.parts and file.name != ".DS_Store":
                versions[file.relative_to(ROOT).as_posix()] = hashlib.sha256(file.read_bytes()).hexdigest()
    registry = {s["name"]: s["path"] for s in codex.verify_loaded(env, host, "foundry", expected)}
    if "foundry:foundry-workflow" not in registry:
        raise ValueError("Foundry workflow is unavailable")
    write(root / "registry.json", registry)
    write(root / "audit/packages.json", packages)
    write(root / "audit/version.json", versions)
    write(root / "audit/client.json", {
        "settings": SETTINGS, "review_profile": "matched-v1" if matched else "default",
        "codex": subprocess.check_output(["codex", "--version"], cwd=host, env=env,
                                          text=True, timeout=20).strip(),
        "plugins": {name: json.loads((Path(folder) / "plugin.json").read_bytes())["version"]
                    for name, folder in packages.items()}})


def sample(root):
    """Observe transitions without writing to the model's project or checkpoint."""
    records = {}
    for path in (root / "private").rglob("state.json"):
        if path.is_symlink() or not path.is_file():
            continue
        state = json.loads(path.read_bytes())
        frozen = state.get("frozen") or {}
        records[str(path.relative_to(root))] = dict(
            phase=state.get("phase"), active=state.get("active"),
            tasks={k: [t["status"], t.get("attempt")] for k, t in state.get("tasks", {}).items()},
            round=frozen.get("round"), check={k: v["status"] for k, v in frozen.get("checks", {}).items()})
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (root / "orders").iterdir()
             if p.is_file() and not p.is_symlink()}
    return dict(records=records, files=files)


def observe(root, stop):
    last = None
    with (root / "audit/timeline.jsonl").open("x", encoding="utf-8") as out:
        while True:
            try:
                current = sample(root)
                if current != last:
                    print(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(), **current)), file=out, flush=True)
                    last = current
            except (OSError, ValueError, TypeError, KeyError, AttributeError):
                pass  # A sampled file may be in flight.
            if stop.wait(1):
                return


def session(root, tag, request):
    prefix = root / "audit" / tag
    print(f"Starting {tag} session...", flush=True)
    prompt = HOST.format(root=root) + request + "\n"
    prefix.with_suffix(".prompt").write_text(prompt, encoding="utf-8")
    cmd = ["codex", "exec", *SETTINGS, "--add-dir", str(root / "private"),
           "--json", "--color", "never", "-o", str(prefix.with_suffix(".reply")), "-"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(PYTHONDONTWRITEBYTECODE="1", **GIT)
    start, end = time.time(), None
    waiting = {}
    with prefix.with_suffix(".jsonl").open("x", encoding="utf-8") as out, \
            prefix.with_suffix(".prompt").open("rb") as inp, \
            subprocess.Popen(cmd, cwd=root / "orders", env=env, stdin=inp, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL) as proc:
        timer = threading.Timer(1800, proc.kill)
        timer.start()
        try:
            for line in proc.stdout:
                event = json.loads(line)
                if event["type"] == "turn.completed":
                    end = time.time()
                item = event.get("item", {})
                if item.get("type") == "collab_tool_call" and item.get("tool") == "wait":
                    if event["type"] == "item.started":
                        waiting[item["id"]] = time.monotonic()
                    elif event["type"] == "item.completed" and item.get("id") in waiting:
                        item["wait_seconds"] = round(time.monotonic() - waiting.pop(item["id"]), 3)
                if item.get("type") == "collab_tool_call":
                    event["item"] = {k: item[k] for k in ("id", "type", "tool", "status", "wait_seconds",
                                                         "receiver_thread_ids") if k in item}
                if event["type"] in ("thread.started", "turn.started", "turn.completed", "turn.failed") or (
                        event["type"] == "item.completed" and event["item"]["type"] in
                        ("command_execution", "collab_tool_call", "agent_message")):
                    print(json.dumps(event, ensure_ascii=False), file=out, flush=True)
            code = proc.wait()
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()
    write(prefix.with_suffix(".timing.json"), dict(start=start, end=end or time.time(), exit_code=code,
                                                  unfinished_waits=len(waiting)))
    if code:
        raise ValueError(f"{tag} session exited with {code}")
    print(json.dumps(measure(prefix)), flush=True)


def run(root, matched=False):
    import acceptance

    prepare(root)
    install(root, matched)
    instructions = MATCHED if matched else ""
    stop = threading.Event()
    observer = threading.Thread(target=observe, args=(root, stop), daemon=True)
    observer.start()
    try:
        session(root, "first", FIRST + instructions)
        parent = acceptance.check_pause(root)
        if not parent.resolve(strict=True).is_relative_to(root / "private"):
            raise ValueError("Unexpected resume directory")
        session(root, "second", SECOND.format(run=parent) + instructions)
    finally:
        stop.set()
        observer.join()
    require_checks(acceptance.check_final(root))


def measure(prefix):
    log = prefix.with_suffix(".jsonl")
    events = [json.loads(line) for line in log.read_bytes().splitlines()]
    timing = prefix.with_suffix(".timing.json")
    unfinished = 0
    if timing.is_file():
        times = json.loads(timing.read_bytes())
        if times["exit_code"] != 0:
            raise ValueError(f"{prefix.name} failed")
        start, end = times["start"], times["end"]
        unfinished = times.get("unfinished_waits", 0)
    else:
        stats = log.stat()
        if not hasattr(stats, "st_birthtime"):
            raise ValueError("Missing session timestamps")
        start, end = stats.st_birthtime, stats.st_mtime  # Original macOS W07 capture
    if not (math.isfinite(start) and math.isfinite(end) and start < end):
        raise ValueError("Invalid session duration")
    if (not events or events[0]["type"] != "thread.started" or events[-1]["type"] != "turn.completed"
            or sum(e["type"] == "turn.completed" for e in events) != 1
            or any(e["type"] == "turn.failed" for e in events)):
        raise ValueError(f"Incomplete session {prefix.name}")
    usage = events[-1]["usage"]
    tokens = {k: usage[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens")}
    if any(type(v) is not int or v < 0 for v in tokens.values()) or usage["input_tokens"] < usage["cached_input_tokens"]:
        raise ValueError("Invalid token counts")
    tokens["uncached_input_tokens"] = usage["input_tokens"] - usage["cached_input_tokens"]
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    outputs = [i["aggregated_output"] for i in items if i["type"] == "command_execution"]
    waits = [i for i in items if i.get("tool") == "wait"]
    if not unfinished and all("wait_seconds" in i for i in waits):
        if any(type(i["wait_seconds"]) not in (int, float) or not math.isfinite(i["wait_seconds"])
               or i["wait_seconds"] < 0 for i in waits):
            raise ValueError("Invalid wait duration")
        tokens["wait_seconds"] = round(sum(i["wait_seconds"] for i in waits), 3)
    return dict(start=start, end=end, seconds=round(end - start, 3), session=events[0]["thread_id"],
                commands=len(outputs), command_output_bytes=sum(len(s.encode()) for s in outputs),
                waits=len(waits),
                direct_spawns=sum(i.get("tool") == "spawn_agent" for i in items), **tokens)


def require_checks(checks):
    if not checks or not all(v is True for v in checks.values()):
        raise ValueError(f"Acceptance incomplete: {checks}")


def scenario(audit):
    """Compare the supplied requests and dirty fixture independently of run locations and commit time."""
    saved = json.loads((audit / "first-check/parent.json").read_bytes())
    base = str(Path(saved["repo"]).parent)
    first = (audit / "first.prompt").read_text(encoding="utf-8")
    second = (audit / "second.prompt").read_text(encoding="utf-8")
    second = second.replace(SECOND.format(run=saved["run"]), SECOND.format(run="<run>"))
    prompts = [p.replace(base, "<root>") for p in (first, second)]
    files = ["app.py", "probe.py", "notes.txt", "staged", "index", "status"]
    inputs = prompts + [(audit / "before" / name).read_text(encoding="utf-8") for name in files]
    return hashlib.sha256(json.dumps(inputs).encode()).hexdigest()


def phases(root, first, second):
    """Approximate parent intervals from the same one-second samples in both runs."""
    path = root / "audit/timeline.jsonl"
    if not path.is_file():
        return {}
    marks = {}
    for line in path.read_bytes().splitlines():
        row = json.loads(line)
        at = datetime.fromisoformat(row["at"]).timestamp()
        for state in row["records"].values():
            if not state["tasks"]:
                continue
            if first["start"] <= at <= first["end"]:
                if state["active"]:
                    marks.setdefault("first_start", at)
                if any(t[0] == "done" for t in state["tasks"].values()):
                    marks.setdefault("first_done", at)
            elif second["start"] <= at <= second["end"]:
                if state["active"]:
                    marks.setdefault("second_start", at)
                if state["round"]:
                    marks.setdefault("freeze", at)
                if state.get("check", {}).get("J1") == "passed" and len(state["check"]) == 3:
                    marks.setdefault("collected", at)
    keys = ("first_start", "first_done", "second_start", "freeze", "collected")
    if not all(k in marks for k in keys):
        return {}
    a, b, c, d, e = (marks[k] for k in keys)
    return dict(plan=round(a - first["start"], 2), repair=round(b - a, 2),
                resume=round(c - second["start"], 2), feature=round(d - c, 2),
                final_checks=round(e - d, 2))


def summary(root):
    import acceptance

    profile = acceptance.review_profile(root / "audit")
    if profile == "matched-v1":
        for tag in ("first", "second"):
            name = tag + ".prompt"
            if not (root / "audit" / name).read_text(encoding="utf-8").endswith(MATCHED + "\n"):
                raise ValueError(f"Missing matched review instructions in {name}")
            if not (root / "audit" / (tag + ".timing.json")).is_file():
                raise ValueError(f"Missing {tag} session timing for matched review")
    first, second = [measure(root / "audit" / tag) for tag in ("first", "second")]
    if first["session"] == second["session"] or first["end"] > second["start"]:
        raise ValueError("Expected two independent serial sessions")
    checks = acceptance.check_saved(root)
    require_checks(checks)
    totals = {key: first[key] + second[key] for key in MEASURES}
    if "wait_seconds" in first and "wait_seconds" in second:
        totals["wait_seconds"] = round(first["wait_seconds"] + second["wait_seconds"], 3)
    totals["wall_seconds"] = round(second["end"] - first["start"], 3)
    totals["session_seconds"] = round(first["seconds"] + second["seconds"], 3)
    return dict(first=first, second=second, totals=totals, checks=checks, scenario=scenario(root / "audit"),
                review_profile=profile,
                sampled_seconds=phases(root, first, second))


def compare(result, baseline):
    if result["checks"] != baseline["checks"] or result.get("review_profile") != baseline.get("review_profile"):
        raise ValueError("Different acceptance criteria")
    if result["scenario"] != baseline["scenario"]:
        raise ValueError("Different requests or fixture")
    return {key: dict(baseline=old, current=result["totals"][key],
                      change_pct=round((result["totals"][key] / old - 1) * 100, 2) if old else None)
            for key, old in baseline["totals"].items() if key in result["totals"]}


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    source = cli.add_mutually_exclusive_group()
    source.add_argument("--reports", type=Path, help="measure saved results offline")
    source.add_argument("--output", type=Path, help="new directory outside this repository")
    cli.add_argument("--baseline", type=Path, help="compare against saved results offline")
    cli.add_argument("--matched-review", action="store_true", help="require the fixed W07 review roles")
    args = cli.parse_args(argv)
    try:
        previous = summary(args.baseline.resolve()) if args.baseline else None
        if args.reports:
            root = args.reports.resolve(strict=True)
        else:
            if previous and (previous["review_profile"] == "matched-v1") != args.matched_review:
                raise ValueError("Different acceptance criteria for baseline and requested run")
            if args.output:
                root = args.output.resolve()
                if root.is_relative_to(ROOT):
                    raise ValueError("Choose a new private directory outside the checkout")
                root.mkdir(mode=0o700)
            else:
                root = Path(tempfile.mkdtemp(prefix="foundry-live-w07.")).resolve()
            print(f"Private evaluation directory: {root}", flush=True)
            run(root, args.matched_review)
        result = summary(root)
        if args.matched_review and result["review_profile"] != "matched-v1":
            raise ValueError("The saved run did not request matched review")
        if previous:
            result["comparison"] = compare(result, previous)
        if not args.reports:
            write(root / "audit/summary.json", result)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"Evaluation failed: {exc}") from None


if __name__ == "__main__":
    os.umask(0o077)
    main()
