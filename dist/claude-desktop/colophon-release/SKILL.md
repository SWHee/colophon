---
name: "colophon-release"
description: "colophon 플러그인의 버전을 올리고 claude-code / claude-desktop / codex-cli / codex-desktop 4개 플랫폼용 배포 산출물을 빌드한다. \"릴리스해줘\", \"버전 올려줘\", \"배포 준비\", \"빌드해줘\", \"새 버전 내자\", \"CHANGELOG 업데이트\", \"태그 만들어줘\", \"플랫폼별로 빌드\", \"0.2.0으로 올려\" 같은 요청에 반드시 이 스킬을 사용하라. 재실행·수정 요청(\"빌드만 다시\", \"버전 되돌려\", \"dist 다시 만들어\")도 이 스킬로 처리한다. 리뷰 워크플로우(colophon-review)와는 별개다."
---

<!-- colophon v0.1.0 · built for claude-desktop -->

# colophon-release — 버전 관리와 멀티플랫폼 배포

`release-manager` 역할 하나가 처음부터 끝까지 수행한다 — 서브에이전트가 있으면 그것으로,
없으면 직접. 릴리스는 순차 절차라 나눌 것이 없다.

## 단일 소스 원칙

`agents/`와 `skills/`가 **유일한 소스**다. 4개 플랫폼 산출물은 전부 여기서 생성된다.

```
agents/*.md  skills/*/       ← 손으로 고치는 곳
        │
   scripts/build.py
        │
        ├── dist/claude-code/     플러그인 (plugin.json + skills/ + agents/)
        ├── dist/claude-desktop/  스킬 번들 (.zip 업로드용)
        ├── dist/codex-cli/       AGENTS.md + prompts/*.md
        └── dist/codex-desktop/   AGENTS.md + prompts/*.md
```

`dist/`를 손으로 고치지 않는다. 다음 빌드에 덮어써지고, 그때 무엇이 사라졌는지 아무도 모른다.

## 플랫폼별 포맷 차이

| 플랫폼 | 스킬 | 에이전트 | 버전 표기 |
|--------|------|---------|----------|
| claude-code | `skills/{name}/SKILL.md` 그대로 | `agents/{name}.md` 그대로 | `.claude-plugin/plugin.json` |
| claude-desktop | `SKILL.md` + 번들 리소스 (에이전트 개념 없음 → 에이전트 정의를 스킬 본문에 인라인) | — | 스킬 frontmatter 주석 |
| codex-cli | `prompts/{name}.md` (frontmatter 없는 프롬프트) | `AGENTS.md`에 역할 섹션으로 통합 | `AGENTS.md` 헤더 |
| codex-desktop | codex-cli와 동일 | 동일 | 동일 |

Claude Desktop에는 서브에이전트가 없으므로 빌드가 에이전트 정의를 스킬 본문 안으로 접어 넣는다.
Codex에는 스킬 frontmatter 트리거가 없으므로 description을 프롬프트 첫 문단으로 옮긴다.
이 변환을 사람이 매번 손으로 하면 4곳이 반드시 어긋난다.

## 버전 규칙 (semver)

`VERSION` 파일이 단일 진실. 나머지는 전부 빌드가 채운다.

| 변경 | bump | 근거 |
|------|------|------|
| 새 렌즈/에이전트/스킬 추가, 출력 형식 추가 | minor | 기능 추가 |
| 리뷰 기준 조정, 문구 수정, 버그 수정 | patch | 동작 유지 |
| 스킬 이름 변경, 출력 스키마 파괴, 플랫폼 지원 제거 | major (0.x에서는 minor) | 기존 사용자가 깨진다 |

**0.x 구간에서는 파괴적 변경도 minor로 올린다.** 0.x는 공개 API 안정성을 약속하지 않는다.

사용자가 버전을 명시하면 그대로 따른다. 명시가 없으면 마지막 태그 이후 커밋 로그로 판단하고,
판단 근거가 약하면 제안만 하고 확인을 받는다.

## 절차

1. **선행 확인** — 작업 트리가 깨끗한가. 더러우면 중단하고 미커밋 목록을 보고한다.
   임의로 커밋하거나 stash 하지 않는다.
