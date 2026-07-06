# LINK_VOCABULARY.md

<!-- scaffolding-version: 1 -->

This file defines the semantics of every typed link in the card graph.
It is read by:

- **Human authors** who need to choose the right link type when authoring or editing cards.
- The **`concept-card-generator`** skill, which assigns link types when producing draft cards.
- The **`concept-card-reviewer`** skill, which checks link type correctness, symmetry, and graph invariants.
- The **`concept-card-synthesizer`** skill, which uses link structure to identify gaps, clusters, and vocabulary failures.

Six in-vault link types and two cross-vault types form the complete vocabulary. Every typed relationship between cards must use one of these types. If none fits precisely, `see-also` is the catch-all of last resort — but heavy reliance on it signals that the vocabulary is failing or a card's scope is poorly bounded.

---

## 1. Quick reference

| Type | Reading of `A → B` | Direction | Symmetric? |
|---|---|---|---|
| `prerequisite` | Understanding B is required to understand A | A → what it depends on | No |
| `specialization` | A is a narrower, more specific form of B | A → its general concept | No |
| `contrast` | A and B are best understood in opposition to each other | Both cards list each other | Yes |
| `application-of` | A applies a principle or pattern from B in a specific domain | A → the principle | No |
| `superseded-by` | A has been replaced; readers should use B instead | A → its successor | No |
| `see-also` | A and B are related in a way no other type captures | Both cards list each other | Yes |

Cross-vault types (`analog-of`, `see-also`) are defined in §8.

---

## 2. `prerequisite`

**Reading:** The target card names a concept that a reader must understand before the current card makes sense. The relationship is epistemic dependency: the current card's argument assumes the target's grounding.

**Direction:** Recorded on the card that *has* the dependency, pointing to what it depends on.

```yaml
# On card: premature-abstraction
links:
  prerequisite: [abstraction-fundamentals]
```

**When to use:**
- The current card's thesis *relies on* the target as an assumed foundation.
- A reader without the target concept would find the current card confusing or incomplete — not merely less enriched.

**When not to use:**
- The recommendation is weak ("you might also read…") — use `see-also`.
- The target is useful context but not load-bearing for the current card's central claim.
- The dependency is circular — circular prerequisites indicate a conceptual entanglement that should be resolved by splitting or merging cards.

**Inverse:** There is no explicit inverse link type. Which cards depend on a given card is discoverable via graph query (find all cards where the given slug appears in `prerequisite`).

**Depth ceiling:** Prerequisite chains longer than two hops are a signal that an intermediate card may be missing or that the current card is over-specialized. The generator skill surfaces this in `Generator notes`.

---

## 3. `specialization`

**Reading:** The current card names a concept that is a narrower, more specific instance of the target. The relationship is taxonomic: the current card *is a kind of* the target.

**Direction:** Recorded on the more specific card, pointing to the more general one.

```yaml
# On card: premature-abstraction-in-type-hierarchies
links:
  specialization: [premature-abstraction]
```

**When to use:**
- The current card inherits the core logic of the target and narrows it by domain, mechanism, or context.
- A reader who understands the general concept would immediately recognize the current card as a restricted case.
- The relationship is purely taxonomic: same domain, narrower scope, kind-of relationship.

**When not to use:**
- The relationship is cross-domain application rather than taxonomic narrowing — use `application-of`.
- The concepts share surface vocabulary but have divergent mechanisms — use `contrast`.
- You would need to substantially restate the general card's thesis to make the narrowing visible.

**Inverse:** There is no explicit inverse. The general card does not enumerate its specializations in frontmatter — that direction is discoverable via graph query.

**Cardinality note:** A card should rarely have more than one `specialization` target. Multiple targets often signal that the card occupies an intermediate level in a hierarchy that deserves explicit modeling with a dedicated intermediate card.

---

## 4. `contrast`

**Reading:** The current card and the target card are best understood in relation to each other — they represent opposing stances, competing heuristics, or concepts commonly confused. Understanding one without the other is incomplete.

**Direction:** Symmetric. Record on both cards.

