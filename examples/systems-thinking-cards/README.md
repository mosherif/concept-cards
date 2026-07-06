# Concept Cards — systems-thinking-cards

A self-generating, versioned concept library. This vault holds **systems-thinking** concepts as structured cards with typed cross-links, generated and curated by AI agents under human review.

> Concept cards for systems thinking: stocks, flows, feedback, and the archetypes built from them.

The vault is one instance of the Concept Cards system, instanced from the toolkit at `../.. (this repository)` on 2026-07-06. Other vaults hold concepts for other domains; cross-vault links connect structural analogs across domains.

---

## Quick orientation

If you are **a human reader**:

1. Browse `cards/` directly. Each card is a self-contained markdown file with a one-line definition, summary, deep-dive, examples, pitfalls, adjacent topics, and sources.
2. After running `scripts/build_index.py`, see `_index.md` for a summary table and `_orphans.md` for under-connected cards.

If you are **an AI agent**, start with `CLAUDE.md`. It locks vocabulary, names the eleven non-negotiable design decisions (D1–D11), specifies the three logs and their formats, and explicitly documents when to push back rather than absorb implementation pressure silently.

---

## Repository layout

```
systems-thinking-cards/
├── CLAUDE.md                              ← agent project instructions
├── README.md                              ← this file
├── CARD_TEMPLATE.md                       ← card structure spec
├── LINK_VOCABULARY.md                     ← typed-link semantics
├── _config.yaml                           ← vault identity + thresholds + tag conventions
├── changelog.md                           ← stable-artifact changes (append-only)
├── issues-log.md                          ← open questions + resolutions (append-only)
├── frictions-log.md                       ← empirical pain (append-only)
├── _index.md                              ← (auto-generated) card index summary
├── _index.json                            ← (auto-generated) machine-readable index
├── _orphans.md                            ← (auto-generated) orphans + violations
├── cards/                                 ← canonical concept cards
├── docs/                                  ← human-facing user guide
├── proposals/                             ← agent-generated proposals (require human review)
│   ├── reviews/                           ← per-card freshness reviews
│   ├── syntheses/                         ← whole-vault structural reviews
│   └── new-cards/                         ← seed candidates queued for generation
└── scripts/
    └── build_index.py                     ← regenerate _index.* and _orphans.md
```

Run the index/lint script after any change to `cards/`:

```
python scripts/build_index.py
```

It exits non-zero if structural violations are detected. Use `--check-only` to lint without writing (for pre-commit hooks).

---

## How cards are produced

The producer-side workflow is **strict-mode**: a card never originates inside the host conversation that surfaced the concept.

1. In any conversation, when a concept worth committing to the library surfaces, the user invokes the `concept-card-seed` skill.
2. That skill produces a **seed artifact** — a self-contained markdown file with metadata, justification, framing, and expected links. It does **not** produce the card itself.
3. The user drops the seed into this vault's `proposals/new-cards/` inbox (or passes it inline).
4. The `concept-card-generator` skill reads the seed, reads existing cards, and produces exactly one draft card with verbatim seed preservation.
5. The human reviews the diff and commits.

---

## Status

- **Phase:** bootstrap (as of 2026-07-06). See `CLAUDE.md`.
- **Cards:** 0. See `_index.md` for the latest summary once cards exist.
- **Open issues:** see `issues-log.md`.
