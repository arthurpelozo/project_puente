"""Fail if shipped code could contact a third party (rule H2).

Usage: uv run python scripts/check_third_party.py [ROOT]

Three checks over the files that end up in the running service:

1. Known third-party domains (CDNs, fonts, analytics, error trackers, hosted
   AI APIs, captchas) anywhere in ``src/`` or the deployment files.
2. Any absolute or protocol-relative URL in templates, CSS or JavaScript,
   except XML namespace identifiers, which browsers never fetch.
3. Imports of outbound network clients anywhere under ``src/puente``. The
   app talks to its own database and to nothing else.

The domain list catches the common mistakes by name; check 2 catches the
rest, because a web page has no legitimate reason to reference another host.
Documentation is not scanned: it cites laws and papers by URL on purpose.
"""

from __future__ import annotations

import ast
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

DENIED_DOMAINS = (
    # CDNs and font services
    "ajax.googleapis.com",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "cdn.jsdelivr.net",
    "unpkg.com",
    "cdnjs.cloudflare.com",
    "code.jquery.com",
    "stackpath.bootstrapcdn.com",
    "maxcdn.bootstrapcdn.com",
    "use.fontawesome.com",
    "kit.fontawesome.com",
    "use.typekit.net",
    "esm.sh",
    "skypack.dev",
    # Analytics, tag managers, session replay
    "google-analytics.com",
    "googletagmanager.com",
    "analytics.google.com",
    "doubleclick.net",
    "plausible.io",
    "static.cloudflareinsights.com",
    "cdn.segment.com",
    "api.segment.io",
    "mixpanel.com",
    "hotjar.com",
    "fullstory.com",
    "logrocket.com",
    "clarity.ms",
    "connect.facebook.net",
    "matomo.cloud",
    # Error trackers and APM
    "sentry.io",
    "sentry-cdn.com",
    "bugsnag.com",
    "js-agent.newrelic.com",
    "browser-intake-datadoghq.com",
    "rollbar.com",
    # Hosted AI APIs (rule H2, design section 3.1)
    "api.openai.com",
    "api.anthropic.com",
    "generativelanguage.googleapis.com",
    "aiplatform.googleapis.com",
    "api.cohere.com",
    "api.cohere.ai",
    "api.mistral.ai",
    "api-inference.huggingface.co",
    "openai.azure.com",
    "api.groq.com",
    "api.together.xyz",
    "api.deepseek.com",
    # Captchas and embedded widgets
    "google.com/recaptcha",
    "gstatic.com/recaptcha",
    "hcaptcha.com",
    "challenges.cloudflare.com",
    "widget.intercom.io",
    "platform.twitter.com",
    "youtube.com/embed",
    "maps.googleapis.com",
    "gravatar.com",
)

#: Modules that open outbound connections. Database drivers are not listed:
#: the app must reach its own PostgreSQL server.
DENIED_IMPORTS = (
    "aiohttp",
    "boto3",
    "botocore",
    "ftplib",
    "http.client",
    "httpx",
    "httpx2",
    "imaplib",
    "poplib",
    "pycurl",
    "requests",
    "smtplib",
    "socket",
    "telnetlib",
    "urllib.request",
    "urllib3",
    "websocket",
    "websockets",
    "xmlrpc.client",
    # SDKs that phone home by design
    "anthropic",
    "cohere",
    "google.generativeai",
    "mistralai",
    "openai",
    "posthog",
    "sentry_sdk",
)

DEPLOYMENT_FILES = ("deploy/Dockerfile", "deploy/compose.yml", "deploy/Caddyfile")
TEXT_SUFFIXES = {".py", ".html", ".css", ".js", ".json", ".toml", ".yaml", ".yml", ".txt", ".svg"}
WEB_ASSET_SUFFIXES = {".html", ".css", ".js", ".svg"}
VENDOR_MANIFEST = "vendor.json"  # provenance record; its source URL is never served as a link

URL_PATTERN = re.compile(r"""(?:https?:)?//[A-Za-z0-9.-]+\.[A-Za-z]{2,}""")
#: Namespace URIs identify XML vocabularies. They look like URLs but nothing loads them.
ALLOWED_URL_PREFIXES = ("http://www.w3.org/",)


@dataclass(frozen=True)
class Violation:
    path: Path
    line: int
    message: str

    def render(self, root: Path) -> str:
        return f"{self.path.relative_to(root)}:{self.line}: {self.message}"


def iter_files(root: Path) -> Iterator[Path]:
    src = root / "src"
    if src.is_dir():
        for path in sorted(src.rglob("*")):
            if path.is_file() and path.suffix in TEXT_SUFFIXES and "__pycache__" not in path.parts:
                yield path
    for name in DEPLOYMENT_FILES:
        candidate = root / name
        if candidate.is_file():
            yield candidate


def check_domains(path: Path, text: str) -> Iterator[Violation]:
    lowered = text.lower()
    for domain in DENIED_DOMAINS:
        start = 0
        while (index := lowered.find(domain, start)) != -1:
            line = lowered.count("\n", 0, index) + 1
            yield Violation(path, line, f"third-party domain '{domain}'")
            start = index + len(domain)


def check_asset_urls(path: Path, text: str) -> Iterator[Violation]:
    if path.suffix not in WEB_ASSET_SUFFIXES:
        return
    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in URL_PATTERN.finditer(line):
            url = match.group(0)
            tail = line[match.start() :]
            if tail.startswith(ALLOWED_URL_PREFIXES):
                continue
            yield Violation(path, lineno, f"external URL '{url}' in a web asset")


def denied_module(name: str) -> str | None:
    for denied in DENIED_IMPORTS:
        if name == denied or name.startswith(denied + "."):
            return denied
    return None


def check_imports(path: Path, text: str) -> Iterator[Violation]:
    if path.suffix != ".py" or "puente" not in path.parts:
        return
    tree = ast.parse(text, filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module] + [f"{node.module}.{alias.name}" for alias in node.names]
        else:
            continue
        for name in names:
            if (denied := denied_module(name)) is not None:
                yield Violation(path, node.lineno, f"outbound network client import '{denied}'")
                break


def scan(root: Path) -> list[Violation]:
    violations: list[Violation] = []
    for path in iter_files(root):
        if path.name == VENDOR_MANIFEST:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        violations.extend(check_domains(path, text))
        violations.extend(check_asset_urls(path, text))
        violations.extend(check_imports(path, text))
    return violations


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parents[1]
    violations = scan(root)
    for violation in violations:
        print(violation.render(root))
    if violations:
        print(f"\n{len(violations)} problem(s). Rule H2: no third-party services at runtime.")
        return 1
    print("check_third_party: no third-party references in shipped code.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
