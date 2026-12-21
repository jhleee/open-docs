# Open Docs

직접 조작하면서 기술의 원리를 익히는 한국어 HTML 문서 모음입니다.

[웹에서 읽기](https://jhleee.github.io/open-docs/) · [문서 목차](docs/README.md) · [작성 규칙](AGENTS.md) · [Minimal Explainer](.agents/skills/minimal-explainer/SKILL.md)

문서 파일을 다운로드해 브라우저에서 열어 보세요. 저장소를 복제했다면 [에이전트 메모리 예제](.agents/skills/minimal-explainer/assets/example.html)도 같은 방식으로 볼 수 있습니다.

## 문서 추가

1. 스킬의 assets/template.html을 docs/주제/문서명.html 경로에 복사하고 내용을 작성합니다. 경로 예시는 `docs/rag/colbert.html`입니다.
2. 저장소 루트에서 `python3 scripts/catalog.py`를 실행합니다. Python 3.10 이상, 표준 라이브러리만 사용합니다.
3. 브라우저로 확인한 후 HTML과 갱신된 두 목차(README.md, index.html)를 함께 커밋합니다. 외부 기여는 PR로 받습니다.

검사만 하려면 `python3 scripts/catalog.py --check`를 실행하세요.
