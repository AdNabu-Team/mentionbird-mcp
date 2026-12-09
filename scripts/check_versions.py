#!/usr/bin/env python3
"""Check that every manifest in this repository carries the same version.

The version is repeated in six places:

    plugins/mentionbird/.claude-plugin/plugin.json   version
    .claude-plugin/marketplace.json                  plugins[0].version
    server.json                                      version
    .cursor-plugin/plugin.json                       version
    openai/plugin.json                               version
    gemini-extension.json                            version

Exits 0 when all six agree. Exits 1 and lists every file, field and value
when they differ, or when a file or field is missing.

Usage: python3 scripts/check_versions.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (file relative to the repository root, keys leading to the version string)
FIELDS = [
    ("plugins/mentionbird/.claude-plugin/plugin.json", ("version",)),
    (".claude-plugin/marketplace.json", ("plugins", 0, "version")),
    ("server.json", ("version",)),
    (".cursor-plugin/plugin.json", ("version",)),
    ("openai/plugin.json", ("version",)),
    ("gemini-extension.json", ("version",)),
]


def label(keys: tuple) -> str:
    text = "".join(f"[{k}]" if isinstance(k, int) else f".{k}" for k in keys)
    return text.lstrip(".")


def read(file: str, keys: tuple) -> str:
    """Return the version string at `keys` in `file`, or raise ValueError."""
    try:
        value = json.loads((ROOT / file).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError("file not found") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from None
    for key in keys:
        try:
            value = value[key]
        except (KeyError, IndexError, TypeError):
            raise ValueError("field not found") from None
    if not isinstance(value, str):
        raise ValueError(f"not a string: {value!r}")
    return value


def main() -> None:
    rows, versions, unreadable = [], set(), False
    for file, keys in FIELDS:
        try:
            value = read(file, keys)
            versions.add(value)
        except ValueError as exc:
            value, unreadable = f"({exc})", True
        rows.append((file, label(keys), value))

    if not unreadable and len(versions) == 1:
        print(f"All {len(rows)} version fields are {versions.pop()}")
        return

    reasons = []
    if unreadable:
        reasons.append("a file or field is missing or unreadable")
    if len(versions) > 1:
        reasons.append(f"{len(versions)} different versions found")
    file_width = max(len(file) for file, _, _ in rows)
    field_width = max(len(field) for _, field, _ in rows)
    table = "\n".join(
        f"  {file:<{file_width}}  {field:<{field_width}}  {value}"
        for file, field, value in rows
    )
    sys.exit(f"Version check failed: {'; '.join(reasons)}.\n{table}")


if __name__ == "__main__":
    main()
