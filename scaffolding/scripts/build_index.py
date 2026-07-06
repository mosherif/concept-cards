#!/usr/bin/env python3
"""build_index.py — Vault index regenerator and structural linter.

Walks `cards/`, parses YAML frontmatter, and emits three artifacts at the
vault root:

  - `_index.md`     — human-readable summary (cards table + stats)
  - `_index.json`   — machine-readable; flat list + adjacency + stats + violations
  - `_orphans.md`   — orphan cards + violation details

Runs structural lint per LINK_VOCABULARY.md §9. The reviewer skill (later)
handles deeper semantic checks; this script handles cheap structural ones:

  - self-link        : a card naming its own slug in any link field
  - dangling_link    : a non-draft card naming a slug that does not exist
                       (draft cards may carry forward references)
  - asymmetric_link  : `contrast` / in-vault `see-also` not mirrored
  - deprecation      : status=deprecated must have exactly one superseded-by;
                       superseded-by present requires status=deprecated
  - missing_link_keys: all six link type keys must be present (empty lists, not omitted)
  - filename_slug_mismatch : filename stem must equal the slug field
  - seed_prompt_drift: a card's live `links` omits a slug declared in
                       seed.prompt's expected_links (handles both typed-dict
                       and flat-list shapes; unparseable seed.prompt is
                       silently skipped — the reviewer skill catches that)

Exit codes:
  0 — index regenerated, no violations
  1 — violations detected (index is still regenerated unless --check-only)
  2 — argument or I/O error

Usage:
  python scripts/build_index.py
  python scripts/build_index.py --vault-root /path/to/vault
  python scripts/build_index.py --check-only      # for pre-commit hook
  python scripts/build_index.py --quiet

Locked design baseline: see `issues-log.md` 2026-05-02 entry on
`scripts/build_index.py` design open questions.

Dependencies: pyyaml (`pip install pyyaml`).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write(
        "build_index.py requires pyyaml. Install with: pip install pyyaml\n"
    )
    sys.exit(2)


FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
SEED_YAML_RE = re.compile(r"```yaml\n(.*?)\n```", re.DOTALL)

LINK_TYPES = (
    "prerequisite",
    "specialization",
    "contrast",
    "application-of",
    "superseded-by",
    "see-also",
)
SYMMETRIC_LINK_TYPES = ("contrast", "see-also")


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_card(path: Path) -> dict:
    """Parse a card file. Returns frontmatter dict; raises ValueError on malformed input."""
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError(f"{path}: no YAML frontmatter found")
    try:
        meta = yaml.safe_load(match.group(1))
    except yaml.YAMLError as e:
        raise ValueError(f"{path}: YAML parse error: {e}")
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: frontmatter is not a YAML mapping")
    meta["_path"] = str(path)
    return meta


def walk_cards(cards_dir: Path) -> dict:
    """Walk cards_dir; return {slug: frontmatter}. Raises on any malformed card."""
    cards = {}
    for path in sorted(cards_dir.glob("*.md")):
        meta = parse_card(path)
        slug = meta.get("slug")
        if not slug:
            raise ValueError(f"{path}: missing 'slug' field in frontmatter")
        if path.stem != slug:
            raise ValueError(
                f"{path}: filename '{path.stem}.md' does not match slug '{slug}'"
            )
        if slug in cards:
            raise ValueError(
                f"{path}: duplicate slug '{slug}' (also at {cards[slug]['_path']})"
            )
        cards[slug] = meta
    return cards


def parse_seed(path: Path) -> dict | None:
    """Parse a seed file in proposals/new-cards/.
    Extracts the first ```yaml ... ``` block and parses it. Returns None
    silently if the file has no parseable seed YAML — pending-seed listing
    is informational and should not break index generation."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    match = SEED_YAML_RE.search(text)
    if not match:
        return None
    try:
        seed = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    if not isinstance(seed, dict):
        return None
    seed["_path"] = str(path)
    seed["_filename"] = path.name
    return seed


def walk_pending_seeds(seeds_dir: Path) -> list:
    """Walk proposals/new-cards/ for *.md files (top-level only; the
    `_consumed/` subdirectory is excluded). Returns list of seed dicts.
    Missing directory or unparseable files are silently skipped."""
    if not seeds_dir.is_dir():
        return []
    seeds = []
    for path in sorted(seeds_dir.glob("*.md")):
        seed = parse_seed(path)
        if seed and seed.get("slug"):
            seeds.append(seed)
    return seeds


# ---------------------------------------------------------------------------
# Adjacency
# ---------------------------------------------------------------------------

