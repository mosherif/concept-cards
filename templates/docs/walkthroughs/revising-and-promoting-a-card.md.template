# Walkthrough: Revising and promoting a card

The long tail of curation: keeping a card current, moving it through its status lifecycle, and retiring it when superseded. Assumes you have read `../README.md` and the status lifecycle in `../../CARD_TEMPLATE.md` §6.

```
draft ──(human review)──► stable ──(reviewer flag)──► needs-review ──(rework)──► stable
                            │
                            └──(superseded)──► deprecated  (kept; never deleted)
```

---

## A. Revising a card's content

Edit the body directly. The decision that matters is whether to bump `version`:

- **Bump `version` (+1)** when the card's *thesis* changes — its central claim or dominant framing. A major rewrite that changes what the card argues warrants a bump.
- **Do not bump** for typo fixes, formatting, link additions, source additions, or example additions that don't change the thesis.

Git carries the file-level history of every edit; `version` carries the *semantic* history. They are decoupled by design (D4). If a review confirmed the card is still current, update `last_reviewed` to today even if nothing else changed. If the card is `stable`, append a `changelog.md` entry for a thesis-level revision.

A slug is **never** changed (D6). If a slug is wrong, the only remedy is a new card plus `superseded-by` — see section D.

---

## B. Promoting `draft → stable`

A card stays `draft` until a human has read it end-to-end and confirms it represents understanding worth committing. Run the promotion gate:

```
/concept-card-reviewer --promote cards/{slug}.md
```

The card passes only if **all** hold (reviewer Step 6):

1. Zero ERRORs.
2. No `## Generator notes` or `## Proposed additional links` appendix sections remain.
3. Every slug in `links` exists as a card — no forward references, even documented ones.
4. Status is currently `draft` or `needs-review`.

On **APPROVED**, apply the changes the reviewer instructs:

1. Remove the appendix sections (`## Generator notes`, `## Proposed additional links`). Integrate any accepted proposed links into frontmatter first (that is a linking change — see the linking walkthrough, including mirrors).
2. Set `status: stable`.
3. Set `last_reviewed` to today.
4. Apply any outstanding symmetry obligations on target cards.
5. Run `python scripts/build_index.py`.
6. Append a `changelog.md` entry.
7. Commit.

On **BLOCKED**, the reviewer lists only the blocking items (ERRORs and unresolved forward references). Resolve them and re-run the gate. Warnings and notes do not block promotion.

---

## C. Status regressions

- **`stable → needs-review`** — set by the reviewer skill when a card drifts from its scaffolding or by a human who spots a problem. Reversible. Rework the card, then re-promote via the gate in section B.
- **`needs-review → stable`** — same promotion gate. There is no shortcut back.

`needs-review` is not a failure state; it is the vault saying "this earned-stable card now needs a fresh human look."

---

## D. Deprecating a card

Deprecation retires a card without destroying it. The successor card must exist first.

1. Author (or identify) the successor card via the normal seed → generator → review flow.
2. On the card being retired, set `status: deprecated` **and** `superseded-by: [successor-slug]` — exactly one slug. The invariant is bidirectional (D11): `deprecated` requires exactly one `superseded-by`, and a non-empty `superseded-by` requires `deprecated`. `build_index.py` enforces both directions.
3. Add a `### Superseded by` annotation in `## Adjacent topics` pointing to the successor and saying, in one line, why.
4. **Do not delete the card.** It is kept for genealogical history and because other cards may still link to it; its `deprecated` status is the signal for readers to follow the `superseded-by` link.
5. Lint, changelog, commit.

A card that is merely outdated in examples but whose thesis still holds is **not** a deprecation candidate — use `needs-review`. A minority view with merit is not deprecated — use `contrast`.

---

## Common gotchas

- **Bumping `version` for a link or typo.** `version` is thesis-only. Over-bumping destroys its meaning as a semantic-change signal.
- **Promoting with appendix sections still present.** `## Generator notes` and `## Proposed additional links` are draft-only and block the gate. Remove them on integration.
- **Deprecating without a successor.** `status: deprecated` with an empty `superseded-by` is an invariant violation. The successor comes first.
- **Deleting a deprecated card.** Never. Other cards may link to it, and it carries history. Retain it.
- **Renaming a slug to "fix" it.** Slugs are immutable (D6). The remedy is a successor card plus supersession, not an in-place rename.
