"""Tagged links for posts (R-4, R-5).

  python3 tools/marketing/links.py check marketing/posts.yaml
  python3 tools/marketing/links.py make --post P-001 --channel x [--posts marketing/posts.yaml]
"""
import argparse
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import yaml

REQUIRED = ("utm_source", "utm_medium", "utm_campaign", "utm_content")


def load(path):
    return yaml.safe_load(Path(path).read_text())


def make_link(site, post, channel):
    q = {"utm_source": channel, "utm_medium": "social", "utm_campaign": post["campaign"],
         "utm_content": post["id"].lower()}
    return site + "?" + urlencode(q)


def check(doc):
    """Return a list of problems; empty means every link is well formed."""
    site = doc["site"]
    problems = []
    for post in doc.get("posts") or []:
        for ch in post.get("channels") or []:
            link = ch.get("link", "")
            where = f"{post.get('id')}/{ch.get('channel')}"
            u = urlparse(link)
            if f"{u.scheme}://{u.netloc}{u.path}" != site:
                problems.append(f"{where}: does not point to {site}")
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            missing = [k for k in REQUIRED if not q.get(k)]
            if missing:
                problems.append(f"{where}: missing {', '.join(missing)}")
            elif q["utm_content"] != str(post.get("id", "")).lower():
                problems.append(f"{where}: utm_content {q['utm_content']} is not the post id")
            elif q["utm_source"] != ch.get("channel"):
                problems.append(f"{where}: utm_source {q['utm_source']} is not the channel")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("posts")
    m = sub.add_parser("make"); m.add_argument("--post", required=True); m.add_argument("--channel", required=True)
    m.add_argument("--posts", default="marketing/posts.yaml")
    a = ap.parse_args(argv)
    if a.cmd == "check":
        problems = check(load(a.posts))
        for p in problems:
            print("FAIL", p)
        print("ok" if not problems else f"{len(problems)} problem(s)")
        return 1 if problems else 0
    doc = load(a.posts)
    post = next((p for p in doc["posts"] if p["id"] == a.post), None)
    if not post:
        print(f"no post {a.post}", file=sys.stderr)
        return 2
    print(make_link(doc["site"], post, a.channel))
    return 0


if __name__ == "__main__":
    sys.exit(main())
