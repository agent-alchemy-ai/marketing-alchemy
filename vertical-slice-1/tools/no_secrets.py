"""A-9.1: no credential and no real email address in tracked files (CON-2, CON-3)."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEY_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r'"private_key"\s*:\s*"'),
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),          # Google API key
    re.compile(r"(?i)kit[_-]?api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}"),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
EMAIL_SCOPE = ("marketing/", "site/", "tools/", ".github/", "vertical-slice-1/")
EMAIL_ALLOWED = re.compile(r"@(example\.com|users\.noreply\.github\.com|anthropic\.com)$")
SKIP = ("node_modules/", ".nx/")


def main():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    problems = []
    for f in files:
        if f.startswith(SKIP):
            continue
        try:
            text = (ROOT / f).read_text(errors="ignore")
        except (IsADirectoryError, FileNotFoundError):
            continue
        for p in KEY_PATTERNS:
            if p.search(text):
                problems.append(f"{f}: matches credential pattern {p.pattern[:30]}")
        if f.startswith(EMAIL_SCOPE):
            for m in EMAIL.findall(text):
                if not EMAIL_ALLOWED.search(m):
                    problems.append(f"{f}: email address {m}")
    for p in problems:
        print("FAIL", p)
    print("ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
