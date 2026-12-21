"""Validate standalone explainers and rebuild the GitHub catalog."""
import argparse
from html import unescape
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
for path in sorted(docs.rglob("*")):
    if path == catalog or path.is_dir():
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
