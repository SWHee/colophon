<h1 align="center">colophon</h1>

<p align="center">
  파이썬 파일 하나를 <b>개념</b> · <b>문법</b> · <b>로직</b> 세 개의 분리된 렌즈로 읽고,<br/>
  학습자가 끝까지 읽을 함수당 여섯 줄로 돌려줍니다.
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
    <img src="assets/hero-light.svg" alt="파이썬 파일 하나가 개념·문법·로직 세 렌즈를 통과해 하나의 압축된 리뷰로 나온다" width="880">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="license: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-informational">
  <img alt="Python 3.9+ (3.12 권장)" src="https://img.shields.io/badge/python-3.9%2B%20(3.12%20%EA%B6%8C%EC%9E%A5)-3776AB?logo=python&logoColor=white">
  <img alt="4 platforms" src="https://img.shields.io/badge/platforms-claude--code%20%7C%20claude--desktop%20%7C%20codex--cli%20%7C%20codex--desktop-6f43e8">
  <a href=".github/workflows/ci.yml"><img alt="ci" src="https://github.com/SWHee/colophon/actions/workflows/ci.yml/badge.svg"></a>
</p>

<p align="center">
  <b>한국어</b> · <a href="README.en.md">English</a>
</p>

---

일반적인 코드 리뷰는 **고칠 것**을 찾습니다. colophon은 **배울 것**을 찾습니다.
린터도 버그 헌터도 아닙니다 — 내가 쓰지 않은 코드를 읽는 법을 가르치는 도구입니다.

> *콜로폰*은 책 맨 뒤에 그 책이 어떻게 만들어졌는지 — 인쇄소, 활자, 종이, 날짜를
> 적어두는 간기입니다. 이 도구는 함수가 어떻게 만들어졌는지를 적습니다.

```
파일 경로 하나  →  함수별 리뷰
                   개념 — 왜 이 함수가 있는가
                   문법 — 여기 쓰인 파이썬은 무엇인가
                   로직 — 실행하면 실제로 무슨 일이 일어나는가
```

## 결과물은 이렇게 생겼습니다

```markdown
## `load_config(path: str, *, strict: bool = False) -> dict`  L42-58

**개념** — 설정 로딩의 단일 진입점. 호출자는 디스크의 파일이 JSON인지 YAML인지
           알 필요가 없다.
**문법** — `strict`는 `*` 뒤에 있어 keyword-only 인자다. 호출부에서 의미 없는
           `load_config(p, True)` 호출을 막는다.
**동작** — 1) 경로 열기 → 2) JSON 파싱 → 3) 필수 키 검사 → 4) 기본값 병합
**⚠ 빈 파일** — `path`가 빈 파일이면 L47 `json.loads("")`에서 `JSONDecodeError`.
                `strict=False`여도 잡히지 않는다.
```

모든 리뷰는 **"이 파일에서 가져갈 것" 3개**로 끝납니다. 함수별 리뷰를 전부 읽어야만
보이는 패턴이고, 학습자가 통째로 기억할 것으로 기대하는 유일한 부분입니다.

## 왜 렌즈가 셋인가

한 사람이 함수 하나를 리뷰하면 자기가 가장 잘 보이는 축으로만 봅니다.
문법에 밝으면 문법을 리뷰하고, 알고리즘에 밝으면 로직을 리뷰합니다.
학습자에게는 셋 다 필요하고, **셋을 강제로 분리해야 셋 다 나옵니다.**

| 렌즈 | 답하는 질문 | 학습자가 가져가는 것 |
|------|-----------|-------------------|
| **개념** | 왜 이 함수가 있는가? | 다른 코드에도 옮겨지는 설계 감각 |
| **문법** | 여기 쓰인 파이썬은 무엇인가? | 검색 가능한 언어 기능의 이름 |
| **로직** | 실제로 무슨 일이 일어나는가? | 실행을 머릿속으로 따라가는 능력 |

세 리뷰를 그대로 이어 붙이면 함수당 12줄이 되고, 그건 아무도 읽지 않습니다.
그래서 쓰는 것이 아니라 **덜어내는 것**이 일인 편집 단계가 따로 있습니다.
목표는 **함수당 6줄**, 나머지는 삭제입니다.

## 30초 설치

**Claude Code**

```bash
/plugin marketplace add SWHee/colophon
/plugin install colophon@colophon
```

로컬 클론에서 (`dist/`가 커밋되어 있으므로 빌드 단계가 필요 없습니다):

```bash
git clone https://github.com/SWHee/colophon
# 이후 Claude Code 안에서:
/plugin marketplace add ./colophon
/plugin install colophon@colophon
```

**Claude Desktop**

```bash
python3 scripts/build.py --platform claude-desktop
# → dist/claude-desktop-skills-v0.1.0.zip
```

