#!/usr/bin/env python3
"""new_vault.py — Instance a new Concept Cards vault from this toolkit.

Creates the full vault skeleton at the target path:

  - Verbatim scaffolding copied from `scaffolding/`:
      CARD_TEMPLATE.md, LINK_VOCABULARY.md,
      .claude/commands/{generator,reviewer,synthesizer}.md,
      scripts/build_index.py
  - Instance files rendered from `templates/` with {{PLACEHOLDER}}
    substitution:
      _config.yaml, CLAUDE.md, README.md,
      changelog.md, issues-log.md, frictions-log.md, .gitignore
  - Empty working directories:
      cards/, proposals/{new-cards/_consumed,reviews,syntheses}/,
      docs/walkthroughs/
  - A fresh git repository (unless --no-git). Nothing is committed —
    per D7, the human reviews and commits.

Usage:
  python scripts/new_vault.py /path/to/new-vault \\
      --name systems-thinking-cards \\
      --domain systems-thinking \\
      --description "Concept cards for systems thinking and causal structure."

Exit codes: 0 success, 2 argument/target error.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

TOOLKIT_ROOT = Path(__file__).resolve().parent.parent
SCAFFOLDING = TOOLKIT_ROOT / "scaffolding"
TEMPLATES = TOOLKIT_ROOT / "templates"

# (source in scaffolding/, destination relative to vault root)
SCAFFOLDING_FILES = [
    ("CARD_TEMPLATE.md", "CARD_TEMPLATE.md"),
    ("LINK_VOCABULARY.md", "LINK_VOCABULARY.md"),
    ("scripts/build_index.py", "scripts/build_index.py"),
    ("claude-commands/concept-card-generator.md", ".claude/commands/concept-card-generator.md"),
    ("claude-commands/concept-card-reviewer.md", ".claude/commands/concept-card-reviewer.md"),
    ("claude-commands/concept-card-synthesizer.md", ".claude/commands/concept-card-synthesizer.md"),
]

# (template path relative to templates/, destination relative to vault root)
TEMPLATE_FILES = [
    ("_config.yaml.template", "_config.yaml"),
    ("CLAUDE.md.template", "CLAUDE.md"),
    ("README.md.template", "README.md"),
    ("changelog.md.template", "changelog.md"),
    ("issues-log.md.template", "issues-log.md"),
    ("frictions-log.md.template", "frictions-log.md"),
    ("gitignore.template", ".gitignore"),
    ("docs/README.md.template", "docs/README.md"),
    ("docs/walkthroughs/adding-a-card.md.template", "docs/walkthroughs/adding-a-card.md"),
    ("docs/walkthroughs/linking-cards.md.template", "docs/walkthroughs/linking-cards.md"),
    ("docs/walkthroughs/revising-and-promoting-a-card.md.template", "docs/walkthroughs/revising-and-promoting-a-card.md"),
]

EMPTY_DIRS = [
    "cards",
    "proposals/new-cards/_consumed",
    "proposals/reviews",
    "proposals/syntheses",
]


def slug_ok(value: str) -> bool:
    return bool(value) and all(c.islower() or c.isdigit() or c == "-" for c in value)


def render(text: str, mapping: dict) -> str:
    for key, value in mapping.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Instance a new Concept Cards vault from this toolkit."
    )
    parser.add_argument("target", type=Path, help="Directory to create the vault in.")
    parser.add_argument("--name", required=True, help="Vault name (kebab-case), e.g. systems-thinking-cards.")
    parser.add_argument("--domain", required=True, help="Domain string carried by every card, e.g. systems-thinking.")
    parser.add_argument("--description", required=True, help="One-to-three sentence description of the vault's domain.")
    parser.add_argument("--date", default=None, help="Bootstrap date YYYY-MM-DD (default: today).")
    parser.add_argument("--no-git", action="store_true", help="Skip git init.")
    args = parser.parse_args()

    if not slug_ok(args.name):
        sys.stderr.write(f"--name must be kebab-case ASCII: {args.name!r}\n")
        sys.exit(2)
    if not slug_ok(args.domain):
        sys.stderr.write(f"--domain must be kebab-case ASCII: {args.domain!r}\n")
        sys.exit(2)

    target: Path = args.target
    if target.exists() and any(target.iterdir()):
        sys.stderr.write(f"Target exists and is not empty: {target}\n")
        sys.exit(2)

    mapping = {
        "VAULT_NAME": args.name,
        "DOMAIN": args.domain,
        "DESCRIPTION": args.description,
        "DATE": args.date or date.today().isoformat(),
        "TOOLKIT_PATH": str(TOOLKIT_ROOT),
    }

    for d in EMPTY_DIRS:
        (target / d).mkdir(parents=True, exist_ok=True)
        # .gitkeep so empty working directories survive the initial commit
        (target / d / ".gitkeep").touch()

    for src, dst in SCAFFOLDING_FILES:
        src_path = SCAFFOLDING / src
        if not src_path.is_file():
            sys.stderr.write(f"Toolkit scaffolding file missing: {src_path}\n")
            sys.exit(2)
        dst_path = target / dst
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, dst_path)

    for src, dst in TEMPLATE_FILES:
        src_path = TEMPLATES / src
        if not src_path.is_file():
            sys.stderr.write(f"Toolkit template missing: {src_path}\n")
            sys.exit(2)
        text = render(src_path.read_text(encoding="utf-8"), mapping)
        leftover = [ln for ln in text.splitlines() if "{{" in ln and "}}" in ln]
        if leftover:
            sys.stderr.write(f"Unrendered placeholder in {src}: {leftover[0].strip()}\n")
            sys.exit(2)
        dst_path = target / dst
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst_path.write_text(text, encoding="utf-8")

    if not args.no_git:
        subprocess.run(["git", "init", "-q"], cwd=target, check=True)

    sys.stdout.write(
        f"Vault '{mapping['VAULT_NAME']}' created at {target}\n"
        f"  domain: {mapping['DOMAIN']}\n"
        f"  scaffolding: {len(SCAFFOLDING_FILES)} files copied, "
        f"{len(TEMPLATE_FILES)} rendered from templates\n"
        f"  git: {'skipped' if args.no_git else 'initialized (nothing committed — review and commit yourself, per D7)'}\n"
        f"Next steps:\n"
        f"  1. Review _config.yaml — add tag_conventions for the domain.\n"
        f"  2. Register cross-vault links in both vaults' _config.yaml if needed.\n"
        f"  3. python scripts/build_index.py  (from the vault root)\n"
        f"  4. Make the initial commit.\n"
    )


if __name__ == "__main__":
    main()
