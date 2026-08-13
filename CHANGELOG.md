# Changelog

이 프로젝트의 모든 주목할 만한 변경 사항을 기록합니다.
형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따르고,
버전 체계는 [Semantic Versioning](https://semver.org/lang/ko/)을 따릅니다.

0.x 구간에서는 파괴적 변경도 minor 로 올립니다 — 0.x 는 공개 API 안정성을 약속하지 않습니다.

## [Unreleased]

## [0.1.0] - 2026-08-12

첫 공개 릴리스.

### Added
- Python 파일 하나를 함수 단위로 개념 / 문법 / 로직 세 렌즈로 리뷰하는 워크플로우
- AST 기반 함수 인벤토리 추출 (`extract_functions.py`) — 데코레이터, 중첩 함수,
  `async def`, 클래스 메서드를 빠짐없이 수집
- 세 렌즈를 함수당 최대 6줄로 압축하는 편집 단계와 "이 파일에서 가져갈 것" 요약
- 출력 형식 선택: 터미널 마크다운(기본) / 파일 저장 / 둘 다
- 부분 재실행 — 특정 렌즈만 다시 돌리고 나머지 산출물은 재사용
- claude-code / claude-desktop / codex-cli / codex-desktop 4개 플랫폼 빌드 (`build.py`)
- `VERSION` 단일 진실 기반 버전 관리와 릴리스 절차
- 추출 스크립트 종료 코드 계약: `0` 정상 / `2` 파일을 열 수 없음 / `3` `SyntaxError`
- 최소 Python 3.9 (macOS 기본 파이썬에서 설치 없이 동작), 3.12 이상 권장 —
  파서는 실행 중인 인터프리터가 아는 문법까지만 이해합니다
- 한국어 README(기본) + 영어 README(`README.en.md`), 라이트/다크 히어로 이미지
- CI: Python 3.9·3.12 매트릭스, `dist/` 소스 동기화 검사, 종료 코드 계약 검사

### Notes
- 리뷰 프롬프트는 현재 한국어 출력을 지시합니다 (식별자·기술 용어는 영어 유지).
  영어 출력 전환은 요청으로 가능하지만 정식 옵션은 아직 없습니다.
- 아직 사용자가 없는 초기 릴리스입니다. 크거나 특이한 코드베이스에 대한 검증은
  이루어지지 않았습니다.

[Unreleased]: https://github.com/SWHee/colophon/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/SWHee/colophon/releases/tag/v0.1.0
