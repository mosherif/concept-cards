# Walkthrough: Adding a card

The primary intake workflow. A concept earns durable space, a seed is produced, the generator turns it into a draft card, and a human reviews and commits. Assumes you have read `../README.md` and the vault root's `../../CLAUDE.md`.

---

## Step 1 — A concept earns durable space

In any conversation, a systems-thinking concept comes up that recurs across cases, names a real tension, or carries a non-obvious failure mode. Committing it is a **deliberate human decision** (D2), not an agent-detected pattern. If you are unsure whether it earns a card, it usually does not yet — defer until you are sure. This vault is for settled, recurring concepts, not speculative or single-use ideas.

---

## Step 2 — Produce a seed

Invoke `/concept-card-seed` with a brief description. It produces a self-contained seed artifact — `slug`, `title`, `domain`, `framing`, `justification`, `angle`, `expected_links`, and provenance. Per strict mode (D1), it produces **only** the seed, no inline summary of the concept. (If a seed is authored by hand or proposed by a synthesizer pass, that is equally valid input.)

---

## Step 3 — Get the seed to the vault

Two paths:

- **Inline** — paste the seed YAML directly into a Claude Code session in this vault.
- **Inbox** — save it to `../../proposals/new-cards/{slug}.md`. It will appear in `_index.md`'s "Pending seeds" section on the next `build_index.py` run, ready to pick up later. Preferred when you are not generating immediately.

---

## Step 4 — Generate

```
/concept-card-generator proposals/new-cards/{slug}.md
```

(or with inline YAML). The skill produces **exactly one card** in `../../cards/`. If `expected_links` names slugs that don't exist, they are recorded as forward references and surfaced in `## Generator notes` — **not** authored as companion cards (D2). Symmetric-link obligations to existing cards are surfaced, **not** silently mirrored (D10). The verbatim seed is preserved in the card's `seed.prompt` (D9).

If invoked on a file inside `proposals/new-cards/`, the seed is then consumed: moved to `_consumed/` when `_config.yaml` has `system.phase: testing`, deleted when `stable`. Inline invocations skip this — provenance lives only in `seed.prompt`.

---

## Step 5 — Review the draft

Read the card and its Generator notes. Attend to:

- **Forward references** — slugs in `links` without cards. Permitted on `draft`. Each is a candidate future seed.
- **Symmetry obligations** — existing cards needing a mirror `contrast`/`see-also`. Apply them now (see the linking walkthrough).
- **Link-type promotions** — where the generator chose a more specific type than the seed's default. Ratify or revert.
- **Conflicts and issues-log entries** — if a push-back trigger fired, the skill appended to `issues-log.md`. Read it; it is an open decision for you.

---

## Step 6 — Index and commit

Apply mirror updates, run `python scripts/build_index.py`, fix any violations, append a `changelog.md` entry, and commit. The agent does not commit — the human reviews the diff and commits (D7). One logical change per commit; stage the new card, any mirror edits, the seed move, the regenerated index, and the changelog entry together.

---

## Common gotchas

- **Forgetting the mirror update** on a symmetric link → `asymmetric_link` violation.
- **Treating Generator notes as content** — they are draft-only and removed at promotion.
- **Authoring companion cards** to satisfy forward references — the generator doesn't, and neither should you silently. Each card is its own deliberate seed.
- **Skipping `build_index.py`** — the index lags and violations go unnoticed.
