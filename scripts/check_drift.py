#!/usr/bin/env python3
"""check_drift.py — Compare a vault against this toolkit.

Two kinds of check, with deliberately different strictness:

  - Scaffolding (CARD_TEMPLATE.md, LINK_VOCABULARY.md, the three skills,
    build_index.py) is copied VERBATIM from the toolkit. These are
    content-checked: identical, differs, or missing. The toolkit is
    canonical; local divergence without a changelog entry is a methodology
    violation.

  - Docs (docs/README.md and the walkthroughs) are rendered per-vault from
    templates and are EXPECTED to be customized (each vault adds its own
    examples). These are PRESENCE-checked only: a docs file the toolkit
    ships should exist in the vault, but its content may legitimately
    diverge, so content is not compared.

Instance files (_config.yaml, CLAUDE.md, README.md, the logs) are rendered
per-vault and are not checked at all.

Usage:
  python scripts/check_drift.py /path/to/vault
  python scripts/check_drift.py /path/to/vault --diff   # show scaffolding diffs

Exit codes: 0 in sync, 1 drift detected (scaffolding differs/missing, or a
docs file is missing), 2 argument error.
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TOOLKIT_ROOT = Path(__file__).resolve().parent.parent
SCAFFOLDING = TOOLKIT_ROOT / "scaffolding"
TEMPLATES = TOOLKIT_ROOT / "templates"

# Verbatim-tracked: (toolkit path under scaffolding/, vault path under root)
TRACKED = [
    ("CARD_TEMPLATE.md", "CARD_TEMPLATE.md"),
    ("LINK_VOCABULARY.md", "LINK_VOCABULARY.md"),
    ("scripts/build_index.py", "scripts/build_index.py"),
    ("claude-commands/concept-card-generator.md", ".claude/commands/concept-card-generator.md"),
    ("claude-commands/concept-card-reviewer.md", ".claude/commands/concept-card-reviewer.md"),
    ("claude-commands/concept-card-synthesizer.md", ".claude/commands/concept-card-synthesizer.md"),
]

# Presence-tracked: docs the toolkit ships (rendered + customizable per vault).
# Listed as (template path under templates/, vault path under root). Content is
# NOT compared — only whether the vault has the file.
DOCS = [
    ("docs/README.md.template", "docs/README.md"),
    ("docs/walkthroughs/adding-a-card.md.template", "docs/walkthroughs/adding-a-card.md"),
    ("docs/walkthroughs/linking-cards.md.template", "docs/walkthroughs/linking-cards.md"),
    ("docs/walkthroughs/revising-and-promoting-a-card.md.template", "docs/walkthroughs/revising-and-promoting-a-card.md"),
]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Report scaffolding and docs drift between a vault and this toolkit."
    )
    parser.add_argument("vault", type=Path, help="Vault root directory.")
    parser.add_argument("--diff", action="store_true", help="Show unified diffs for differing scaffolding files.")
    args = parser.parse_args()

    if not args.vault.is_dir():
        sys.stderr.write(f"Not a directory: {args.vault}\n")
        sys.exit(2)

    drift = 0

    sys.stdout.write("Scaffolding (verbatim):\n")
    for toolkit_rel, vault_rel in TRACKED:
        toolkit_path = SCAFFOLDING / toolkit_rel
        vault_path = args.vault / vault_rel
        if not toolkit_path.is_file():
            sys.stdout.write(f"  MISSING IN TOOLKIT  {toolkit_rel}\n")
            drift += 1
            continue
        if not vault_path.is_file():
            sys.stdout.write(f"  missing in vault    {vault_rel}\n")
            drift += 1
            continue
        toolkit_text = toolkit_path.read_text(encoding="utf-8")
        vault_text = vault_path.read_text(encoding="utf-8")
        if toolkit_text == vault_text:
            sys.stdout.write(f"  in sync             {vault_rel}\n")
        else:
            sys.stdout.write(f"  DIFFERS             {vault_rel}\n")
            drift += 1
            if args.diff:
                sys.stdout.writelines(
                    difflib.unified_diff(
                        vault_text.splitlines(keepends=True),
                        toolkit_text.splitlines(keepends=True),
                        fromfile=f"vault/{vault_rel}",
                        tofile=f"toolkit/{toolkit_rel}",
                    )
                )

    sys.stdout.write("\nDocs (presence only; content may be customized):\n")
    for template_rel, vault_rel in DOCS:
        template_path = TEMPLATES / template_rel
        vault_path = args.vault / vault_rel
        if not template_path.is_file():
            sys.stdout.write(f"  MISSING IN TOOLKIT  {template_rel}\n")
            drift += 1
        elif vault_path.is_file():
            sys.stdout.write(f"  present             {vault_rel}\n")
        else:
            sys.stdout.write(f"  MISSING in vault    {vault_rel}  (render from templates/{template_rel})\n")
            drift += 1

    if drift:
        sys.stdout.write(
            f"\n{drift} item(s) drifted. Toolkit is canonical for scaffolding: pull the "
            f"toolkit version into the vault, or land a vault improvement in the toolkit "
            f"first, then sync. For a missing docs file, render it from its template.\n"
        )
        sys.exit(1)
    sys.stdout.write("\nAll scaffolding in sync; all docs present.\n")
    sys.exit(0)


if __name__ == "__main__":
    main()
