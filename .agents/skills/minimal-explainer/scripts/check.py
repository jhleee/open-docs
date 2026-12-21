#!/usr/bin/env python3
"""HTML을 실행하지 않고 소스와 문장만 점검한다."""
import argparse
import re
import sys
from pathlib import Path

SAMPLES = ["항목 1", "조건 1", "상태 1", "시험 1", "선 1", "가로축 이름", "누가 또는 언제"]

NOUNS = ("화면", "반면", "장면", "표면", "측면", "정면", "전면", "이면", "단면", "평면", "국면", "도면", "서면", "지면", "라면")
TELLS = [
    (r"([가-힣]+면)(?=[ ,])", "조건문 틀(~하면 ~한다)"),
    (r"(?:이|가|은|는) 아니라 ", "부정 대구(A가 아니라 B)"),
    (r"(?:핵심은|중요한 (?:것|점)은|결론적으로|요약하자면)", "뜸 들이는 표현"),
    (r"(?:를|을) 통해|에 대해|에 있어|에 의해", "번역투"),
    (r"결국 .*(?:것|일)이다", "격언 같은 마무리"),
    (r"[가-힣]\s*—", "줄표"),
]


def static(src):
    err, warn = [], []
    left = re.findall(r"\{\{.*?\}\}", src, re.S)
    if left:
        err.append(f"채우지 않은 자리 {len(left)}곳: {left[0][:40]}")
    sample = [w for w in SAMPLES if f"'{w}'" in src]
    if sample:
        err.append(f"템플릿의 예시 값이 남았다: {', '.join(sample)}")
    for pat, name in [(r"<title>[^<]+</title>", "title"), (r"<html[^>]+lang=", "lang"),
                      (r'name="viewport"', "viewport")]:
        if not re.search(pat, src):
            err.append(f"{name} 없음")
    n = len(re.findall(r"<h1[ >]", src))
    if n != 1:
        err.append(f"h1은 하나여야 한다 (현재 {n}개)")
    for url in re.findall(r'<(?:script|link|img|iframe)[^>]+(?:src|href)="(https?:[^"]+)"', src):
        err.append(f"외부 파일에 기댄다: {url}")
    styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S))
    rest = re.sub(r":root\s*\{.*?\}", "", src, flags=re.S)
    colors = set(re.findall(r"(?:[:\s\"'(,])(#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3}))(?=[;\s\"'),}])", rest))
    if colors:
        warn.append(f":root 밖에서 정한 색: {', '.join(sorted(colors))}")
    if re.search(r"(?:linear|radial|conic)-gradient", styles):
        warn.append("그라데이션을 썼다")
    small = {s for s in re.findall(r"font(?:-size)?[:=]\s*\"?(\d+(?:\.\d+)?)px", src) if float(s) < 13}
    small |= {s for s in re.findall(r'font-size="(\d+(?:\.\d+)?)"', src) if float(s) < 13}
    if small:
        warn.append(f"13px보다 작은 글자: {', '.join(sorted(small))}")
    if re.search("[\U0001F300-\U0001FAFF\u2600-\u26FF]", src):
        warn.append("이모지가 있다")
    for tag in re.findall(r"<svg[^>]*>", src):
        if "aria-label" not in tag and "aria-hidden" not in tag:
            warn.append(f"설명 없는 그림: {tag[:60]}")
    ids = set(re.findall(r'\bid="([^"$]+)"', src))
    gone = {i for i in re.findall(r"\$\('([^']+)'\)", src)} - ids
    if gone:
        err.append(f"스크립트가 찾는 요소가 없다: {', '.join(sorted(gone))}")
    if not re.search(r"<footer.*?<a href=", src, re.S):
        warn.append("참고 자료 링크가 없다")
    return err, warn


def prose(src):
    """AI 티가 나는 문장 틀을 찾는다. 조건문 '~하면'은 명사(화면, 반면 등)를 빼고 센다."""
    s = re.sub(r"<style.*?</style>|<pre.*?</pre>|<!--.*?-->|/\*.*?\*/", "", src, flags=re.S)
    s = re.sub(r"</?(?:b|i|a|span|code|em|strong)\b[^>]*>", "", s)
    lines = [x.strip() for x in re.split(r"<[^>]*>|\n|(?<=다)\.|['`]", s) if re.search("[가-힣]", x)]
    found = []
    for x in lines:
        for pat, name in TELLS:
            m = re.search(pat, x)
            if m and not (name.startswith("조건문") and m.group(1).endswith(NOUNS)):
                found.append(f"{name}: {x[:60]}")
    return found


def main():
    ap = argparse.ArgumentParser(description="설명 문서 점검")
    ap.add_argument("html", type=Path)
    a = ap.parse_args()
    e1, w1 = static(a.html.read_text(encoding="utf-8"))
    w3 = prose(a.html.read_text(encoding="utf-8"))
    err, warn = list(dict.fromkeys(e1)), list(dict.fromkeys(w1 + w3))
    for m in err:
        print("오류 ", m)
    for m in warn:
        print("주의 ", m)
    print(f"오류 {len(err)}개, 주의 {len(warn)}개")
    sys.exit(bool(err))


if __name__ == "__main__":
    main()
