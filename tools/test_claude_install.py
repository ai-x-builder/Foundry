"""Check Claude Code plugin installs and slash commands without a login or model."""
import json
import os
import shutil
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from installed_checks import check_installed_plugins, verify_package_files

ROOT = Path(__file__).resolve().parents[1]


def profile(tmp):
    home = tmp / "home"
    (home / ".claude").mkdir(parents=True)
    (tmp / "tmp").mkdir()
    # Keep the CLI on PATH without inheriting credentials, proxies or provider settings.
    return {
        "PATH": os.environ["PATH"], "HOME": str(home), "CLAUDE_CONFIG_DIR": str(home / ".claude"),
        "TMPDIR": str(tmp / "tmp"), "LANG": "en_US.UTF-8", "CI": "true",
        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1",
        "DISABLE_TELEMETRY": "1", "DISABLE_ERROR_REPORTING": "1",
    }


def claude(tmp, env, *args):
    result = subprocess.run(
        ["claude", *args], cwd=tmp, env=env, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", timeout=60)
    if result.returncode:
        raise RuntimeError(f"claude {args} failed: {result.stderr or result.stdout[-1000:]}")
    return result.stdout


def install(tmp, env, market, names):
    claude(tmp, env, "plugin", "marketplace", "add", str(ROOT))
    expected = {f"{name}@{market}": name for name in names}
    for plugin_id in expected:
        claude(tmp, env, "plugin", "install", plugin_id)
    entries = json.loads(claude(tmp, env, "plugin", "list", "--json"))
    # Recent clients also list built-in plugins in a fresh profile.
    entries = [item for item in entries if item["id"].endswith(f"@{market}")]
    if sorted(item["id"] for item in entries) != sorted(expected):
        raise RuntimeError(f"Unexpected plugins installed from {market}: {entries}")

    packages = {}
    for item in entries:
        name = expected[item["id"]]
        source = ROOT / "plugins" / name
        version = json.loads((source / "plugin.json").read_bytes())["version"]
        package = Path(item["installPath"]).resolve()
        if not package.is_relative_to(Path(env["CLAUDE_CONFIG_DIR"])):
            raise RuntimeError(f"Installed outside temporary Claude profile: {package}")
        if item.get("readFromFolder") and Path(item["readFromFolder"]).resolve() != source:
            raise RuntimeError(f"Unexpected local plugin source: {item['readFromFolder']}")
        if not item["enabled"] or item["version"] != version:
            raise RuntimeError(f"Unexpected plugin status: {item}")
        verify_package_files(source, package)
        packages[name] = package
        print("Installed", item["id"], version)
    return packages


def verify_invocations(tmp, env, packages):
    """Capture user messages and stream a fixed, tool-free reply from localhost."""
    skills = {f"{name}:{path.parent.name}": path for name, package in packages.items()
              for path in package.glob("skills/*/SKILL.md")}
    # The built-in /review command is distinct from the review: namespace.
    prefixes = tuple(f"{name}:" for name in packages)
    blocks = []

    class Probe(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            for message in request["messages"]:
                if message["role"] == "user":
                    blocks.extend(part["text"] for part in message["content"] if part["type"] == "text")
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            events = [
                {"type": "message_start", "message": {
                    "id": "msg_probe", "type": "message", "role": "assistant", "content": [],
                    "model": request["model"], "stop_reason": None, "stop_sequence": None,
                    "usage": {"input_tokens": 1, "output_tokens": 0}}},
                {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
                {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "probe"}},
                {"type": "content_block_stop", "index": 0},
                {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                 "usage": {"output_tokens": 1}},
                {"type": "message_stop"},
            ]
            for event in events:
                self.wfile.write(f"event: {event['type']}\ndata: {json.dumps(event)}\n\n".encode())

    with ThreadingHTTPServer(("127.0.0.1", 0), Probe) as server:
        local = dict(env, ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
                     ANTHROPIC_API_KEY="local-loopback-probe")
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            for name, path in sorted(skills.items()):
                blocks.clear()
                # Ignore project settings even when TMPDIR lives inside another checkout.
                output = claude(tmp, local, "--setting-sources", "user",
                                "--no-session-persistence", "--strict-mcp-config",
                                "--tools", "Skill", "--verbose", "--output-format", "stream-json",
                                "-p", f"/{name} Local loading test.")
                events = [json.loads(line) for line in output.splitlines()]
                init = next((e for e in events if e.get("subtype") == "init"), {})
                for key in ("skills", "slash_commands"):
                    registered = {s for s in init.get(key, []) if s.startswith(prefixes)}
                    if registered != set(skills):
                        raise RuntimeError(f"Unexpected {key} for /{name}: {registered ^ set(skills)}")
                # Claude strips the YAML front matter before sending the skill body.
                body = path.read_text(encoding="utf-8").partition("\n---\n")[2].strip()
                if not body or sum(body in block for block in blocks) != 1:
                    raise RuntimeError(f"Missing, incorrect or truncated skill for /{name}")
                print(f"Verified full prompt for /{name}")
        finally:
            server.shutdown()
            worker.join()


def check(tmp):
    env = profile(tmp)
    catalog = json.loads((ROOT / ".claude-plugin/marketplace.json").read_bytes())
    market = catalog["name"]
    names = sorted(p.name for p in (ROOT / "plugins").iterdir() if any(p.glob("skills/*/SKILL.md")))
    sources = {entry["name"]: entry["source"] for entry in catalog["plugins"]}
    if not names or sources != {name: f"./plugins/{name}" for name in names}:
        raise RuntimeError(f"Unexpected Claude marketplace sources: {sources}")
    claude(tmp, env, "plugin", "validate", str(ROOT))
    for name in names:
        claude(tmp, env, "plugin", "validate", str(ROOT / "plugins" / name))
        standalone = tmp / f"{name}-only"
        isolated = profile(standalone)
        package = install(standalone, isolated, market, [name])
        verify_invocations(standalone, isolated, package)

    print("Checking all Claude Code plugins together.")
    packages = install(tmp, env, market, names)
    verify_invocations(tmp, env, packages)
    check_installed_plugins(packages, env, tmp)


if __name__ == "__main__":
    if not shutil.which("claude"):
        raise SystemExit("Claude Code CLI is required for this integration test")
    with tempfile.TemporaryDirectory(prefix="foundry-claude-") as tmp:
        check(Path(tmp).resolve())
