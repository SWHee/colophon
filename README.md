# pylens

Python 파일 하나를 **함수 단위로 세 개의 렌즈**를 통해 리뷰해, 학습자에게 핵심만 전달합니다.

```
파일 경로 하나  →  함수별 리뷰
                   개념 — 왜 이 함수가 있는가
                   문법 — 여기 쓰인 파이썬은 무엇인가
                   동작 — 실제로 무슨 일이 일어나는가
```

일반적인 코드 리뷰가 "고칠 곳"을 찾는다면, pylens는 **"배울 것"** 을 찾습니다.
버그 헌팅 도구가 아니라 코드 읽기를 가르치는 도구입니다.

## 왜 렌즈를 셋으로 나눴나

한 사람이 함수를 리뷰하면 자기가 가장 잘 보이는 축으로만 봅니다.
문법에 밝으면 문법만 보고, 알고리즘에 밝으면 로직만 봅니다.
학습자에게 필요한 것은 셋 다이고, **셋을 강제로 분리해야 셋 다 나옵니다.**

| 렌즈 | 답하는 질문 | 학습자가 얻는 것 |
|------|-----------|----------------|
| **개념** | 왜 이 함수가 있는가 | 다른 코드에 옮겨 쓸 설계 감각 |
| **문법** | 여기 쓰인 파이썬은 무엇인가 | 검색 가능한 언어 기능 이름 |
| **로직** | 실제로 무슨 일이 일어나는가 | 실행을 머릿속으로 따라가는 능력 |

세 리뷰가 그대로 합쳐지면 함수 하나에 12줄이 됩니다. 학습자는 그걸 읽지 않습니다.
그래서 편집 단계가 따로 있고, 편집자의 일은 쓰는 것이 아니라 **덜어내는 것**입니다.
함수 하나당 최종 6줄이 목표입니다.

## 출력 예시

```markdown
## `load_config(path: str, *, strict: bool = False) -> dict`  L42-58

**개념** — 설정 로딩의 단일 진입점. 호출자는 파일 형식이 JSON인지 YAML인지 몰라도 된다.
**문법** — `*` 뒤의 `strict`는 keyword-only 인자. `load_config(p, True)` 같은 의미 없는
           위치 인자 호출을 막는다.
**동작** — 1) 경로 열기 → 2) JSON 파싱 → 3) 필수 키 검사 → 4) 기본값 병합
**⚠️ 빈 파일** — `path`가 빈 파일이면 L47 `json.loads("")`에서 `JSONDecodeError`.
                `strict=False`여도 잡히지 않는다.
```

문서 끝에는 **"이 파일에서 가져갈 것" 3개**가 붙습니다.
개별 함수 리뷰를 다 읽어야만 보이는 패턴이고, 학습자가 통째로 기억할 유일한 부분입니다.

## 설치

### Claude Code

```bash
/plugin marketplace add geonhee/pylens
/plugin install pylens@pylens
```

로컬에서 쓰려면:

```bash
git clone https://github.com/geonhee/pylens && cd pylens
python3 scripts/build.py
# Claude Code 에서
/plugin marketplace add ./
/plugin install pylens@pylens
```

### Claude Desktop

```bash
python3 scripts/build.py --platform claude-desktop
```

`dist/claude-desktop-skills-v*.zip` 을 Settings → Capabilities → Skills 에 업로드합니다.
Desktop 에는 서브에이전트가 없으므로, 빌드가 에이전트 정의를 스킬 본문 안에 접어 넣습니다.

### Codex CLI / Codex Desktop

```bash
python3 scripts/build.py --platform codex-cli
cp dist/codex-cli/prompts/*.md ~/.codex/prompts/
cat dist/codex-cli/AGENTS.md >> ~/.codex/AGENTS.md   # 또는 프로젝트 AGENTS.md 에
```

Codex 에는 스킬 frontmatter 트리거가 없으므로, 빌드가 description 을 프롬프트 첫 문단으로 올립니다.

## 사용법

```
이 파일 리뷰해줘: src/config.py
```

기본 출력은 **터미널 마크다운**입니다. 파일로 남기려면:

```
src/config.py 리뷰해서 파일로 저장해줘        →  reviews/config.md
src/config.py 리뷰, 출력하고 저장도 해줘      →  둘 다
```

중간 산출물은 `.pylens/{파일명}/` 에 남습니다.
`"문법 리뷰만 다시 해줘"` 처럼 부분 재실행을 요청하면 해당 렌즈만 다시 돕니다.

## 구조

```
pylens/
├── agents/                        6개 역할 정의 — 단일 소스
│   ├── py-structure-analyst.md      AST 로 함수 인벤토리 추출
│   ├── concept-reviewer.md          개념 렌즈
│   ├── syntax-reviewer.md           문법 렌즈
│   ├── logic-reviewer.md            로직 렌즈
│   ├── learner-editor.md            셋을 하나로 압축
│   └── release-manager.md           버전·배포
├── skills/                        5개 스킬 — 단일 소스
│   ├── pylens-review/               오케스트레이터
│   ├── python-structure-extraction/ AST 추출 + scripts/
│   ├── three-lens-review/           세 렌즈 공통 규칙
│   ├── learner-tone/                편집 기준
│   └── pylens-release/              릴리스 절차
├── scripts/build.py               agents/ + skills/ → dist/ 4개 플랫폼
├── dist/                          빌드 산출물 (직접 수정 금지)
└── VERSION                        버전의 단일 진실
```

`agents/` 와 `skills/` 만 손으로 고칩니다.
`dist/` 를 고치면 다음 빌드에 덮어써지고, 그때 무엇이 사라졌는지 아무도 모릅니다.

## 개발

```bash
python3 scripts/build.py --check      # frontmatter·매핑 검증만
python3 scripts/build.py              # 4개 플랫폼 전체 빌드
python3 skills/python-structure-extraction/scripts/extract_functions.py FILE.py
```

의존성 없음. `python3` 3.9 이상만 있으면 동작합니다.

## 릴리스

`VERSION` 이 단일 진실이고, `plugin.json`·`marketplace.json`·`dist/**` 의 버전은
빌드가 채웁니다. 손으로 고치지 않습니다.

0.x 구간에서는 파괴적 변경도 minor 로 올립니다 — 0.x 는 공개 API 안정성을 약속하지 않습니다.

## 하지 않는 것

- **대상 코드를 실행하지 않습니다.** 리뷰는 정적 분석입니다. 리뷰 대상이 무슨 부작용을 낼지 모릅니다.
- **파일을 수정하지 않습니다.** 개선안은 리뷰 문서 안의 코드 조각으로만 보여줍니다.
- **포매터가 고칠 것을 지적하지 않습니다.** 줄 길이·공백·import 순서는 `ruff`/`black` 의 일입니다.
- **버그 헌팅을 목표로 하지 않습니다.** 확실한 버그는 보고하지만, 그것이 목적이 아닙니다.

## 라이선스

MIT
