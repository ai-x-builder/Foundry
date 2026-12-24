"""Validate and install local plugins with Antigravity CLI without a login or model."""
import json
import os
import shutil
import ssl
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from installed_checks import check_installed_plugins, verify_package_files
from sync_antigravity import build_marketplace, catalog

ROOT = Path(__file__).resolve().parents[1]


def profile(tmp):
    home = tmp / "home"
    home.mkdir(parents=True)
    (tmp / "tmp").mkdir()
    return {
        "PATH": os.environ["PATH"], "HOME": str(home), "TMPDIR": str(tmp / "tmp"),
        "LANG": "en_US.UTF-8", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
    }


def plugin(tmp, env, *args):
    result = subprocess.run(
        ["agy", "plugin", *args], cwd=tmp, env=env, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", timeout=60)
    if result.returncode:
        raise RuntimeError(f"agy plugin {args} failed: {result.stderr}{result.stdout}")
    return result.stdout


def verify_install(home, expected, entries):
    names = sorted(item["name"] for item in entries)
    if names != sorted(expected):
        raise RuntimeError(f"Expected plugins {sorted(expected)}, got {names}")
    packages = {}
    for item in entries:
        name = item["name"]
        source = ROOT / "plugins" / name
        manifest = json.loads((source / "plugin.json").read_bytes())
        package = Path(item["path"]).resolve()
        if package != home / ".gemini/config/plugins" / name:
            raise RuntimeError(f"Unexpected Antigravity installation path: {package}")
        if item["enabled"] is not True or item["version"] != manifest["version"]:
            raise RuntimeError(f"Unexpected plugin status: {item}")
        if sorted(item["skills"]) != expected[name]:
            raise RuntimeError(f"Expected {expected[name]} for {name}, got {item['skills']}")
        if any(path.is_symlink() for path in package.rglob("*")):
            raise RuntimeError(f"Unexpected symlink in installed plugin: {name}")
        verify_package_files(source, package)
        packages[name] = package
    return packages


def install(tmp, env, expected):
    for name in expected:
        plugin(tmp, env, "install", ROOT / "plugins" / name)
    entries = json.loads(plugin(tmp, env, "list", "--json"))
    packages = verify_install(Path(env["HOME"]), expected, entries)
    for item in entries:
        print(f"Verified {item['name']} {item['version']} with {len(item['skills'])} skills")
    return packages


def validate_marketplace(tmp, env, expected):
    """Serve the generated ZIPs on loopback and trust the test certificate only for agy."""
    archives = tmp / "archives"
    cert, key = tmp / "cert.pem", tmp / "key.pem"
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
         "-subj", "/CN=127.0.0.1", "-addext", "subjectAltName=IP:127.0.0.1",
         "-keyout", key, "-out", cert],
        cwd=tmp, env=env, check=True, timeout=30, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert, key)
    allowed = {f"/{name}.zip" for name in expected}

    class ArchiveHandler(SimpleHTTPRequestHandler):
        def send_head(self):
            if self.path not in allowed:
                return self.send_error(404)
            return super().send_head()

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), partial(ArchiveHandler, directory=archives)) as server:
        server.socket = context.wrap_socket(server.socket, server_side=True)
        build_marketplace(ROOT, archives, f"https://127.0.0.1:{server.server_port}")
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            local = dict(env, SSL_CERT_FILE=str(cert))
            report = json.loads(plugin(tmp, local, "validate", "--strict", "--json",
                                       archives / "marketplace.json"))
        finally:
            server.shutdown()
            worker.join()
    actual = sorted((item["name"], item["components"]["skills"]) for item in report["plugins"])
    wanted = sorted((name, len(skills)) for name, skills in expected.items())
    if actual != wanted:
        raise RuntimeError(f"Expected marketplace plugins and skill counts {wanted}, got {actual}")


def check(tmp):
    env = profile(tmp)
    _, expected = catalog(ROOT)
    validate_marketplace(tmp, env, expected)
    print("Validated the marketplace and all archives over local HTTPS.")
    for name, skills in expected.items():
        report = json.loads(plugin(tmp, env, "validate", "--strict", "--json", ROOT / "plugins" / name))
        if (report["name"] != name or report["agentPluginsSpec"] is not True
                or report["components"]["skills"] != len(skills)):
            raise RuntimeError(f"Unexpected Antigravity validation result: {report}")
        standalone = tmp / f"{name}-only"
        install(standalone, profile(standalone), {name: skills})

    print("Checking all Antigravity plugins together.")
    packages = install(tmp, env, expected)
    check_installed_plugins(packages, env, tmp)


if __name__ == "__main__":
    if not shutil.which("agy"):
        raise SystemExit("Antigravity CLI (agy) is required for this integration test")
    with tempfile.TemporaryDirectory(prefix="foundry-antigravity-") as tmp:
        check(Path(tmp).resolve())
