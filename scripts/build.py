#!/usr/bin/env python3
"""단일 소스(agents/, skills/)에서 4개 플랫폼 배포 산출물을 생성한다.

claude-code / claude-desktop / codex-cli / codex-desktop 은 스킬과 에이전트를
서로 다른 형태로 읽는다. 사람이 네 곳을 손으로 맞추면 반드시 어긋나고,
어긋난 쪽 사용자만 구버전 동작을 보게 된다. 변환을 코드로 고정하는 것이 이 스크립트의 목적이다.

Usage:
    python3 scripts/build.py [--platform claude-code] [--check]
"""

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_AGENTS = ROOT / "agents"
SRC_SKILLS = ROOT / "skills"
DIST = ROOT / "dist"

PLATFORMS = ["claude-code", "claude-desktop", "codex-cli", "codex-desktop"]

# 소스 옆에 생기는 부산물. 배포물에 실리면 zip 에만 남아 git 으로는 보이지 않는다.
JUNK = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")

# Claude Desktop 과 Codex 에는 서브에이전트 개념이 없다.
# 두 플랫폼에서는 에이전트 정의를 스킬 쪽으로 접어 넣어야 역할 분리가 살아남는다.
SKILL_AGENTS = {
    "colophon-review": [
        "py-structure-analyst",
        "concept-reviewer",
        "syntax-reviewer",
        "logic-reviewer",
        "learner-editor",
    ],
    "colophon-release": ["release-manager"],
}


def read_version():
    return (ROOT / "VERSION").read_text(encoding="utf-8").strip()


def _write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sync_manifests(version):
    """marketplace.json 과 plugin.json 의 버전을 VERSION 에 맞춘다.

    버전 문자열이 여러 파일에 흩어지면 반드시 한 곳이 뒤처지고,
    뒤처진 쪽을 보고 설치한 사용자만 구버전을 받는다. VERSION 하나만 손으로 고친다.
    """
    market = ROOT / ".claude-plugin" / "marketplace.json"
    data = json.loads(market.read_text(encoding="utf-8"))
    for plugin in data.get("plugins", []):
        plugin["version"] = version
    _write_json(market, data)

    manifest_path = ROOT / ".claude-plugin" / "plugin.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["version"] = version
    _write_json(manifest_path, manifest)


def split_frontmatter(text):
    """--- 로 감싼 YAML frontmatter 를 (dict, 본문) 으로 분리.

    name/description 두 키만 필요하므로 PyYAML 의존성을 추가하지 않는다.
    의존성 하나가 늘면 4개 플랫폼 전부에서 설치 문제가 생길 수 있다.
    """
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end].strip("\n")
    body = text[end + 4 :].lstrip("\n")

    meta = {}
    key = None
    for line in raw.split("\n"):
        if line.startswith("#"):
            continue
        if line and not line[0].isspace() and ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]  # 따옴표는 YAML 문법이지 값의 일부가 아니다
            meta[key] = value
        elif key and line.strip():
            # 여러 줄에 걸친 값 이어붙이기
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, body


def iter_skills():
    for skill_md in sorted(SRC_SKILLS.glob("*/SKILL.md")):
        meta, body = split_frontmatter(skill_md.read_text(encoding="utf-8"))
        yield skill_md.parent, meta, body


def iter_agents():
    for agent_md in sorted(SRC_AGENTS.glob("*.md")):
        meta, body = split_frontmatter(agent_md.read_text(encoding="utf-8"))
        yield agent_md, meta, body


def reset(path):
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def copy_bundled(skill_dir, target):
    """scripts/, references/, assets/ 등 번들 리소스를 그대로 옮긴다.

    Codex 빌드는 여러 스킬의 리소스를 prompts/ 한 곳에 모은다.
    두 스킬이 같은 이름의 리소스를 가지면 조용히 덮어써져, 한쪽 스킬만 잘못된 파일을 참조하게 된다.
    조용한 덮어쓰기보다 빌드 실패가 낫다 — 실패는 보이지만 덮어쓰기는 배포 후에야 드러난다.
    """
    for sub in skill_dir.iterdir():
        if sub.name == "SKILL.md":
            continue
        dest = target / sub.name
        if dest.exists():
            raise SystemExit(
                "번들 리소스 충돌: '{}' 가 이미 존재함 ({} 에서 복사 중).\n"
                "두 스킬이 같은 이름의 리소스를 가지고 있음. 한쪽 이름을 바꿀 것.".format(
                    dest.relative_to(DIST), skill_dir.name
                )
            )
        if sub.is_dir():
            shutil.copytree(sub, dest, ignore=JUNK)
        elif sub.name in (".DS_Store",):
            continue
        else:
            shutil.copy2(sub, dest)