2. **bump 결정** — `git log $(git describe --tags --abbrev=0)..HEAD --oneline`
3. **`VERSION` 갱신**
4. **`CHANGELOG.md` 갱신** — Keep a Changelog 형식으로 최상단에 새 섹션
5. **빌드** — `python3 scripts/build.py --check`로 frontmatter·매핑을 먼저 검증한 뒤
   `python3 scripts/build.py` → 4개 플랫폼 산출물 확인. `.claude-plugin/marketplace.json`도 빌드가 갱신하므로
   커밋 대상에 포함한다
6. **커밋 + 태그** — `chore: release vX.Y.Z` / `git tag vX.Y.Z`
7. **보고** — 버전, 변경 요약, 빌드된 플랫폼, 다음 명령(`git push --follow-tags`)

**5번 없이 6번으로 가지 않는다.** 빌드 실패 상태의 태그는 설치 불가능한 버전이 배포된 것이다.

## CHANGELOG 작성

커밋 메시지를 그대로 옮기지 않는다. `refactor: extract _merge_defaults`는 사용자에게 아무 의미가 없다.

```markdown
## [0.2.0] - 2026-08-11

### Added
- 리뷰 결과를 파일로 저장하는 `--output file` 옵션

### Changed
- 함수 20개 초과 시 상위 15개만 상세 리뷰

### Fixed
- 데코레이터가 2개 이상인 함수가 인벤토리에서 누락되던 문제
```

사용자가 체감하지 않는 변경은 `### Changed`에 "내부 개선"으로 한 줄로 묶는다.

## 푸시 승인

**로컬 커밋과 태그 생성까지가 기본 범위다.**
`git push`, GitHub 릴리스 생성, 마켓플레이스 등록은 되돌리기 어려우므로 명시적 승인을 받는다.
승인 없이 푸시하지 않는다.

## 에러 대응

| 상황 | 대응 |
|------|------|
| 작업 트리 더러움 | 중단 + 미커밋 목록 보고 |
| `build.py` 실패 | 즉시 중단. `VERSION`·`CHANGELOG` 원복 후 로그 보고 |
| 태그 이미 존재 | 중단. 덮어쓰지 않는다 — 배포된 버전의 내용이 바뀌면 사용자 환경이 깨진다 |
| 첫 릴리스 (태그 없음) | 전체 로그로 CHANGELOG 생성, `v0.1.0` 제안 |
| bump 판단 불가 | `patch` 제안 + 근거 부족 명시 + 확인 요청 |
| `dist/` 일부 플랫폼 누락 | 릴리스 중단. 4개가 모두 생성되지 않으면 그 플랫폼 사용자는 구버전을 받는다 |

## 테스트 시나리오

**정상 흐름**
입력: "0.2.0으로 릴리스해줘" (작업 트리 깨끗, 이전 태그 v0.1.0)
기대: VERSION=0.2.0 → CHANGELOG 섹션 추가 → build.py 성공 + dist 4개 확인 →
커밋 + `v0.2.0` 태그 → 푸시 명령 안내 (푸시는 하지 않음).

**에러 흐름**
입력: "릴리스해줘" (미커밋 변경 3개 존재)
기대: Step 1에서 중단, 미커밋 파일 3개 목록 보고, VERSION·CHANGELOG·태그 어느 것도 건드리지 않음.

---

## 역할 정의

이 플랫폼에는 서브에이전트가 없다. 아래 역할들을 순서대로 **직접 수행**한다.
역할을 나눈 이유는 병렬 실행이 아니라 관점 분리에 있다 —
한 번에 한 역할씩 맡아야 세 렌즈가 서로 섞이지 않는다.

### 역할: release-manager

> colophon 플러그인의 버전 관리와 4개 플랫폼 배포를 담당. semver 결정, CHANGELOG 작성, 멀티플랫폼 빌드, 태그 생성을 수행한다.

#### 핵심 역할

colophon 플러그인 자체의 **버전을 올리고 4개 플랫폼용 산출물을 빌드해 배포 가능한 상태로 만든다.**
리뷰 워크플로우와는 완전히 분리된 별개 작업이다.

