#!/usr/bin/env python3
"""Build the ZIP for OpenAI's plugin submission portal (ChatGPT and Codex).

The package is the portable Agent Plugins layout:

    plugin.json   openai/plugin.json (listing, review cases, release notes)
    mcp.json      openai/mcp.json (remote server + OAuth with CIMD)
    skills/       copied from plugins/mentionbird/skills, the same skills
                  the Claude plugin ships
    assets/       logo.png and icon.png, both from assets/logo.png

Two wording changes are made to the skill copies, never to the source:

- "the MentionBird connector" becomes "the MentionBird tools", since
  OpenAI asks for provider-neutral skill text;
- links tagged utm_source=claude-plugin are tagged utm_source=chatgpt-plugin.

Usage: python3 scripts/build_openai_package.py [output.zip]
Default output: dist/mentionbird-openai-<version>.zip
"""

import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "mentionbird" / "skills"
LOGO = ROOT / "assets" / "logo.png"

# (pattern, replacement), applied in order; \s+ keeps the source's line breaks.
REWRITES = [
    (r"the MentionBird connector(\s+)is(\s+)available", r"the MentionBird tools\1are\2available"),
    (r"the rest(\s+)of the MentionBird connector", r"the rest\1of MentionBird's tools"),
    (r"the MentionBird connector", "the MentionBird tools"),
    (r"utm_source=claude-plugin", "utm_source=chatgpt-plugin"),
]

# Public submission limits from developers.openai.com/plugins/deploy/submission
LIMITS = {"displayName": 30, "shortDescription": 30, "longDescription": 4000, "developerName": 80}
CATEGORIES = {
    "Productivity", "Creativity", "Developer Tools", "Business & Operations",
    "Data & Analytics", "Communication", "Education & Research", "Security",
    "Finance", "Healthcare", "Travel", "Entertainment", "Other",
}


def check(manifest: dict, mcp: dict) -> None:
    errors = []
    if len(manifest["name"]) > 64:
        errors.append("name over 64 characters")
    if len(manifest.get("keywords", [])) > 25:
        errors.append("more than 25 keywords")
    ext = manifest["extensions"]["com.openai"]
    ui = ext["interface"]
    for field, limit in LIMITS.items():
        if len(ui[field]) > limit:
            errors.append(f"{field} is {len(ui[field])} characters, limit {limit}")
    if ui["category"] not in CATEGORIES:
        errors.append(f"unknown category {ui['category']!r}")
    for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        if not ui.get(field, "").startswith("https://"):
            errors.append(f"{field} missing or not HTTPS")
    prompts = ui.get("defaultPrompt", [])
    if len(prompts) > 3 or any(len(p) > 128 or "@" in p for p in prompts):
        errors.append("defaultPrompt: at most 3, 128 characters each, no @mentions")
    if len(set(prompts)) != len(prompts):
        errors.append("defaultPrompt entries must be unique")
    if len(ui.get("capabilities", [])) > 20 or any(len(c) > 120 for c in ui.get("capabilities", [])):
        errors.append("capabilities: at most 20, 120 characters each")
    cases = ext.get("review", {}).get("test_cases", {})
    if len(cases.get("positive", [])) != 5 or len(cases.get("negative", [])) != 3:
        errors.append("review needs exactly 5 positive and 3 negative test cases")
    for case in cases.get("positive", []):
        for field in ("description", "prompt", "tools_triggered", "expected_behavior"):
            if not case.get(field):
                errors.append(f"positive case missing {field}: {case.get('prompt')!r}")
    for name, server in mcp["mcpServers"].items():
        if server.get("headers"):
            errors.append(f"{name}: public submission rejects server headers")
        auth = server.get("extensions", {}).get("com.openai", {}).get("auth", {})
        if auth.get("type") != "oauth":
            errors.append(f"{name}: auth.type must be oauth for this server")
        for field in ("authorizationUrl", "tokenUrl"):
            if not auth.get(field, "").startswith("https://"):
                errors.append(f"{name}: auth.{field} missing or not HTTPS")
    if errors:
        sys.exit("Package check failed:\n- " + "\n- ".join(errors))


def main() -> None:
    manifest = json.loads((ROOT / "openai" / "plugin.json").read_text())
    mcp = json.loads((ROOT / "openai" / "mcp.json").read_text())
    check(manifest, mcp)

    out = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        ROOT / "dist" / f"mentionbird-openai-{manifest['version']}.zip"
    )
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        pkg = Path(tmp) / "mentionbird"
        shutil.copytree(SKILLS, pkg / "skills")
        for path in (pkg / "skills").rglob("*.md"):
            text = path.read_text()
            for pattern, replacement in REWRITES:
                text = re.sub(pattern, replacement, text)
            path.write_text(text)
        (pkg / "assets").mkdir()
        shutil.copy(LOGO, pkg / "assets" / "logo.png")
        shutil.copy(LOGO, pkg / "assets" / "icon.png")
        shutil.copy(ROOT / "openai" / "plugin.json", pkg / "plugin.json")
        shutil.copy(ROOT / "openai" / "mcp.json", pkg / "mcp.json")

        leftover = [
            str(p.relative_to(pkg))
            for p in pkg.rglob("*.md")
            if re.search(r"claude-plugin|MentionBird\s+connector", p.read_text())
        ]
        if leftover:
            sys.exit(f"Claude-specific wording left in: {', '.join(leftover)}")

        out.unlink(missing_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(pkg.rglob("*")):
                if path.is_file():
                    zf.write(path, path.relative_to(pkg))
    print(out)


if __name__ == "__main__":
    main()