def build_claude_code(version):
    """네이티브 플러그인 형식. 소스 구조를 거의 그대로 쓴다."""
    out = DIST / "claude-code"
    reset(out)
    shutil.copytree(SRC_SKILLS, out / "skills", ignore=JUNK)
    shutil.copytree(SRC_AGENTS, out / "agents", ignore=JUNK)

    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest["version"] = version
    (out / ".claude-plugin").mkdir()
    _write_json(out / ".claude-plugin" / "plugin.json", manifest)
    return out


def build_claude_desktop(version):
    """스킬만 존재하는 플랫폼. 에이전트 정의를 스킬 본문 끝에 접어 넣는다."""
    out = DIST / "claude-desktop"
    reset(out)

    agents = {p.stem: (meta, body) for p, meta, body in iter_agents()}

    for skill_dir, meta, body in iter_skills():
        name = meta.get("name", skill_dir.name)
        target = out / name
        target.mkdir(parents=True)
        copy_bundled(skill_dir, target)

        # 값을 JSON 문자열로 감싼다. YAML 의 큰따옴표 스칼라와 규칙이 같아,
        # 콜론·따옴표가 든 description 도 깨지지 않고 그대로 실린다.
        parts = [
            "---",
            "name: {}".format(json.dumps(name, ensure_ascii=False)),
            "description: {}".format(json.dumps(meta.get("description", ""), ensure_ascii=False)),
            "---",
            "",
            "<!-- colophon v{} · built for claude-desktop -->".format(version),
            "",
            body.rstrip(),
        ]

        linked = SKILL_AGENTS.get(name, [])
        if linked:
            parts += [
                "",
                "---",
                "",
                "## 역할 정의",
                "",
                "이 플랫폼에는 서브에이전트가 없다. 아래 역할들을 순서대로 **직접 수행**한다.",
                "역할을 나눈 이유는 병렬 실행이 아니라 관점 분리에 있다 —",
                "한 번에 한 역할씩 맡아야 세 렌즈가 서로 섞이지 않는다.",
            ]
            for agent_name in linked:
                if agent_name not in agents:
                    continue
                a_meta, a_body = agents[agent_name]
                parts += [
                    "",
                    "### 역할: {}".format(agent_name),
                    "",
                    "> {}".format(a_meta.get("description", "")),
                    "",
                    _inline_body(a_body, 2).rstrip(),
                ]

        (target / "SKILL.md").write_text("\n".join(parts) + "\n", encoding="utf-8")

    _zip_dir(out, DIST / "claude-desktop-skills-v{}.zip".format(version))
    return out


def build_codex(platform, version):
    """Codex 는 frontmatter 트리거가 없다. description 을 프롬프트 첫 문단으로 올린다."""
    out = DIST / platform
    reset(out)
    prompts = out / "prompts"
    prompts.mkdir()

    skill_lines = []
    for skill_dir, meta, body in iter_skills():
        name = meta.get("name", skill_dir.name)
        desc = meta.get("description", "")
        skill_lines.append("- `/{}` — {}".format(name, desc.split(".")[0]))

        prompt = [
            "# {}".format(name),
            "",
            "**언제 쓰나:** {}".format(desc),
            "",
            "---",
            "",
            body.rstrip(),
        ]
        (prompts / "{}.md".format(name)).write_text("\n".join(prompt) + "\n", encoding="utf-8")
        copy_bundled(skill_dir, prompts)

    agent_lines = []
    for _, a_meta, a_body in iter_agents():
        agent_lines += [
            "",
            "### {}".format(a_meta.get("name", "")),
            "",
            "> {}".format(a_meta.get("description", "")),
            "",
            _inline_body(a_body, 2).rstrip(),
        ]

    agents_md = [
        "# colophon v{} — Codex ({})".format(version, platform),
        "",
        "Python 파일 하나를 함수 단위로 개념 / 문법 / 로직 세 렌즈로 리뷰해 학습자에게 전달한다.",
        "",
        "## 프롬프트",
        "",
        "`prompts/` 의 파일을 커스텀 프롬프트로 등록해 쓴다.",
        "",
    ] + skill_lines + [
        "",
        "## 역할",
        "",
        "Codex 에는 서브에이전트가 없다. 아래 역할을 **한 번에 하나씩** 맡아 순서대로 수행한다.",
        "역할 분리의 목적은 병렬 실행이 아니라 관점 분리다 — 섞으면 세 렌즈가 하나로 뭉개진다.",
    ] + agent_lines

    (out / "AGENTS.md").write_text("\n".join(agents_md) + "\n", encoding="utf-8")
    return out


