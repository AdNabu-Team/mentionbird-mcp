#!/usr/bin/env python3
"""Check that every manifest in this repository carries the same version.

The version is repeated in six places:

    plugins/mentionbird/.claude-plugin/plugin.json   version
    .claude-plugin/marketplace.json                  plugins[name=mentionbird].version
    server.json                                      version
    .cursor-plugin/plugin.json                       version
    openai/plugin.json                               version
    gemini-extension.json                            version

The marketplace entry is found by its name, not its position, so other
plugins can be listed before it. It must appear exactly once.

Exits 0 when all six agree. Exits 1 and lists every file, field and value
when they differ, or when a file, field or the mentionbird marketplace
entry is missing.

Usage: python3 scripts/check_versions.py
Tests: python3 -m unittest discover scripts
"""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Named:
    """Key that selects the one object in a list whose "name" is `name`."""

    name: str


# (file relative to the repository root, keys leading to the version string)
FIELDS = [
    ("plugins/mentionbird/.claude-plugin/plugin.json", ("version",)),
    (".claude-plugin/marketplace.json", ("plugins", Named("mentionbird"), "version")),
    ("server.json", ("version",)),
    (".cursor-plugin/plugin.json", ("version",)),
    ("openai/plugin.json", ("version",)),
    ("gemini-extension.json", ("version",)),
]


def label(keys: tuple) -> str:
    """Render keys as a path, e.g. plugins[name=mentionbird].version."""
    parts = []
    for key in keys:
        if isinstance(key, Named):
            parts.append(f"[name={key.name}]")
        elif isinstance(key, int):
            parts.append(f"[{key}]")
        else:
            parts.append(f".{key}")
    return "".join(parts).lstrip(".")


def pick(items: object, key: Named, where: str) -> dict:
    """Return the one object in `items` named `key.name`, or raise ValueError."""
    if not isinstance(items, list):
        raise ValueError(f"{where} is not a list")
    matches = [i for i in items if isinstance(i, dict) and i.get("name") == key.name]
    if not matches:
        raise ValueError(f'no {where} entry with name "{key.name}"')
    if len(matches) > 1:
        raise ValueError(f'{len(matches)} {where} entries with name "{key.name}"')
    return matches[0]


def read(root: Path, file: str, keys: tuple) -> str:
    """Return the version string at `keys` in `root / file`, or raise ValueError."""
    try:
        value = json.loads((root / file).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError("file not found") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from None
    for depth, key in enumerate(keys):
        if isinstance(key, Named):
            value = pick(value, key, label(keys[:depth]))
            continue
        try:
            value = value[key]
        except (KeyError, IndexError, TypeError):
            raise ValueError("field not found") from None
    if not isinstance(value, str):
        raise ValueError(f"not a string: {value!r}")
    return value


def main(root: Path = ROOT) -> int:
    """Check the version fields under `root`; print the result and return the exit code."""
    rows, versions, unreadable = [], set(), False
    for file, keys in FIELDS:
        try:
            value = read(root, file, keys)
            versions.add(value)
        except ValueError as exc:
            value, unreadable = f"({exc})", True
        rows.append((file, label(keys), value))

    if not unreadable and len(versions) == 1:
        print(f"All {len(rows)} version fields are {versions.pop()}")
        return 0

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
    print(f"Version check failed: {'; '.join(reasons)}.\n{table}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
