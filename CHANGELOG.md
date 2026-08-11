# Changelog

이 프로젝트의 모든 주목할 만한 변경 사항을 기록합니다.
형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따르고,
버전 체계는 [Semantic Versioning](https://semver.org/lang/ko/)을 따릅니다.

0.x 구간에서는 파괴적 변경도 minor 로 올립니다 — 0.x 는 공개 API 안정성을 약속하지 않습니다.

## [Unreleased]

## [0.1.0] - 2026-08-11

### Added
- Python 파일 하나를 함수 단위로 개념 / 문법 / 로직 세 렌즈로 리뷰하는 워크플로우
- AST 기반 함수 인벤토리 추출 (`extract_functions.py`) — 데코레이터, 중첩 함수,
  `async def`, 클래스 메서드를 빠짐없이 수집
- 세 렌즈를 함수당 최대 6줄로 압축하는 편집 단계와 "이 파일에서 가져갈 것" 요약
- 출력 형식 선택: 터미널 마크다운(기본) / 파일 저장 / 둘 다
- 부분 재실행 — 특정 렌즈만 다시 돌리고 나머지 산출물은 재사용
- claude-code / claude-desktop / codex-cli / codex-desktop 4개 플랫폼 빌드 (`build.py`)
- `VERSION` 단일 진실 기반 버전 관리와 릴리스 절차

[Unreleased]: https://github.com/geonhee/pylens/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/geonhee/pylens/releases/tag/v0.1.0
