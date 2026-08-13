# colophon

## 하네스: 파이썬 학습 리뷰 + 멀티플랫폼 배포

**목표:** Python 파일 하나를 함수 단위로 개념·문법·로직 세 렌즈로 리뷰해 학습자에게 핵심만 전달하고,
그 하네스 자체를 4개 플랫폼용 플러그인으로 버전 관리하며 배포한다.

**트리거:**
- `.py` 파일 리뷰·설명·학습 요청 → `colophon-review` 스킬
- 버전 올리기·빌드·배포 요청 → `colophon-release` 스킬
- 단순 질문은 직접 응답 가능

**단일 소스 규칙:** `agents/`, `skills/`, `VERSION` 만 손으로 고친다.
`dist/` 와 `plugin.json`·`marketplace.json` 의 버전은 `scripts/build.py` 가 채운다.
`dist/` 를 직접 수정하면 다음 빌드에 덮어써지고, 그때 무엇이 사라졌는지 알 수 없다.

**커밋 전 필수:** `python3 scripts/build.py` 를 실행하고 `dist/` 변경을 함께 커밋한다.
CI 가 `dist/` 와 소스의 동기화를 검사하므로, 빠뜨리면 실패한다.

**변경 이력:**

| 날짜 | 변경 내용 | 대상 | 사유 |
|------|----------|------|------|
| 2026-08-11 | 초기 구성 — 에이전트 6개, 스킬 5개, 4플랫폼 빌드 | 전체 | - |
| 2026-08-11 | 중첩 함수 집계 분리 (`_own_body`) | skills/python-structure-extraction | 중첩 함수의 분기·루프가 부모 함수에 이중 집계되던 문제 |
| 2026-08-11 | 번들 리소스 이름 충돌 시 빌드 실패 | scripts/build.py | Codex 빌드가 여러 스킬 리소스를 한 디렉토리에 모아 조용히 덮어쓸 수 있었음 |
| 2026-08-11 | 인라인 시 제목 중복 제거 (`_inline_body`) | scripts/build.py | claude-desktop·codex 산출물에 에이전트 제목이 두 번 나오던 문제 |
| 2026-08-12 | 실행 모드를 플랫폼에 위임, 렌즈 넘김을 파일 기반(`## 넘김`)으로 전환 | skills/colophon-review, agents/* | `TeamCreate`·`SendMessage` 실시간 협의를 전제해 4개 플랫폼 어디서도 실행 불가였음 (적대적 감사 A) |
| 2026-08-12 | `VERSION` → `plugin.json` 동기화 (`sync_manifests`) | scripts/build.py | VERSION만 올리면 소스 매니페스트가 갱신되지 않아 CI가 확정 실패하던 릴리스 차단 버그 (적대적 감사 B) |
| 2026-08-12 | 데코레이터를 `source`에 포함, 본문 집계를 `node.body` 기준으로 수정 | skills/python-structure-extraction | 데코레이터를 놓치지 않으려 만든 스크립트가 정작 `source`에서 지우고 호출·분기 집계를 오염시킴 (적대적 감사 B) |
| 2026-08-12 | 종료 코드 계약 확립 (0/2/3) + 인코딩 처리 | skills/python-structure-extraction | 디렉토리·비UTF8 입력에서 traceback과 함께 rc=1이라 호출 에이전트가 분기 불가 (적대적 감사 B) |
| 2026-08-12 | 영어 README 기본 + 한국어판 분리, 히어로 이미지·뱃지 추가 | README.md, README.ko.md, assets/ | 오픈소스 배포 대상이 영어권이며 3초 안에 가치가 전달되지 않았음 (마케팅 개편 C) |
| 2026-08-13 | 프로젝트명 colophon 으로 변경, GitHub 공개 배포 | 전체 | py- 접두사가 식별력이 없었음 |
| 2026-08-13 | 한국어 README 를 기본으로 전환, 영어판 README.en.md 로 분리 | README* | 1차 홍보 대상이 한국 사용자 |
| 2026-08-13 | Python 3.12 권장 명시 + SyntaxError 안내 메시지 개선 | README*, SKILL.md, extract_functions.py | 파서가 실행 인터프리터 문법까지만 이해해 3.9 에서 match 문 파일이 리뷰 불가 |
