"""A-4.2 and A-5.1."""
import copy

import links
import yaml

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DOC = yaml.safe_load((ROOT / "marketing/posts.yaml").read_text())


def test_repo_posts_pass():
    assert links.check(DOC) == []


def test_missing_tag_fails():
    doc = copy.deepcopy(DOC)
    ch = doc["posts"][0]["channels"][0]
    ch["link"] = ch["link"].replace("&utm_content=p-001", "")
    assert any("missing utm_content" in p for p in links.check(doc))


def test_wrong_site_fails():
    doc = copy.deepcopy(DOC)
    ch = doc["posts"][0]["channels"][0]
    ch["link"] = ch["link"].replace("agent-alchemy-ai.github.io", "example.com")
    assert any("does not point to" in p for p in links.check(doc))


def test_content_must_be_post_id():
    doc = copy.deepcopy(DOC)
    ch = doc["posts"][0]["channels"][0]
    ch["link"] = ch["link"].replace("utm_content=p-001", "utm_content=p-999")
    assert any("not the post id" in p for p in links.check(doc))


def test_make():
    for post in DOC["posts"]:
        for ch in post["channels"]:
            assert links.make_link(DOC["site"], post, ch["channel"]) == ch["link"]