def build_adjacency(cards: dict) -> dict:
    """Build {slug: {out: {type: [slugs]}, in: {type: [slugs]}}} from cards."""
    adjacency = {slug: {"out": {}, "in": {}} for slug in cards}
    # Out-edges
    for slug, meta in cards.items():
        links = meta.get("links") or {}
        for link_type in LINK_TYPES:
            outs = links.get(link_type) or []
            if outs:
                adjacency[slug]["out"][link_type] = list(outs)
    # In-edges (reverse of out-edges, only when target exists in vault)
    for src, data in adjacency.items():
        for link_type, targets in data["out"].items():
            for tgt in targets:
                if tgt in adjacency:
                    adjacency[tgt]["in"].setdefault(link_type, []).append(src)
    return adjacency


# ---------------------------------------------------------------------------
# Lint
# ---------------------------------------------------------------------------

def check_invariants(cards: dict) -> list:
    """Run structural lint per LINK_VOCABULARY.md §9. Returns violation list."""
    violations = []

    for slug, meta in cards.items():
        status = meta.get("status", "draft")
        links = meta.get("links")

        # missing_link_keys: links block must exist and have all six keys
        if links is None:
            violations.append({
                "type": "missing_link_keys",
                "card": slug,
                "detail": f"{slug}: 'links' field is missing or null",
            })
            links = {}
        else:
            missing = [lt for lt in LINK_TYPES if lt not in links]
            if missing:
                violations.append({
                    "type": "missing_link_keys",
                    "card": slug,
                    "detail": f"{slug}: missing link key(s): {', '.join(missing)}",
                })

        # self_link
        for link_type in LINK_TYPES:
            if slug in (links.get(link_type) or []):
                violations.append({
                    "type": "self_link",
                    "card": slug,
                    "link_type": link_type,
                    "detail": f"{slug} references itself in links.{link_type}",
                })

        # dangling_link: non-draft cards must not reference nonexistent slugs
        if status != "draft":
            for link_type in LINK_TYPES:
                for target in (links.get(link_type) or []):
                    if target not in cards:
                        violations.append({
                            "type": "dangling_link",
                            "card": slug,
                            "link_type": link_type,
                            "target": target,
                            "detail": (
                                f"{slug} (status={status}) references nonexistent "
                                f"slug '{target}' in links.{link_type}"
                            ),
                        })

        # deprecation invariant
        superseded_by = links.get("superseded-by") or []
        if status == "deprecated" and len(superseded_by) != 1:
            violations.append({
                "type": "deprecation_invariant",
                "card": slug,
                "detail": (
                    f"{slug}: status=deprecated requires exactly one superseded-by; "
                    f"found {len(superseded_by)}"
                ),
            })
        if status != "deprecated" and superseded_by:
            violations.append({
                "type": "deprecation_invariant",
                "card": slug,
                "detail": (
                    f"{slug}: superseded-by present but status={status}; "
                    "must be 'deprecated'"
                ),
            })

        # asymmetric_link: contrast and in-vault see-also must mirror
        for link_type in SYMMETRIC_LINK_TYPES:
            for target in (links.get(link_type) or []):
                if target not in cards:
                    continue  # forward refs handled by dangling_link rule
                target_links = (cards[target].get("links") or {}).get(link_type) or []
                if slug not in target_links:
                    violations.append({
                        "type": "asymmetric_link",
                        "card": slug,
                        "link_type": link_type,
                        "target": target,
                        "detail": (
                            f"{slug}.links.{link_type} contains '{target}' but "
                            f"{target}.links.{link_type} does not contain '{slug}'"
                        ),
                    })

        # seed_prompt_drift: every slug in seed.prompt's expected_links must
        # appear somewhere in live links (any link type). Cheap structural
        # baseline; the reviewer skill handles semantic forms (link-type
        # promotion notes, Generator-notes-aware downgrade). Per the
        # 2026-05-02 issues-log resolution on live-links-vs-seed-prompt drift.
        # An unparseable seed.prompt is silently skipped here — that case
        # belongs in the reviewer skill where NOTE-level severity exists.
        seed = meta.get("seed") or {}
        prompt_text = seed.get("prompt")
        if isinstance(prompt_text, str):
            try:
                seed_data = yaml.safe_load(prompt_text)
            except yaml.YAMLError:
                seed_data = None
            if isinstance(seed_data, dict):
                expected = seed_data.get("expected_links")
                expected_slugs = set()
                if isinstance(expected, dict):
                    for type_slugs in expected.values():
                        if isinstance(type_slugs, list):
                            expected_slugs.update(
                                s for s in type_slugs if isinstance(s, str)
                            )
                elif isinstance(expected, list):
                    expected_slugs.update(
                        s for s in expected if isinstance(s, str)
                    )
                live_slugs = set()
                for link_type in LINK_TYPES:
                    live_slugs.update(links.get(link_type) or [])
                for missing in sorted(expected_slugs - live_slugs):
                    violations.append({
                        "type": "seed_prompt_drift",
                        "card": slug,
                        "target": missing,
                        "detail": (
                            f"{slug}: seed.prompt expected_links names "
                            f"'{missing}' but it does not appear in live links"
                        ),
                    })

    return violations