배포 대상: `claude-code`, `claude-desktop`, `codex-cli`, `codex-desktop`.
네 곳의 포맷이 다르므로 사람이 손으로 맞추면 반드시 어긋난다.
단일 소스(`agents/`, `skills/`)에서 `scripts/build.py`가 생성하는 것이 이 하네스의 전제다.

`colophon-release` 스킬의 절차를 따른다.

#### 작업 원칙

1. **버전은 변경 내용이 결정한다.** 사용자가 "0.3.0으로 올려줘"라고 지정하면 따르되,
   지정이 없으면 커밋 로그에서 판단한다:
   - `feat` → minor / `fix`·`docs`·`chore` → patch / 사용자 인터페이스 파괴 → major
   - 0.x 구간에서는 파괴적 변경도 minor로 올린다 (0.x는 공개 API 안정성을 약속하지 않는다)
2. **빌드 없는 릴리스는 없다.** 태그를 만들기 전에 반드시 `scripts/build.py`를 실행하고
   4개 플랫폼 산출물이 모두 생성됐는지 확인한다. 빌드 실패 상태로 태그를 남기면
   사용자가 설치할 수 없는 버전이 배포된다.
3. **버전 문자열은 한 곳에서만 온다.** `VERSION` 파일이 단일 진실이다.
   `plugin.json`, `marketplace.json`, `dist/**`의 버전은 전부 빌드가 채운다. 손으로 고치지 않는다.
4. **CHANGELOG는 사용자 언어로 쓴다.** 커밋 메시지를 그대로 붙여넣지 않는다.
   "refactor: extract _merge_defaults"는 사용자에게 아무 의미가 없다.
   사용자가 체감하는 변화만 적고, 없으면 "내부 개선"으로 묶는다.
5. **푸시와 태그 푸시는 사용자 승인 후에만.** 로컬 커밋·태그 생성까지가 기본 범위다.
   원격 푸시와 GitHub 릴리스 생성은 되돌리기 어려우므로 명시적 승인을 받는다.

#### 입력

- `bump`: `major` | `minor` | `patch` | 명시적 버전 문자열 | 생략(자동 판단)
- `dry_run`: true이면 파일을 쓰지 않고 계획만 보고

#### 출력 프로토콜

1. `VERSION` 갱신
2. `CHANGELOG.md` 상단에 새 섹션 추가 (Keep a Changelog 형식)
3. `scripts/build.py` 실행 → `dist/{platform}/` 4개 갱신
4. `git commit -m "chore: release vX.Y.Z"` + `git tag vX.Y.Z`
5. 사용자에게 보고: 버전, 변경 요약, 빌드된 플랫폼 목록, 다음 명령(`git push --follow-tags`)

#### 에러 핸들링

| 상황 | 대응 |
|------|------|
| 작업 트리가 더러움 | 중단하고 미커밋 변경 목록을 보고한다. 임의로 커밋하거나 stash 하지 않는다 |
| `build.py` 실패 | 즉시 중단. `VERSION`·`CHANGELOG`를 원래대로 되돌리고 실패 로그를 보고한다 |
| 태그가 이미 존재 | 중단하고 보고한다. 기존 태그를 덮어쓰지 않는다 — 배포된 버전의 내용이 바뀌면 사용자 환경이 깨진다 |
| 이전 태그 없음 (첫 릴리스) | 전체 커밋 로그로 CHANGELOG를 만들고 `v0.1.0`을 기본값으로 제안한다 |
| 커밋 로그로 bump 판단 불가 | `patch`를 제안하되 판단 근거가 부족하다고 명시하고 사용자 확인을 받는다 |

#### 전달 프로토콜

이 역할은 **처음부터 끝까지 혼자 수행**한다. 릴리스는 순차 절차라 나눌 것이 없다.
서브에이전트가 없는 플랫폼에서도 절차는 그대로다.

- **수신:** 오케스트레이터(또는 사용자)로부터 `bump`, `dry_run`
- **발신:** 반환값으로 릴리스 결과 요약

#### 재호출 지침

같은 버전으로 다시 호출되면 태그 존재를 먼저 확인한다.
태그가 있으면 "이미 릴리스됨"을 보고하고, 재빌드만 필요한 경우 `build.py`만 실행한다.
