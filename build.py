#!/usr/bin/env python3
"""Tiny static-site builder for ls4.org (standard library only).

    python3 build.py                 # writes ./site
    python3 -m http.server -d site   # preview at http://localhost:8000

Set BASE_PATH when the site is served from a subfolder, e.g. a GitHub Pages
project site at https://<user>.github.io/ls4-website/:
    BASE_PATH=/ls4-website python3 build.py
The GitHub Actions workflow sets this automatically.

Each page in src/pages is an HTML fragment whose first line is
    <!--meta {"title": ..., "path": "/about/timeline/", "section": "about"} -->
Fragments can pull in shared snippets with <!--#include name--> (src/partials/name.html).
"""
import datetime
import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "site"
SITE_NAME = "La Silla Schmidt Southern Survey"
BASE_PATH = os.environ.get("BASE_PATH", "").strip().rstrip("/")
if BASE_PATH and not BASE_PATH.startswith("/"):
    BASE_PATH = "/" + BASE_PATH

NAV = [
    ("about", "About", "/", [
        ("Timeline", "/about/timeline/"),
        ("Technical Specifications", "/about/technical-specifications/"),
        ("Partners", "/about/partners/"),
        ("Team", "/about/partners/team/"),
        ("Acknowledgement", "/about/acknowledgements/"),
    ]),
    ("science", "Science", "/science/", [
        ("Multi-Messenger Astronomy", "/science/multi-messenger-astronomy/"),
        ("Cosmology", "/science/cosmology/"),
        ("Massive Black Holes", "/science/massive-black-holes/"),
        ("Galactic Variables and Transients", "/science/galactic-variables-and-transients/"),
        ("Physics of Supernovae and Extragalactic Transients", "/science/physics-of-supernovae-and-extragalactic-transients/"),
    ]),
    ("survey", "Survey", "/survey/", [
        ("Public Survey", "/survey/public-survey/"),
        ("Partnership Survey", "/survey/partnership-survey/"),
        ("Pipeline and Alerts", "/survey/pipeline-and-alerts/"),
    ]),
    ("news", "News", "/news/", []),
]


def render_nav(section, path):
    items = []
    for key, label, href, subs in NAV:
        current = ' aria-current="true"' if key == section else ""
        if not subs:
            items.append(f'<li><a class="nav-top" href="{href}"{current}>{label}</a></li>')
            continue
        page_attr = ' aria-current="page"'
        sub_html = "".join(
            f'<li><a href="{h}"{page_attr if h == path else ""}>{l}</a></li>'
            for l, h in subs
        )
        items.append(
            f'<li class="has-sub"><a class="nav-top" href="{href}"{current}>{label}</a>'
            f'<ul class="sub">{sub_html}</ul></li>'
        )
    return "<ul>" + "".join(items) + "</ul>"


def expand_includes(text, depth=0):
    if depth > 5:
        raise RuntimeError("include nesting too deep")

    def repl(m):
        return expand_includes((SRC / "partials" / f"{m.group(1)}.html").read_text(), depth + 1)

    return re.sub(r"<!--#include ([\w-]+)-->", repl, text)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for extra in ("CNAME", "robots.txt"):
        if (ROOT / extra).exists():
            shutil.copy(ROOT / extra, OUT / extra)

    layout = (SRC / "layout.html").read_text()
    year = str(datetime.date.today().year)
    paths = []
    for page in sorted((SRC / "pages").glob("*.html")):
        raw = page.read_text()
        m = re.match(r"\s*<!--meta (\{.*?\}) -->\n", raw, re.S)
        if not m:
            raise SystemExit(f"{page.name}: missing <!--meta {{...}} --> header")
        meta = json.loads(m.group(1))
        path = meta["path"]
        body = expand_includes(raw[m.end():])
        # highlight the current page in sidebar sub-navigation
        body = body.replace(f'<a data-sub href="{path}"', f'<a data-sub aria-current="page" href="{path}"')
        title = meta["title"]
        full_title = SITE_NAME if path == "/" else f"{title} · LS4"
        out_html = (
            layout.replace("{{title}}", html.escape(full_title))
            .replace("{{description}}", html.escape(meta.get("description", "")))
            .replace("{{body_class}}", meta.get("body_class", ""))
            .replace("{{nav}}", render_nav(meta.get("section", ""), path))
            .replace("{{year}}", year)
            .replace("{{content}}", body)
        )
        if BASE_PATH:
            # prefix root-relative links (href="/...", src="/...") with the base path
            out_html = re.sub(r'(href|src)="/(?!/)', rf'\1="{BASE_PATH}/', out_html)
        dest = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(out_html)
        paths.append(path)

    # GitHub Pages: serve files as-is (no Jekyll processing)
    (OUT / ".nojekyll").write_text("")
    base_note = f" (base path {BASE_PATH})" if BASE_PATH else ""
    print(f"Built {len(paths)} pages into {OUT.relative_to(ROOT)}/{base_note}")


if __name__ == "__main__":
    build()