def _inline_body(body, depth):
    """에이전트 본문을 상위 문서에 끼워 넣을 형태로 바꾼다.

    - 본문 맨 앞의 h1 제목은 버린다. 상위 문서가 이미 '## 역할: {name}' 헤딩을 달기 때문에,
      남겨두면 같은 제목이 두 줄 연속으로 나온다.
    - 남은 제목은 depth 만큼 낮춰 상위 문서의 계층 아래로 들어가게 한다.
    - 코드 펜스 안의 '#' 는 마크다운 제목이 아니라 예시 내용이므로 건드리지 않는다.
    """
    lines = body.split("\n")
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines = lines[1:]

    out = []
    fenced = False
    for line in lines:
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("#"):
            line = "#" * depth + line
        out.append(line)
    return "\n".join(out)


def _zip_dir(src, dest):
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(src.rglob("*")):
            if path.is_file():
                # zip 엔트리 경로는 항상 '/' 구분자다. Windows 에서 빌드해도 같은 zip 이 나와야 한다.
                zf.write(path, path.relative_to(src).as_posix())


def main():
    parser = argparse.ArgumentParser(description="colophon 멀티플랫폼 빌드")
    parser.add_argument("--platform", choices=PLATFORMS, help="하나만 빌드 (생략 시 전체)")
    parser.add_argument("--check", action="store_true", help="빌드하지 않고 소스 검증만")
    args = parser.parse_args()

    version = read_version()

    problems = []
    for skill_dir, meta, _ in iter_skills():
        for key in ("name", "description"):
            value = meta.get(key, "")
            if not value:
                problems.append("skills/{}/SKILL.md: frontmatter '{}' 누락".format(skill_dir.name, key))
            elif value[0] in "|>&*":
                # 블록 스칼라·앵커는 이 빌더의 한 줄 파서가 뭉갠다.
                # 조용히 뭉개진 값이 4개 플랫폼에 그대로 실리느니 빌드를 세운다.
                problems.append(
                    "skills/{}/SKILL.md: '{}' 값이 '{}' 로 시작 — 한 줄 값만 지원한다".format(
                        skill_dir.name, key, value[0]
                    )
                )
        if meta.get("name") and meta["name"] != skill_dir.name:
            problems.append(
                "skills/{}: frontmatter name '{}' 이 디렉토리명과 다름".format(skill_dir.name, meta["name"])
            )
    for path, meta, _ in iter_agents():
        for key in ("name", "description", "model"):
            if not meta.get(key):
                problems.append("agents/{}: frontmatter '{}' 누락".format(path.name, key))

    known_agents = {p.stem for p, _, _ in iter_agents()}
    for skill_name, linked in SKILL_AGENTS.items():
        for agent_name in linked:
            if agent_name not in known_agents:
                problems.append("SKILL_AGENTS['{}'] 의 '{}' 에이전트 파일 없음".format(skill_name, agent_name))

    if problems:
        for p in problems:
            print("FAIL  " + p, file=sys.stderr)
        return 1

    if args.check:
        print("OK  소스 검증 통과 (v{})".format(version))
        return 0

    targets = [args.platform] if args.platform else PLATFORMS
    DIST.mkdir(exist_ok=True)
    if args.platform:
        # 부분 빌드에서 버전을 올리면 매니페스트만 새 버전이 되고 나머지 플랫폼 산출물은 구버전에 머문다.
        # 그 상태로 커밋되면 marketplace 가 없는 버전을 가리킨다.
        print("warn  부분 빌드 — 버전 매니페스트는 갱신하지 않는다. 배포 전 전체 빌드 필요.", file=sys.stderr)
    else:
        sync_manifests(version)
    for platform in targets:
        if platform == "claude-code":
            out = build_claude_code(version)
        elif platform == "claude-desktop":
            out = build_claude_desktop(version)
        else:
            out = build_codex(platform, version)
        count = sum(1 for _ in out.rglob("*") if _.is_file())
        print("built  {:<16} {:>3} files  {}".format(platform, count, out.relative_to(ROOT)))

    print("\ncolophon v{} → {} platform(s)".format(version, len(targets)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