```yaml
# On card: premature-abstraction
links:
  contrast: [rule-of-three]

# On card: rule-of-three  (must also be updated)
links:
  contrast: [premature-abstraction]
```

**When to use:**
- The two concepts are frequently discussed as a pair or opposition in the literature or in practice.
- A practitioner choosing between them needs to understand both to make a sound decision.
- The concepts are commonly confused and the distinction is worth making structurally explicit.

**When not to use:**
- The concepts are simply different but don't illuminate each other — use `see-also`.
- One concept directly supersedes the other — use `superseded-by`.
- The opposition is because one is a specialization of the other — use `specialization`, even if they feel like opposites.

**Symmetry discipline:** A `contrast` link on one card without its mirror on the target is a vault invariant violation. The reviewer skill flags asymmetric contrast links. When authoring manually, always update both cards in the same edit session.

---

## 5. `application-of`

**Reading:** The current card describes a concept that applies a principle, pattern, or meta-pattern from the target card — in a specific domain, at a specific level, or in a specific context. The relationship is cross-domain: the current concept gives the target concept's logic a new home.

**Direction:** Recorded on the card doing the applying, pointing to the principle being applied.

```yaml
# On card: premature-abstraction
links:
  application-of: [yagni-principle]
```

**When to use:**
- The current card's thesis is essentially "concept X applied to domain Y" or "principle P at layer L."
- Removing the target's influence would require rewriting the current card's central claim.
- The principle in the target card was coined in a different context; the current card extends its reach.

**When not to use:**
- The relationship is taxonomic narrowing within the same domain — use `specialization`.
- The target is background context rather than load-bearing for the current card's thesis — use `prerequisite` or `see-also`.
- The current card shares surface vocabulary with the target but doesn't actually derive its logic from it.

**Inverse:** There is no explicit inverse. What applies a given principle is discoverable via graph query.

**Distinction from `specialization`:** Both types point upward to more general concepts, but via different mechanisms. `specialization` narrows *within a domain* (kind-of). `application-of` crosses a domain or level (applies-to). A card may legitimately carry both if it is a narrower instance of one concept *and* an application of a separate concept — these are independent relationships.

---

## 6. `superseded-by`

**Reading:** The current card has been replaced. Its thesis or framing has been superseded by the target card, which readers should use instead. The current card is kept in the vault for historical continuity.

**Direction:** Recorded on the deprecated card, pointing to its successor.

```yaml
# On card: old-concept  (status: deprecated)
links:
  superseded-by: [new-concept]
```

**When to use:**
- The current card's central claim has been refuted, refined, or reframed by the target to the point where the current card is misleading or redundant.
- The current card's `status` is `deprecated`.

**When not to use:**
- The card is simply outdated in examples or formatting but its thesis still holds — use `status: needs-review` instead.
- The card represents a minority view that still has merit — use `contrast` rather than deprecation.
- The card covers ground that a new card also covers, but both remain valid perspectives on the same concept — they are not in a supersession relationship.

**Lifecycle invariant:** `status: deprecated` ↔ exactly one `superseded-by` link. A deprecated card must have a successor. A card with `superseded-by` must have `status: deprecated`. The reviewer skill enforces this bidirectionally. See also the status lifecycle in CARD_TEMPLATE.md §6.

**The deprecated card is not deleted.** It is kept for genealogical reference and because other cards may still link to it. Its presence with `deprecated` status is the signal that readers should follow the `superseded-by` link.

---

## 7. `see-also`

**Reading:** The current card and the target card are related in a way that does not fit any other type. The relationship is real but structurally underdetermined.

**Direction:** Symmetric. Record on both cards.

**When to use:** Only when none of the five specific types fits. This is a deliberate residual category, not a default.

**Overuse signal:** More than two or three `see-also` links on a single card is a signal that either:
- The card is insufficiently focused and is trying to do too much.
- The vocabulary is missing a link type that has emerged from usage patterns.
- The card's domain hasn't been mapped carefully enough to assign specific relationship types.

The synthesizer skill flags cards with heavy `see-also` usage for human review and surfaces candidate link types if a structural pattern is repeated.