zip을 Settings → Capabilities → Skills 에 업로드합니다. Desktop에는 서브에이전트가 없어서
빌드가 각 에이전트 정의를 스킬 본문 안으로 접어 넣습니다.

**Codex CLI / Codex Desktop**

```bash
python3 scripts/build.py --platform codex-cli   # 또는: --platform codex-desktop
mkdir -p ~/.codex/prompts
cp -R dist/codex-cli/prompts/. ~/.codex/prompts/   # scripts/ 도 함께 복사됩니다 — 프롬프트가 필요로 합니다
cat dist/codex-cli/AGENTS.md >> ~/.codex/AGENTS.md
```

Codex에는 스킬 frontmatter 트리거가 없어서 빌드가 각 `description`을 프롬프트의
첫 문단으로 올립니다.

의존성은 어디에도 없습니다. `python3` 3.9 이상이 유일한 요구사항이고, macOS 기본
파이썬(3.9)에서 설치 없이 바로 돌아갑니다.

> **3.12 이상을 권장합니다.** 파서는 자기가 도는 인터프리터가 아는 문법까지만
> 이해합니다. 3.9에서 돌리면 `match` 문 같은 3.10+ 문법을 쓴 파일은 리뷰하지 못하고
> 종료 코드 3으로 끝납니다. 최신 문법 코드를 읽을 계획이면 새 파이썬으로 실행하세요.

## 사용법

```
이 파일 리뷰해줘: src/config.py
```

기본은 터미널 마크다운입니다. 남기고 싶다면:

```
src/config.py 리뷰해서 파일로 저장해줘        →  reviews/config.md
src/config.py 리뷰, 출력하고 저장도 해줘      →  둘 다
```

중간 산출물은 `.colophon/{파일명}/`에 남고, 이것이 부분 재실행을 가능하게 합니다 —
`"문법 렌즈만 다시 해줘"`라고 하면 그 렌즈만 다시 돕니다.

## 동작 방식

```
.colophon/config/
├── 01_analyst_inventory.json   AST 사실: 시그니처, 데코레이터, 호출, 분기
├── 02_concept.md               개념 렌즈
├── 02_syntax.md                문법 렌즈        ← 이 셋은 서로 독립
├── 02_logic.md                 로직 렌즈
└── 03_review.md                함수당 6줄로 압축된 최종본
```

인벤토리는 눈으로 읽는 대신 `ast`로 결정적으로 추출합니다 — 그러지 않으면 데코레이터가
붙은 함수, 중첩 클로저, `async def`, 클래스 메서드를 놓치고, 서로 다른 함수 목록 위에서
작업한 두 리뷰는 합칠 수 없습니다. 이 단계만 따로 실행할 수도 있습니다:

```bash
python3 skills/python-structure-extraction/scripts/extract_functions.py FILE.py
```

## 하지 않는 것

- **코드를 실행하지 않습니다.** 리뷰는 정적 분석입니다. 리뷰 대상 파일이 어떤 부작용을
  내는지 colophon은 알지 못합니다.
- **파일을 수정하지 않습니다.** 개선안은 리뷰 문서 안의 코드 조각으로만 나타납니다.
- **포매터가 고칠 것을 보고하지 않습니다.** 줄 길이, 공백, import 순서는 `ruff` / `black`의
  몫입니다.
- **버그를 사냥하지 않습니다.** 발견된 진짜 버그는 보고하지만 그것이 목적은 아니며,
  "발견 없음"도 유효한 리뷰입니다.

## 저장소 구조

```
agents/     6개 역할 정의 — 단일 소스
skills/     5개 스킬 — 단일 소스
scripts/    build.py: agents/ + skills/ → 4개 플랫폼용 dist/
dist/       빌드 산출물 (손으로 수정 금지 — 다음 빌드가 덮어씁니다)
VERSION     버전 번호의 단일 진실
```

손으로 고치는 것은 `agents/`, `skills/`, `VERSION` 뿐입니다.
`plugin.json`, `marketplace.json`, `dist/**`의 모든 버전 문자열은 빌드가 채웁니다.

```bash
python3 scripts/build.py --check   # frontmatter 와 에이전트 매핑만 검증
python3 scripts/build.py           # 4개 플랫폼 전체 빌드
```

CI는 Python 3.9와 3.12에서 둘 다 실행되고, `dist/`가 소스와 어긋나면 실패합니다.

## 상태

v0.1.0, 아직 사용자는 없습니다. 파이프라인은 처음부터 끝까지 동작하고 CI는 통과하지만,
크거나 특이한 코드베이스에 대해 검증된 것은 아무것도 없습니다. 실제 파일에 대한 버그
리포트가 가장 도움이 됩니다.

릴리스 이력은 [CHANGELOG.md](CHANGELOG.md)를 보세요.

## 라이선스

[MIT](LICENSE)