def compute_stats(cards: dict) -> dict:
    by_status = Counter(meta.get("status", "draft") for meta in cards.values())
    by_framing = Counter(meta.get("framing", "unknown") for meta in cards.values())
    return {
        "card_count": len(cards),
        "by_status": dict(sorted(by_status.items())),
        "by_framing": dict(sorted(by_framing.items())),
    }


def find_orphans(adjacency: dict) -> list:
    """Cards with zero incoming links of any type."""
    return sorted(
        slug for slug, data in adjacency.items() if not any(data["in"].values())
    )


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def write_index_md(vault_root: Path, vault_meta: dict, cards: dict, stats: dict, violations: list, pending_seeds: list) -> None:
    out = vault_root / "_index.md"
    vault = vault_meta.get("vault", {}) or {}
    lines = [
        f"# Card Index — {vault.get('name', vault_root.name)}",
        "",
        f"_Auto-generated by `scripts/build_index.py` on {_now_iso()}._  ",
        "_Do not edit by hand. Regenerate with `python scripts/build_index.py`._",
        "",
        "## Vault",
        "",
        f"- **Name:** `{vault.get('name', '?')}`",
        f"- **Domain:** `{vault.get('domain', '?')}`",
        f"- **Scaffolding version:** `{vault_meta.get('scaffolding_version', '?')}`",
        "",
        "## Stats",
        "",
        f"- **Cards:** {stats['card_count']}",
        f"- **By status:** " + (", ".join(f"`{k}`={v}" for k, v in stats['by_status'].items()) or "—"),
        f"- **By framing:** " + (", ".join(f"`{k}`={v}" for k, v in stats['by_framing'].items()) or "—"),
        f"- **Pending seeds:** {len(pending_seeds)}",
        f"- **Violations:** {len(violations)}",
        "",
        "## Cards",
        "",
        "| Slug | Title | Framing | Status | Version | Tags |",
        "|------|-------|---------|--------|---------|------|",
    ]
    for slug in sorted(cards):
        meta = cards[slug]
        tags = ", ".join(meta.get("tags") or []) or "—"
        lines.append(
            f"| `{slug}` | {meta.get('title', '?')} | `{meta.get('framing', '?')}` | "
            f"`{meta.get('status', '?')}` | {meta.get('version', '?')} | {tags} |"
        )
    lines.append("")
    lines.append("## Pending seeds")
    lines.append("")
    if pending_seeds:
        lines.append(
            "Seed candidates queued for card generation in `proposals/new-cards/`. "
            "Convert via `/concept-card-generator proposals/new-cards/{filename}`."
        )
        lines.append("")
        lines.append("| Slug | Title | Framing | Authored | File |")
        lines.append("|------|-------|---------|----------|------|")
        for seed in sorted(pending_seeds, key=lambda s: s.get("slug", "")):
            slug = seed.get("slug", "?")
            title = seed.get("title", "?")
            framing = seed.get("framing", "?")
            authored = str(seed.get("generated_at", "?"))
            filename = seed.get("_filename", "?")
            lines.append(
                f"| `{slug}` | {title} | `{framing}` | {authored} | `{filename}` |"
            )
    else:
        lines.append("_None._")
    lines.append("")
    lines.append("## Violations")
    lines.append("")
    if violations:
        lines.append(f"{len(violations)} violation(s) detected. See `_orphans.md` for details.")
    else:
        lines.append("None.")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def write_index_json(vault_root: Path, vault_meta: dict, cards: dict, adjacency: dict, stats: dict, violations: list, pending_seeds: list) -> None:
    out = vault_root / "_index.json"
    vault = vault_meta.get("vault", {}) or {}
    payload = {
        "vault": {
            "name": vault.get("name"),
            "domain": vault.get("domain"),
            "scaffolding_version": vault_meta.get("scaffolding_version"),
            "generated_at": _now_iso(),
        },
        "stats": stats,
        "cards": [
            {
                "slug": slug,
                "title": meta.get("title"),
                "domain": meta.get("domain"),
                "framing": meta.get("framing"),
                "status": meta.get("status"),
                "created": str(meta["created"]) if meta.get("created") else None,
                "last_reviewed": str(meta["last_reviewed"]) if meta.get("last_reviewed") else None,
                "version": meta.get("version"),
                "tags": meta.get("tags") or [],
                "links": {lt: (meta.get("links") or {}).get(lt) or [] for lt in LINK_TYPES},
                "cross_vault": meta.get("cross_vault") or [],
                "sources_count": len(meta.get("sources") or []),
            }
            for slug, meta in sorted(cards.items())
        ],
        "adjacency": {
            slug: {
                "out": {k: list(v) for k, v in data["out"].items()},
                "in": {k: list(v) for k, v in data["in"].items()},
            }
            for slug, data in sorted(adjacency.items())
        },
        "pending_seeds": [
            {
                "slug": seed.get("slug"),
                "title": seed.get("title"),
                "domain": seed.get("domain"),
                "framing": seed.get("framing"),
                "generated_at": str(seed["generated_at"]) if seed.get("generated_at") else None,
                "file": seed.get("_filename"),
            }
            for seed in sorted(pending_seeds, key=lambda s: s.get("slug", ""))
        ],
        "violations": violations,
    }
    out.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")


