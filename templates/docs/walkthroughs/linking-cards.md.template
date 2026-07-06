# Walkthrough: Linking cards

Typed links are the value of the vault — they turn a folder of notes into a navigable graph. This walkthrough covers adding a link between two existing cards. It assumes you have read `../README.md` and understand the link vocabulary (`../../LINK_VOCABULARY.md`).

A link is added by editing card frontmatter directly. There is no skill for it — linking is a deliberate curatorial act, and the discipline is in doing it completely (type, mirror, annotation, lint) rather than just dropping a slug in a list.

---

## Step 1 — Choose the link type

Six in-vault types, two cross-vault types. Work the decision tree in `../../LINK_VOCABULARY.md` §10:

| Type | `A → B` reads as | Symmetric? |
|------|------------------|-----------|
| `prerequisite` | Understanding B is required to understand A | No |
| `specialization` | A is a narrower form of B | No |
| `contrast` | A and B illuminate each other in opposition | **Yes** |
| `application-of` | A applies B's principle in a specific domain/level | No |
| `superseded-by` | A is retired in favor of B | No |
| `see-also` | related, but no other type fits | **Yes** |

If two types seem to fit, prefer the more specific one. `see-also` is the residual of last resort — more than two or three on one card is a signal the vocabulary is failing, not a default.

---

## Step 2 — Add the link to the source card

Edit the source card's frontmatter, adding the target slug to the right list:

```yaml
links:
  contrast: [target-slug]
```

The target slug must exist as a card in `../../cards/` — unless the source card is `draft`, in which case a forward reference is permitted (record it in `## Generator notes` so it is tracked). A `stable` card may never carry a dangling link.

---

## Step 3 — Satisfy symmetry (for `contrast` and in-vault `see-also`)

These two types are symmetric: the mirror must appear on the target card, in the **same edit session**. If you add `contrast: [B]` to card A, you add `contrast: [A]` to card B now. Leaving it for later produces an `asymmetric_link` lint violation and is a vault invariant breach (D10).

`prerequisite`, `specialization`, `application-of`, and `superseded-by` are directional — no mirror. The reverse direction is discoverable by graph query (`_index.json`'s adjacency block records in-edges).

---

## Step 4 — Annotate in Adjacent topics

Frontmatter records the edge; the `## Adjacent topics` section makes it legible. On each card you touched, add a one-line entry under the right subsection (order: Prerequisites, Specializations, Contrasts, Applications of, Superseded by, See also, Cross-vault):

```
### Contrasts
- [[target-slug]] — {one line on the *relationship*, not the target's content}
```

Annotation discipline: describe the relationship ("B is the opposing stance on the same tradeoff"), not what B says. Keep it under two sentences. Use `[[slug]]` wikilinks for in-vault.

---

## Step 5 — Cross-vault links (if applicable)

To link a card in another vault:

1. Register the target vault in `../../_config.yaml` under `cross_vaults` **first** — an unregistered target is a lint error.
2. Add the entry to the source card's `cross_vault` list (a list of objects, not slugs): `{vault, slug, type}` where `type` is `analog-of` or `see-also`.
3. Annotate in `## Adjacent topics` under `### Cross-vault` using prose, not a wikilink (cross-vault wikilinks don't render in Obsidian): `*{vault}* vault: \`{slug}\` — {type}: {annotation}`.

`analog-of` asserts the same structural pattern in a different domain and implies a human verified the parallel.

---

## Step 6 — Lint and commit

Run `python ../../scripts/build_index.py` (from the vault root). It regenerates the index and checks the structural invariants: symmetry, no dangling links, no self-links, no missing keys. Fix anything it reports before committing.

Adding a link does **not** bump the card's `version` — `version` tracks thesis changes, and git carries the file history of the edit (D4). Commit the touched cards and regenerated index together; one logical linking change per commit.

---

## Common gotchas

- **Forgetting the mirror.** The single most common violation. Add both sides of a `contrast`/`see-also` in the same edit.
- **`see-also` creep.** If you keep reaching for `see-also`, the relationship probably has a real type, or the card is unfocused. Past the threshold in `_config.yaml` (`reviewer_thresholds.see_also_warn`), the reviewer flags it.
- **Linking into a non-existent card from a `stable` card.** Forward references are a `draft`-only privilege. Promote-time, every link must resolve.
- **Prerequisite cycles.** `prerequisite` edges must stay acyclic. A cycle means two cards are conceptually entangled — split or merge them, don't link around it.
- **Self-links.** A card may never name its own slug in any link field.
