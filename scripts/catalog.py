"""Validate standalone explainers and rebuild the GitHub catalog."""
import argparse
from html import unescape, escape
from pathlib import Path
import re
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
docs = Path("docs")
catalog = docs / "README.md"
slug = r"[a-z0-9]+(?:-[a-z0-9]+)*"
rows = ["# 문서 목차", ""]
topic = None
links = []
index = docs / "index.html"
for path in sorted(docs.rglob("*")):
    if path in (catalog, index, docs / ".nojekyll") or path.is_dir():
        continue
    rel = path.relative_to(docs).as_posix()
    if path.is_symlink() or not re.fullmatch(fr"{slug}/{slug}\.html", rel):
        sys.exit(f"잘못된 문서 경로 {rel}")
    subprocess.run([sys.executable, ".agents/skills/minimal-explainer/scripts/check.py",
                    str(path)], check=True)
    titles = re.findall(r"<title\b[^>]*>(.*?)</title>", path.read_text(encoding="utf-8").split("</head>")[0], re.I | re.S)
    if len(titles) != 1 or not titles[0].strip():
        sys.exit(f"title 확인 필요 {rel}")
    title = " ".join(unescape(titles[0]).split())
    links.append(f'<a href="{rel}"><small>{path.parent.name.upper()}</small><strong>{escape(title)}</strong><span>↗</span></a>')
    title = "".join(c if c.isalnum() or c == " " else f"&#{ord(c)};" for c in title)
    if topic != path.parent.name:
        topic = path.parent.name
        rows.extend([f"## {topic}", ""])
    rows.extend([f"- [{title}]({rel})", ""])
if not topic:
    rows.append("아직 등록된 문서가 없습니다.")
content = "\n".join(rows).rstrip() + "\n"
if args.check:
    if not catalog.exists() or catalog.read_text(encoding="utf-8") != content:
        sys.exit("목차 갱신 필요 — python3 scripts/catalog.py")
else:
    catalog.write_text(content, encoding="utf-8")

page = """<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Open Docs · 기술 탐독</title>
<style>
:root{color-scheme:light dark;--accent:light-dark(#124ec1,#91baff)}
body{max-width:780px;margin:10vh auto;padding:0 6%;font:17px/1.6 system-ui;word-break:keep-all}
h1{font-size:clamp(44px,8vw,76px);letter-spacing:-.06em;line-height:1;margin:20px 0}
p,footer{opacity:.72}nav{margin:60px 0;border-bottom:1px solid #8886}
a{color:inherit}nav a{display:grid;grid-template-columns:100px 1fr auto;align-items:center;gap:12px;padding:28px 0;border-top:1px solid #8886;text-decoration:none}
small,span,nav a:hover{color:var(--accent)}small{font:bold 13px monospace;letter-spacing:.08em}
strong{font-size:21px}footer{font-size:14px}
@media(max-width:600px){nav a{grid-template-columns:1fr auto}small{grid-column:1/-1}strong{font-size:18px}}
</style>
<header><small>TECHNICAL NOTES</small><h1>Open Docs</h1>
<p>직접 값을 바꾸고 결과를 비교하며 기술의 원리를 살펴봅니다.</p></header>
<nav aria-label="문서 목차">
""" + "\n".join(links) + """
</nav><footer><a href="https://github.com/jhleee/open-docs">GitHub 저장소</a></footer></html>
"""
if args.check:
    if not index.exists() or index.read_text(encoding="utf-8") != page:
        sys.exit("Pages 목차 갱신 필요 — python3 scripts/catalog.py")
else:
    index.write_text(page, encoding="utf-8")