**Symmetry discipline:** Same as `contrast` — update both cards. A `see-also` link on one card without its mirror is a vault invariant violation.

---

## 8. Cross-vault link types

Cross-vault links use a restricted vocabulary of two types, recorded in the `cross_vault` frontmatter field as a list of objects (not plain slugs):

```yaml
cross_vault:
  - vault: systems-thinking
    slug: premature-optimization
    type: analog-of
  - vault: systems-thinking
    slug: feedback-delay
    type: see-also
```

| Type | Reading |
|---|---|
| `analog-of` | The concept in the other vault encodes the same structural pattern in a different domain. Not interchangeable — the domains differ — but the logical shape is the same. |
| `see-also` | A loose relationship to a concept in another vault that doesn't rise to the level of a structural analog. |

**Cross-vault wikilinks do not render natively in Obsidian.** Use prose notation in the Adjacent topics section of the card body:

```
### Cross-vault
- *systems-thinking* vault: `premature-optimization` — analog-of: same structural mistake at
  the runtime-behavior layer rather than the code-structure layer.
```

**Registration requirement:** Cross-vault links may only target vaults registered in this vault's `_config.yaml` under `cross_vaults`. A link to an unregistered vault is invalid and will be flagged by the reviewer skill. The `analog-of` type implies the structural parallel has been verified by a human — the generator skill proposes it; a human confirms it.

---

## 9. Graph invariants

These rules hold across all link types at all times. The reviewer skill checks them on every card it processes; the generator skill tries not to violate them.

1. **Symmetry invariant.** `contrast` and `see-also` (in-vault) links must appear on both named cards. A link present on one card and absent from the other is a linting error.

2. **Deprecation invariant.** `status: deprecated` ↔ exactly one `superseded-by` link. Both directions are enforced: deprecated without superseded-by, and superseded-by without deprecated, are both invalid states.

3. **Slug existence invariant.** Every slug named in any `links` field must exist as a card in the vault, *except* in `draft`-status cards where forward references are permitted. Forward references must be enumerated in `Generator notes` with the expected slug and a note on when the referenced card will be written.

4. **Empty lists, not omission.** All six link type keys must be present in every card's frontmatter, even when empty (`[]`). Missing keys break schema-dependent tooling. This is the generator skill's responsibility; it is checked by the reviewer skill.

5. **No self-links.** A card may not name its own slug in any link field.

6. **No circular prerequisites.** `prerequisite` chains must form a directed acyclic graph. A cycle indicates conceptual entanglement; resolve by splitting cards or reconsidering which concept is genuinely foundational.

---

## 10. Choosing the right type

When the correct type is unclear, work through this decision tree:

```
Does the target card explain something the current card relies on to make sense at all?
  YES → prerequisite

Is the current card a narrower, more specific version of the target (same domain, kind-of)?
  YES → specialization

Does the current card apply the target card's logic to a different domain or level?
  YES → application-of

Are the two concepts opposing stances, competing heuristics, or commonly confused?
  YES → contrast  (record on both cards)

Is the current card being retired in favor of the target?
  YES → superseded-by  (set status: deprecated on the current card)

Is the relationship real but doesn't fit any of the above?
  YES → see-also  (record on both cards; flag if more than two on any one card)
```

If the decision tree produces ambiguity between two types, prefer the more specific one. If the ambiguity is genuine — the relationship is structurally between two types — document the reasoning in `Generator notes` and let a human decide.

---

## 11. Adding a new link type

If `see-also` is used repeatedly for structurally identical relationships, that pattern may warrant a dedicated type. New types are introduced conservatively:

1. Document the candidate type — its reading, direction, symmetry, and at least three card pairs that would use it — in a human annotation or synthesizer report.
2. Update this file (bump `scaffolding-version`) and `CARD_TEMPLATE.md` (add the key to the frontmatter schema in both the template body and the minimal skeleton).
3. Retroactively update all existing cards that should use the new type.
4. Do not introduce a type speculatively — only after observed repeated need across multiple cards.

Introducing a type that turns out to be wrong is significantly more disruptive than leaving an edge in `see-also` temporarily. When in doubt, wait.
