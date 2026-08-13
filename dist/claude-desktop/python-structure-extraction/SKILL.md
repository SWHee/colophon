---
name: "python-structure-extraction"
description: "Python 파일에서 함수 인벤토리(시그니처, 데코레이터, 호출 관계, 분기·루프 수, 예외, 소스)를 AST로 결정적으로 추출한다. 사용자가 함수 목록·구조 자체를 원할 때만 단독으로 쓴다 — \"이 파일에 함수 뭐 있어\", \"함수 목록 뽑아줘\", \"구조만 파악해줘\". 그 밖에는 colophon-review의 Phase 1에서 호출된다. 리뷰·설명·학습 요청(\"이 파이썬 파일 설명해줘\")에는 트리거하지 않는다 — 추출은 리뷰의 재료일 뿐이고 진입점은 colophon-review다. 코드를 실행하거나 수정하는 작업에도 트리거하지 않는다."
---

<!-- colophon v0.1.0 · built for claude-desktop -->

# python-structure-extraction — AST 기반 함수 인벤토리

Python 파일 하나에서 **눈으로 읽어서는 놓치는 것**을 결정적으로 뽑아낸다.

## 왜 스크립트로 뽑는가

파일을 읽고 함수 목록을 손으로 만들면 다음을 반복해서 놓친다:

- 데코레이터가 붙은 함수 — 데코레이터 줄이 시각적으로 함수를 가린다
- 중첩 함수와 클로저 — 들여쓰기 깊은 곳에 묻힌다
- `async def` — `def`만 찾으면 빠진다
- 클래스 안 메서드의 정확한 소속

그리고 같은 파일을 두 번 읽으면 두 번 다른 목록이 나온다.
리뷰어 여러 명이 서로 다른 목록 위에서 리뷰하면 결과를 합칠 수 없다.

## 사용법

```bash
python3 {이 SKILL.md가 있는 디렉토리}/scripts/extract_functions.py TARGET.py -o inventory.json
```

**경로는 스킬 디렉토리 기준이다.** cwd 기준이 아니다 — cwd는 리뷰 대상 프로젝트이지 이 스킬이 아니다.
플랫폼마다 위치가 다르다: claude-code는 `skills/python-structure-extraction/scripts/`,
claude-desktop은 `{스킬}/scripts/`, codex는 `prompts/scripts/`.
실행 전에 파일이 실제로 있는지 확인하고, 없으면 찾아서 절대 경로로 부른다.

옵션:
- `-o, --out` — 출력 경로. 생략하면 stdout으로 JSON
- `--max-primary N` — `primary`로 표시할 함수 개수 (기본 20)

`python3`만 있으면 동작한다. 의존성 없음. 최소 Python 3.9 (`ast.unparse` 사용).

**가능하면 3.12 이상으로 실행한다.** `ast`는 자기가 도는 인터프리터가 아는 문법까지만
파싱한다 — 3.9에서 돌리면 `match`(3.10+)를 쓴 대상 파일이 종료 코드 3으로 실패한다.
이때는 스크립트를 더 새 파이썬으로 다시 부르면 되고, 대상 파일이 잘못된 것이 아니다.

## 출력 스키마

```json
{
  "file": "경로",
  "module_purpose": "모듈 docstring 첫 문단, 없으면 null",
  "imports": ["os", "json.loads"],
  "module_level_code": "함수 밖 실행 코드, 없으면 null",
  "total_lines": 240,
  "functions": [{
    "name": "load", "qualname": "Config.load",
    "lineno": 42, "end_lineno": 58,
    "kind": "function | method | nested",
    "is_async": false,
    "decorators": ["staticmethod"],
    "signature": "(path: str, *, strict: bool=False) -> dict",
    "docstring": "원문 또는 null",
    "calls": ["open", "json.loads"],
    "returns_count": 2,
    "raises": ["ValueError"],
    "branch_count": 3,
    "loop_count": 1,
    "priority": "primary | secondary",
    "source": "함수 전체 소스"
  }]
}
```

`functions` 배열은 **파일의 줄 순서**를 유지한다.
학습 순서로 재배치하는 것은 편집 단계의 판단이지 추출의 일이 아니다.

## 스크립트가 하지 않는 것

추출은 사실만 다룬다. 아래는 스크립트 실행 후 사람(에이전트)이 파일을 읽고 채운다:

| 채워야 할 것 | 왜 AST로 안 되는가 |
|-------------|------------------|
| 모듈이 실제로 하는 일 | docstring이 없거나 부정확할 수 있다 |
| 함수 간 실제 흐름 | `calls`는 이름만 안다. 조건부 호출·동적 디스패치는 모른다 |
| 클래스의 역할 | 클래스 단위 의미는 메서드 목록에서 자동으로 나오지 않는다 |
| 품질 판단 | 추출이 판단하면 리뷰어가 그 판단에 끌려간다 |

## `priority` 결정 규칙

`_`로 시작하지 않는 공개 함수, 다른 함수에게 많이 호출되는 함수가 상위다.
`primary`가 학습자가 실제로 읽을 대상이고 `secondary`는 목록만 제공된다.

함수가 `--max-primary` 이하이면 전부 `primary`가 된다.

## 에러 대응

| 종료 코드 | 의미 | 대응 |
|---------|------|------|
| 0 | 정상 | — |
| 2 | 파일을 열 수 없음 (없음 / 디렉토리 / 읽기 불가 / 디코딩 실패) | 경로를 확인한다. 비슷한 파일을 임의로 고르지 않는다 |
| 3 | `SyntaxError` | 대상이 실행 환경보다 새 문법을 쓸 수 있다. 파싱 실패 줄과 파이썬 버전을 함께 보고한다 |

`SyntaxError`가 났을 때 부분 파싱을 시도하지 않는다 —
깨진 트리에서 뽑은 목록은 틀린 목록이고, 틀린 목록 위의 리뷰는 틀린 리뷰다.
