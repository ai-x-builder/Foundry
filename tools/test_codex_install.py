"""Verify installation, discovery and explicit skill selection in a disposable profile."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from installed_checks import check_installed_handoffs, check_installed_review, verify_package_files

ROOT = Path(__file__).resolve().parents[1]
REVIEW_SKILLS = {f"review:review-{role}" for role in
                 ("workflow", "code", "seams", "tests", "errors", "docs", "ux")}
FEATURE_SKILLS = ("workflow", "product", "tech", "implement", "simplify", "verify")


def plugin(env, cwd, *args):
    result = subprocess.run(
        ["codex", "plugin", *args, "--json"], cwd=cwd, env=env, capture_output=True,
        text=True, timeout=60)
    if result.returncode:
        raise RuntimeError(f"codex plugin {args} failed: {result.stderr}")
    return json.loads(result.stdout)


def list_skills(env, cwd):
    # Keep stdin open until the server answers. No login, thread or model call.
    with subprocess.Popen(
        ["codex", "app-server", "--stdio"], cwd=cwd, env=env,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8",
    ) as server:
        def send(method, params, **fields):
            data = {"method": method, "params": params, **fields}
            print(json.dumps(data), file=server.stdin, flush=True)
            if "id" not in fields:
                return
            for line in server.stdout:
                msg = json.loads(line)
                if msg.get("id") == fields["id"]:
                    if "error" in msg:
                        raise RuntimeError(msg["error"])
                    return msg["result"]
            raise RuntimeError(f"Codex stopped before answering {method}")

        timer = threading.Timer(45, server.kill)
        timer.start()
        try:
            info = send("initialize", {"clientInfo": {"name": "foundry_check", "version": "1.0"}}, id=0)
            if Path(info["codexHome"]).resolve() != Path(env["CODEX_HOME"]):
                raise RuntimeError("Codex did not use the isolated profile")
            send("initialized", {})
            data = send("skills/list", {"cwds": [str(cwd)], "forceReload": True}, id=1)["data"][0]
            if data["errors"]:
                raise RuntimeError(data["errors"])
            return [s for s in data["skills"] if s.get("pluginId")]
        finally:
            timer.cancel()
            server.terminate()


def verify_loaded(env, tmp, market, expected):
    loaded = [s for s in list_skills(env, tmp) if s["pluginId"].endswith("@" + market)]
    actual = {s["name"]: (s["pluginId"], Path(s["path"]).resolve()) for s in loaded if s["enabled"]}
    if len(loaded) != len(expected) or actual != expected:
        raise RuntimeError(f"Skill registration mismatch: {set(expected.items()) ^ set(actual.items())}")
    print(f"Verified {len(loaded)} namespaced skills in the installed packages.")
    return loaded


def verify_invocations(env, cwd, skills):
    """Inspect the user skill blocks Codex sends to a local, model-free endpoint."""
    blocks = []

    class Probe(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            for message in request["input"]:
                if message.get("role") == "user":
                    for part in message["content"]:
                        text = part.get("text", "")
                        if text.startswith("<skill>"):
                            blocks.append(text)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(
                b'event: response.completed\n'
                b'data: {"type":"response.completed","response":'
                b'{"id":"probe","status":"completed","output":[]}}\n\n')

    with ThreadingHTTPServer(("127.0.0.1", 0), Probe) as server:
        url = f"http://127.0.0.1:{server.server_port}/v1"
        provider = ('model_providers.probe={name="Local test", '
                    f'base_url="{url}", wire_api="responses", request_max_retries=0, '
                    'stream_max_retries=0}')
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            for skill in skills:
                name = skill["name"]
                prompt = skill["interface"]["defaultPrompt"]
                path = Path(skill["path"])
                blocks.clear()
                result = subprocess.run(
                    ["codex", "exec", "--ephemeral", "--skip-git-repo-check",
                     "--sandbox", "read-only", "-c", 'model_provider="probe"',
                     "-c", provider, prompt],
                    cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                    text=True, timeout=45)
                if result.returncode:
                    raise RuntimeError(f"Could not invoke {name}: {result.stderr}")
                if (len(blocks) != 1 or f"<name>{name}</name>" not in blocks[0]
                        or f"<path>{path}</path>" not in blocks[0]
                        or path.read_text(encoding="utf-8").strip() not in blocks[0]):
                    raise RuntimeError(f"Missing, incorrect or truncated skill for ${name}")
                print(f"Verified full prompt for ${name}")
        finally:
            server.shutdown()
            worker.join()


def profile(tmp):
    home = tmp / "home"
    (home / ".codex").mkdir(parents=True)
    runtime = tmp / "tmp"
    runtime.mkdir()
    return {"PATH": os.environ["PATH"], "HOME": str(home), "CODEX_HOME": str(home / ".codex"),
            "LANG": "en_US.UTF-8", "TMPDIR": str(runtime), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull}


def check_foundry_only(tmp, market):
    """The router and its skill index must load without any destination plugins."""
    env = profile(tmp)
    plugin(env, tmp, "marketplace", "add", str(ROOT))
    plugin_id = f"foundry@{market}"
    package = Path(plugin(env, tmp, "add", plugin_id)["installedPath"]).resolve()
    if not package.is_relative_to(Path(env["HOME"])):
        raise RuntimeError(f"Foundry installation outside disposable profile: {package}")
    loaded = verify_loaded(env, tmp, market, {
        "foundry:foundry-route": (plugin_id, package / "skills/foundry-route/SKILL.md")
    })
    index = (package / "references/routes.md").resolve()
    if not index.is_relative_to(package) or not index.read_text(encoding="utf-8").strip():
        raise RuntimeError(f"Invalid installed Foundry index: {index}")
    verify_package_files(ROOT / "plugins/foundry", package)
    verify_invocations(env, tmp, loaded)


def check_bugfix_only(tmp, market):
    """Investigation and implementation must load without a Review installation."""
    env = profile(tmp)
    plugin(env, tmp, "marketplace", "add", str(ROOT))
    plugin_id = f"bugfix@{market}"
    package = Path(plugin(env, tmp, "add", plugin_id)["installedPath"]).resolve()
    if not package.is_relative_to(Path(env["HOME"])):
        raise RuntimeError(f"Bugfix installation outside disposable profile: {package}")
    loaded = verify_loaded(env, tmp, market, {
        f"bugfix:bugfix-{role}": (plugin_id, package / f"skills/bugfix-{role}/SKILL.md")
        for role in ("workflow", "investigate", "implement", "review")
    })
    verify_invocations(env, tmp, [s for s in loaded if s["name"] in
                                  ("bugfix:bugfix-investigate", "bugfix:bugfix-implement")])


def check_issue_only(tmp, market):
    """Verify the Issue prompts and their references with only Issue installed."""
    env = profile(tmp)
    plugin(env, tmp, "marketplace", "add", str(ROOT))
    plugin_id = f"issue@{market}"
    package = Path(plugin(env, tmp, "add", plugin_id)["installedPath"]).resolve()
    if not package.is_relative_to(Path(env["HOME"])):
        raise RuntimeError(f"Issue installation outside disposable profile: {package}")
    loaded = verify_loaded(env, tmp, market, {
        f"issue:{name}": (plugin_id, package / f"skills/{name}/SKILL.md")
        for name in ("issue-create", "issue-triage", "issue-review")
    })
    reports = ("bug-report", "feature-request", "investigation-request", "review-request")
    references = ["issue-contract.md", "issue-types.md"]
    for folder in ("reports", "templates"):
        references.extend(f"{folder}/{name}.md" for name in reports)
    for reference in references:
        path = (package / "references" / reference).resolve()
        if not path.is_relative_to(package) or not path.read_text(encoding="utf-8").strip():
            raise RuntimeError(f"Invalid installed Issue reference: {path}")
    verify_invocations(env, tmp, loaded)


def check_feature_only(tmp, market):
    """Resolve all Feature stages and their own resources without optional plugins."""
    env = profile(tmp)
    plugin(env, tmp, "marketplace", "add", str(ROOT))
    plugin_id = f"feature@{market}"
    package = Path(plugin(env, tmp, "add", plugin_id)["installedPath"]).resolve()
    if not package.is_relative_to(Path(env["HOME"])):
        raise RuntimeError(f"Feature installation outside disposable profile: {package}")
    loaded = verify_loaded(env, tmp, market, {
        f"feature:feature-{role}": (plugin_id, package / f"skills/feature-{role}/SKILL.md")
        for role in FEATURE_SKILLS
    })
    verify_invocations(env, tmp, loaded)
    subprocess.run([sys.executable, "-B", package / "scripts/checkpoint.py", "--help"],
                   cwd=tmp, env=env, check=True, stdout=subprocess.DEVNULL, timeout=15)


def check(tmp):
    env = profile(tmp)
    home = Path(env["HOME"])
    catalog = json.loads((ROOT / ".agents/plugins/marketplace.json").read_bytes())
    market = catalog["name"]
    check_foundry_only(tmp / "foundry-only", market)
    check_bugfix_only(tmp / "bugfix-only", market)
    check_issue_only(tmp / "issue-only", market)
    check_feature_only(tmp / "feature-only", market)
    registered = plugin(env, tmp, "marketplace", "add", str(ROOT))
    if registered["marketplaceName"] != market:
        raise RuntimeError(registered)
    available = plugin(env, tmp, "list", "-m", market, "--available")["available"]
    expected = {f"{item['name']}@{market}" for item in catalog["plugins"]}
    if {p["pluginId"] for p in available} != expected:
        raise RuntimeError(f"Unexpected catalog: {available}")
    skills = {}
    packages = {}
    # Verify Review on its own before installing the other plugins.
    for entry in sorted(catalog["plugins"], key=lambda item: item["name"] != "review"):
        name = entry["name"]
        plugin_id = f"{name}@{market}"
        package = ROOT / entry["source"]["path"]
        manifest = json.loads((package / "plugin.json").read_bytes())
        result = plugin(env, tmp, "add", plugin_id)
        installed = Path(result["installedPath"]).resolve()
        if not installed.is_relative_to(home) or result["version"] != manifest["version"]:
            raise RuntimeError(result)
        packages[name] = installed
        verify_package_files(package, installed)
        for p in (package / "skills").glob("*/SKILL.md"):
            skills[f"{name}:{p.parent.name}"] = (plugin_id, installed / p.relative_to(package))
        print("Installed", plugin_id, manifest["version"])
        if name == "review":
            # Resolve every default prompt before any other plugin can supply a skill.
            loaded = verify_loaded(env, tmp, market, skills)
            names = {skill["name"] for skill in loaded}
            if names != REVIEW_SKILLS:
                raise RuntimeError(f"Unexpected Review entry points: {names ^ REVIEW_SKILLS}")
            verify_invocations(env, tmp, loaded)
            check_installed_review(installed, env, tmp)
    enabled = plugin(env, tmp, "list", "-m", market)["installed"]
    if {item["pluginId"] for item in enabled if item["enabled"]} != expected:
        raise RuntimeError(f"Unexpected installed plugins: {enabled}")
    loaded = verify_loaded(env, tmp, market, skills)
    verify_invocations(env, tmp, [s for s in loaded if s["pluginId"] != f"review@{market}"])
    check_installed_handoffs(packages, env, tmp)


if __name__ == "__main__":
    if not shutil.which("codex"):
        raise SystemExit("codex CLI is required for this integration test")
    with tempfile.TemporaryDirectory(prefix="foundry-codex-") as tmp:
        check(Path(tmp).resolve())
