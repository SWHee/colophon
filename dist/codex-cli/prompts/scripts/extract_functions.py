#!/usr/bin/env python3
"""Python 파일 하나에서 함수 인벤토리를 AST로 추출한다.

리뷰어 셋이 각자 파일을 읽어 함수 목록을 만들면 데코레이터·중첩 함수·async 함수를
빠뜨리고 결과도 서로 어긋난다. 한 번 파싱해 하나의 사실 기반을 만드는 것이 이 스크립트의 목적이다.

Usage:
    python3 extract_functions.py TARGET.py [-o OUT.json] [--max-primary N]
"""

import argparse
import ast
import json
import sys
import tokenize

# 20개를 넘어가면 학습자가 한 번에 소화하지 못하므로 primary/secondary로 나눈다.
DEFAULT_MAX_PRIMARY = 20


def _unparse(node):
    """3.9+ ast.unparse 래퍼. 실패해도 추출 전체를 죽이지 않는다."""
    try:
        return ast.unparse(node)
    except Exception:
        return "<unparse-failed>"


def _signature(node):
    args = _unparse(node.args)
    returns = " -> " + _unparse(node.returns) if node.returns else ""
    return "({}){}".format(args, returns)


NESTED_DEF = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _own_body(node):
    """이 함수 자신의 본문 노드만 훑는다.

    ast.walk 를 그대로 쓰면 중첩 함수의 호출·분기·루프가 부모 함수의 것으로 집계된다.
    그러면 헬퍼를 품은 함수가 실제보다 복잡해 보이고, 중첩 함수는 자기 몫을 두 번 계산당한다.

    body 에서 시작하는 이유: iter_child_nodes 는 데코레이터·기본인자·반환 애노테이션까지
    포함한다. @app.route("/x") 가 '본문에서 호출한 함수'로 잡히면 호출 관계가 오염된다.
    """
    stack = list(node.body)
    while stack:
        current = stack.pop(0)  # 등장 순서를 유지한다. 읽는 순서가 곧 흐름이다
        yield current
        if isinstance(current, NESTED_DEF):
            continue
        stack.extend(ast.iter_child_nodes(current))


def _collect_calls(node):
    """함수 본문에서 호출한 이름들. 중첩 함수 본문은 그 함수 몫이므로 제외한다."""
    calls = []
    for child in _own_body(node):
        if isinstance(child, ast.Call):
            calls.append(_unparse(child.func))
    # 중복 제거하되 등장 순서는 유지 — 학습자에게 읽는 순서가 곧 흐름이다.
    seen = set()
    ordered = []
    for name in calls:
        if name not in seen:
            seen.add(name)
            ordered.append(name)
    return ordered


def _collect_raises(node):
    raised = []
    for child in _own_body(node):
        if isinstance(child, ast.Raise) and child.exc is not None:
            exc = child.exc
            target = exc.func if isinstance(exc, ast.Call) else exc
            raised.append(_unparse(target))
    return sorted(set(raised))


def _count(node, types):
    return sum(1 for child in _own_body(node) if isinstance(child, types))


def _describe(node, kind, source_lines):
    # node.lineno 는 def 줄을 가리킨다. 그대로 자르면 데코레이터가 소스에서 사라져,
    # 데코레이터를 놓치지 않으려고 만든 스크립트가 정작 소스에서 그것을 지워버린다.
    start = min([node.lineno] + [d.lineno for d in node.decorator_list])
    body_src = "\n".join(source_lines[start - 1 : node.end_lineno])
    return {
        "name": node.name,
        "lineno": node.lineno,
        "end_lineno": node.end_lineno,
        "kind": kind,
        "is_async": isinstance(node, ast.AsyncFunctionDef),
        "decorators": [_unparse(d) for d in node.decorator_list],
        "signature": _signature(node),
        "docstring": ast.get_docstring(node),
        "calls": _collect_calls(node),
        "returns_count": _count(node, (ast.Return,)),
        "raises": _collect_raises(node),
        "branch_count": _count(node, (ast.If, ast.IfExp, ast.Try)),
        "loop_count": _count(node, (ast.For, ast.AsyncFor, ast.While, ast.comprehension)),
        "source": body_src,
    }


def _walk_functions(tree, source_lines):
    """모듈 → 클래스 → 함수 → 중첩 함수 순으로 훑으며 qualname을 붙인다."""
    found = []

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, prefix + [child.name])
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                inside_class = bool(prefix) and isinstance(node, ast.ClassDef)
                kind = "method" if inside_class else ("nested" if prefix else "function")
                info = _describe(child, kind, source_lines)
                info["qualname"] = ".".join(prefix + [child.name])
                found.append(info)
                visit(child, prefix + [child.name])

    visit(tree, [])
    return found