def write_orphans_md(vault_root: Path, adjacency: dict, violations: list) -> None:
    out = vault_root / "_orphans.md"
    orphans = find_orphans(adjacency)
    lines = [
        "# Orphans and Violations",
        "",
        f"_Auto-generated by `scripts/build_index.py` on {_now_iso()}._  ",
        "_Do not edit by hand. Regenerate with `python scripts/build_index.py`._",
        "",
        "## Orphan cards",
        "",
        "Cards with zero incoming links of any type. Orphans are either "
        "foundational (other cards should link to them) or under-connected. "
        "Each one is worth a synthesizer review when the vault matures.",
        "",
    ]
    if orphans:
        for slug in orphans:
            lines.append(f"- `{slug}`")
    else:
        lines.append("_None._")
    lines.append("")
    lines.append("## Violations")
    lines.append("")
    if violations:
        by_type = defaultdict(list)
        for v in violations:
            by_type[v["type"]].append(v)
        for vtype in sorted(by_type):
            lines.append(f"### `{vtype}` ({len(by_type[vtype])})")
            lines.append("")
            for v in by_type[vtype]:
                lines.append(f"- {v['detail']}")
            lines.append("")
    else:
        lines.append("_None._")
        lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Regenerate vault index files and run structural lint."
    )
    parser.add_argument(
        "--vault-root",
        type=Path,
        default=None,
        help="Vault root directory (default: parent of scripts/)",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Run lint without writing index files (use as pre-commit hook).",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress non-violation output.",
    )
    args = parser.parse_args()

    if args.vault_root is None:
        args.vault_root = Path(__file__).resolve().parent.parent

    cards_dir = args.vault_root / "cards"
    seeds_dir = args.vault_root / "proposals" / "new-cards"
    config_path = args.vault_root / "_config.yaml"

    if not cards_dir.is_dir():
        sys.stderr.write(f"cards/ directory not found at {cards_dir}\n")
        sys.exit(2)
    if not config_path.is_file():
        sys.stderr.write(f"_config.yaml not found at {config_path}\n")
        sys.exit(2)

    try:
        vault_meta = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        sys.stderr.write(f"Failed to parse _config.yaml: {e}\n")
        sys.exit(2)

    try:
        cards = walk_cards(cards_dir)
    except ValueError as e:
        sys.stderr.write(f"{e}\n")
        sys.exit(2)

    adjacency = build_adjacency(cards)
    violations = check_invariants(cards)
    stats = compute_stats(cards)
    pending_seeds = walk_pending_seeds(seeds_dir)

    if not args.check_only:
        write_index_md(args.vault_root, vault_meta, cards, stats, violations, pending_seeds)
        write_index_json(args.vault_root, vault_meta, cards, adjacency, stats, violations, pending_seeds)
        write_orphans_md(args.vault_root, adjacency, violations)

    if not args.quiet:
        mode = "not written (check-only)" if args.check_only else "regenerated"
        sys.stdout.write(
            f"Cards: {stats['card_count']}. "
            f"Pending seeds: {len(pending_seeds)}. "
            f"Violations: {len(violations)}. "
            f"Index files: {mode}.\n"
        )

    if violations:
        if not args.quiet:
            sys.stdout.write("\nViolations:\n")
            for v in violations:
                sys.stdout.write(f"  - [{v['type']}] {v['detail']}\n")
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
