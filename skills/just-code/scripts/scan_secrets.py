#!/usr/bin/env python3
"""Scan a project for hardcoded secrets.

Usage: scan_secrets.py [folder]
Exit codes: 0 clean, 1 problems found, 2 bad usage.
Secrets are masked in the output.
"""
import os
import re
import subprocess
import sys

SKIP_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__", "target",
    "build", "dist", "bin", "obj", ".idea", ".gradle", ".next",
}
MAX_BYTES = 2_000_000

KNOWN = [
    ("Anthropic key", r"sk-ant-[A-Za-z0-9_-]{20,}"),
    ("OpenAI-style key", r"\bsk-(?!ant-)(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}"),
    ("AWS access key", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    ("GitHub token", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})"),
    ("GitLab token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
    ("Google API key", r"\bAIza[A-Za-z0-9_-]{35}"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("Stripe key", r"\b[sr]k_(?:live|test)_[A-Za-z0-9]{16,}"),
    ("Private key", r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
]
KNOWN = [(name, re.compile(rx)) for name, rx in KNOWN]

# name = "value", "name": "value", #define NAME "value"
ASSIGNED = re.compile(
    r"""(?ix)
    [\w-]*(?:api[_-]?key|secret|token|passw(?:or)?d|access[_-]?key|private[_-]?key)[\w-]*
    ["']?\]?\s*(?::\s*[\w<>\[\]&]+\s*)?(?::=|=|:|\s)\s*
    (?P<q>["'`])(?P<value>[^"'`\s]{8,})(?P=q)
    """
)
URL_LOGIN = re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s:/@\"']+:(?P<value>[^\s@/\"']+)@", re.I)
PLACEHOLDER = re.compile(
    r"(?i)^(?:your|my|example|changeme|change[_-]me|placeholder|dummy|insert|replace|xxx|\*\*\*|<|\$|\{|%)"
)
# NAMES_LIKE_THIS are nearly always variable names, not values.
ENV_NAME = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$")


def mask(value):
    return value[:4] + "..." if len(value) >= 12 else "***"


def looks_real(value):
    return not PLACEHOLDER.match(value) and not ENV_NAME.match(value)


def scan_line(line):
    for name, rx in KNOWN:
        match = rx.search(line)
        if match:
            return name, match.group(0)
    for name, rx in (("Hardcoded secret", ASSIGNED), ("Password in URL", URL_LOGIN)):
        for match in rx.finditer(line):
            if looks_real(match.group("value")):
                return name, match.group("value")
    return None


def is_env_file(filename):
    if filename.endswith((".example", ".sample", ".template")):
        return False
    return filename == ".env" or filename.startswith(".env.")


def git_ignores(path):
    """True if git ignores the file, or would once the project is a repo."""
    folder, name = os.path.split(path)
    try:
        code = subprocess.run(
            ["git", "-C", folder, "check-ignore", "-q", name],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        ).returncode
        if code in (0, 1):
            return code == 0
    except OSError:
        pass
    try:
        with open(os.path.join(folder, ".gitignore"), encoding="utf-8") as handle:
            rules = {line.strip().lstrip("/") for line in handle}
    except OSError:
        return False
    return name in rules or ".env*" in rules or (name != ".env" and ".env.*" in rules)


def scan(root):
    problems = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for filename in sorted(files):
            path = os.path.join(folder, filename)
            shown = os.path.relpath(path, root)
            if is_env_file(filename):
                if not git_ignores(path):
                    problems.append(f"{shown}: not covered by .gitignore")
                continue
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    print(f"skipped (too large): {shown}", file=sys.stderr)
                    continue
                with open(path, "rb") as handle:
                    data = handle.read()
            except OSError as error:
                problems.append(f"{shown}: could not be read ({error.strerror})")
                continue
            if b"\0" in data:
                continue
            for number, line in enumerate(data.decode("utf-8", "replace").splitlines(), 1):
                hit = scan_line(line)
                if hit:
                    problems.append(f"{shown}:{number}: {hit[0]} ({mask(hit[1])})")
    return problems


def main():
    if len(sys.argv) > 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = os.path.abspath(sys.argv[1] if len(sys.argv) == 2 else ".")
    if not os.path.isdir(root):
        print(f"not a folder: {root}", file=sys.stderr)
        return 2
    problems = scan(root)
    if problems:
        print("\n".join(problems))
        return 1
    print("No secrets found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