def _module_purpose(tree):
    doc = ast.get_docstring(tree)
    if doc:
        return doc.strip().split("\n\n")[0]
    return None


def _imports(tree):
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or "."
            names.extend("{}.{}".format(module, alias.name) for alias in node.names)
    return names


def _module_level_code(tree):
    """함수·클래스·import 밖에서 실행되는 문장. import 부작용 추적의 단서가 된다."""
    skip = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)
    stmts = [n for n in tree.body if not isinstance(n, skip) and not _is_docstring(n)]
    if not stmts:
        return None
    return "\n".join(_unparse(s) for s in stmts)


def _is_docstring(node):
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)


def _assign_priority(functions, max_primary):
    """호출 많이 받는 함수·공개 함수를 앞에 둔다. 학습자는 진입점부터 읽는 게 낫다."""
    incoming = {f["name"]: 0 for f in functions}
    for f in functions:
        for called in f["calls"]:
            base = called.split(".")[-1]
            if base in incoming and base != f["name"]:
                incoming[base] += 1

    def score(f):
        public = 0 if f["name"].startswith("_") else 1
        return (public, incoming[f["name"]], -f["lineno"])

    ranked = sorted(functions, key=score, reverse=True)
    for i, f in enumerate(ranked):
        f["priority"] = "primary" if i < max_primary else "secondary"
    return functions  # 원래 줄 순서를 유지한다. 순서 재배치는 편집자의 판단 영역이다.


def _read_source(path):
    """BOM 과 `# -*- coding: -*-` 쿠키를 CPython 과 같은 규칙으로 처리해 읽는다.

    utf-8 로 못 박으면 BOM 붙은 파일과 euc-kr 로 선언된 파일이 파싱 실패로 잡힌다.
    정작 그 파일들은 파이썬이 정상 실행하는 파일이라, 학습자는 멀쩡한 코드에서 실패를 본다.
    """
    with open(path, "rb") as fh:
        encoding, _ = tokenize.detect_encoding(fh.readline)
    with open(path, "r", encoding=encoding) as fh:
        return fh.read()


def extract(path, max_primary=DEFAULT_MAX_PRIMARY):
    source = _read_source(path)
    tree = ast.parse(source, filename=path)
    lines = source.splitlines()
    functions = _assign_priority(_walk_functions(tree, lines), max_primary)
    return {
        "file": path,
        "module_purpose": _module_purpose(tree),
        "imports": _imports(tree),
        "module_level_code": _module_level_code(tree),
        "total_lines": len(lines),
        "functions": functions,
    }


def main():
    parser = argparse.ArgumentParser(description="Python 파일의 함수 인벤토리를 JSON으로 추출")
    parser.add_argument("target", help="리뷰 대상 .py 파일")
    parser.add_argument("-o", "--out", help="출력 JSON 경로 (생략 시 stdout)")
    parser.add_argument("--max-primary", type=int, default=DEFAULT_MAX_PRIMARY)
    args = parser.parse_args()

    try:
        result = extract(args.target, args.max_primary)
    except FileNotFoundError:
        print("파일을 찾을 수 없음: {}".format(args.target), file=sys.stderr)
        return 2
    except (OSError, UnicodeDecodeError) as exc:
        # 디렉토리·권한 없음·해독 불가 모두 '대상 경로를 다시 확인하라'는 같은 대응으로 수렴한다.
        print("파일을 읽을 수 없음: {} ({})".format(args.target, type(exc).__name__), file=sys.stderr)
        return 2
    except SyntaxError as exc:
        print("파싱 실패 (line {}): {}".format(exc.lineno or "?", exc.msg), file=sys.stderr)
        running = ".".join(map(str, sys.version_info[:2]))
        print("현재 파이썬: {}. 파서는 자기가 도는 인터프리터가 아는 문법까지만 이해한다 —".format(running),
              file=sys.stderr)
        print("대상이 더 새 문법(예: match 는 3.10+)을 쓴다면 새 파이썬으로 다시 실행할 것:", file=sys.stderr)
        print("  python3.12 {} {}".format(__file__, args.target), file=sys.stderr)
        return 3

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(payload)
        print("{}개 함수 추출 → {}".format(len(result["functions"]), args.out))
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
