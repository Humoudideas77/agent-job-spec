#!/usr/bin/env python3
"""Write the job description before the agent gets production access.

Boundaries first. Measurement second. Autonomy last.

Zero dependencies. No network. Python 3 standard library.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED = (
    "may_decide",
    "needs_human",
    "exception_register",
    "stop_conditions",
    "measure_from_day_one",
)
OPTIONAL = ("freeze_permissions",)
ALL_FIELDS = REQUIRED + OPTIONAL

MD_HEADINGS = {
    "may_decide": "May decide",
    "needs_human": "Needs a human",
    "exception_register": "Exception register",
    "stop_conditions": "Stop conditions",
    "measure_from_day_one": "Measure from day one",
    "freeze_permissions": "Freeze permissions (week one)",
}

JSON_NAME = "AGENT_JOB.json"
MD_NAME = "AGENT_JOB.md"


def empty_spec() -> dict:
    return {key: [] for key in ALL_FIELDS}


def spec_to_markdown(spec: dict) -> str:
    lines = [
        "# Agent job",
        "",
        "Write this before the agent gets production access.",
        "",
        "> Boundaries first. Measurement second. Autonomy last.",
        "",
    ]
    for key in ALL_FIELDS:
        heading = MD_HEADINGS[key]
        lines.append(f"## {heading}")
        lines.append("")
        items = spec.get(key) or []
        if items:
            for item in items:
                lines.append(f"- {item}")
        else:
            lines.append("- ")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def parse_markdown_list(md: str, heading: str) -> list:
    marker = f"## {heading}"
    if marker not in md:
        return []
    after = md.split(marker, 1)[1]
    # stop at next ##
    body = after.split("\n## ", 1)[0]
    items = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- "):
            value = s[2:].strip()
            if value:
                items.append(value)
    return items


def markdown_to_spec(md: str) -> dict:
    spec = empty_spec()
    for key in ALL_FIELDS:
        spec[key] = parse_markdown_list(md, MD_HEADINGS[key])
    return spec


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must be a JSON object")
    spec = empty_spec()
    for key in ALL_FIELDS:
        value = data.get(key, [])
        if not isinstance(value, list):
            raise ValueError(f"{key} must be a list")
        spec[key] = [str(x).strip() for x in value if str(x).strip()]
    return spec


def write_pair(directory: Path, spec: dict) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / JSON_NAME).write_text(
        json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (directory / MD_NAME).write_text(spec_to_markdown(spec), encoding="utf-8")


def cmd_init(directory: Path) -> int:
    json_path = directory / JSON_NAME
    md_path = directory / MD_NAME
    if json_path.exists() or md_path.exists():
        print(
            f"Refusing to overwrite existing {JSON_NAME} or {MD_NAME} in {directory}",
            file=sys.stderr,
        )
        return 1
    write_pair(directory, empty_spec())
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print("Fill the lists. Then run: python3 agent_job.py check")
    return 0


EXCEPTION_MARKERS = ("owner:", "deadline:", "fallback:")


def invalid_exception_items(spec: dict) -> list:
    """Each exception needs a named owner, a decision deadline, and a fallback.

    Format: "exception -> owner: Name; deadline: same day; fallback: manual path"
    An unnamed human is where week-one agents go to wait.
    """
    invalid = []
    for item in spec.get("exception_register") or []:
        lowered = item.lower()
        if any(marker not in lowered for marker in EXCEPTION_MARKERS):
            invalid.append(item)
    return invalid


def missing_fields(spec: dict) -> list:
    missing = []
    for key in REQUIRED:
        if not spec.get(key):
            missing.append(key)
    return missing


def cmd_check(directory: Path) -> int:
    json_path = directory / JSON_NAME
    md_path = directory / MD_NAME
    errors = []

    if not json_path.exists():
        errors.append(f"missing {JSON_NAME}")
    if not md_path.exists():
        errors.append(f"missing {MD_NAME}")
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        print(
            "Run: python3 agent_job.py init",
            file=sys.stderr,
        )
        return 1

    try:
        json_spec = load_json(json_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot read {JSON_NAME}: {exc}", file=sys.stderr)
        return 1

    md_spec = markdown_to_spec(md_path.read_text(encoding="utf-8"))

    for key in REQUIRED:
        if json_spec[key] != md_spec[key]:
            errors.append(
                f"{key}: JSON and markdown do not match "
                f"(json={json_spec[key]!r}, md={md_spec[key]!r})"
            )

    for key in missing_fields(json_spec):
        errors.append(f"{key} is empty — write at least one item before production")

    for item in invalid_exception_items(json_spec):
        errors.append(
            "exception_register item needs owner:, deadline:, and fallback: "
            f"(got {item!r})"
        )

    if errors:
        print("FAIL: agent job is not production-ready", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        "PASS: boundaries, human gates, exception register, stop conditions, "
        "and day-one metrics are written."
    )
    if not json_spec.get("freeze_permissions"):
        print("note: freeze_permissions is empty (optional, recommended for week one)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="agent-job",
        description=(
            "Write the job description before the agent gets production access. "
            "Fails CI if required lists are empty."
        ),
    )
    sub = p.add_subparsers(dest="command", required=True)

    init_p = sub.add_parser("init", help="write empty AGENT_JOB.md + AGENT_JOB.json")
    init_p.add_argument("path", nargs="?", default=".", help="directory (default: cwd)")

    check_p = sub.add_parser(
        "check",
        help="exit 0 if required lists are filled and markdown matches JSON",
    )
    check_p.add_argument("path", nargs="?", default=".", help="directory (default: cwd)")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    directory = Path(args.path).expanduser().resolve()
    if args.command == "init":
        return cmd_init(directory)
    if args.command == "check":
        return cmd_check(directory)
    return 2


if __name__ == "__main__":
    sys.exit(main())
