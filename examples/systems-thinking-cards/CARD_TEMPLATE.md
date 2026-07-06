# CARD_TEMPLATE.md

<!-- scaffolding-version: 1 -->

This file defines the canonical structure of a Concept Card in this vault.
It is read by:

- **Human authors** drafting or editing cards manually.
- The **`concept-card-generator`** skill, which consumes a seed and produces a draft card per this template.
- The **`concept-card-reviewer`** and **`concept-card-synthesizer`** skills, which use this as the baseline definition of a well-formed card when detecting drift, gaps, and contradictions.

Card structure is **locked** at vault level. Per-vault `_config.yaml` may extend conventions (e.g., add link types) but never replaces the structure defined here. If structure needs to change, update the scaffolding version and migrate existing cards intentionally.

---

## 1. Frontmatter schema

Every card begins with YAML frontmatter. All fields below are present on every card; empty fields use `[]` or `""` rather than omission.

```yaml
---
title: {Title}                # Human-readable. May be revised over time.
slug: {slug}                  # Immutable once assigned. kebab-case. Becomes filename.
domain: {domain}              # Must match this vault's domain in _config.yaml.
framing: {framing}            # One of: reference | discussion | tutorial | genealogy
status: draft                 # draft | stable | needs-review | deprecated
created: {YYYY-MM-DD}         # First-write date. Never changes.
last_reviewed: {YYYY-MM-DD}   # Updated whenever a human review confirms the card is current.
version: 1                    # Semantic version of the card's understanding. See "Version semantics" below.
tags: []                      # Free-form categorization (loose). Distinct from typed links.
links:
  prerequisite: []            # Slugs in this vault. See LINK_VOCABULARY.md.
  specialization: []
  contrast: []
  application-of: []
  superseded-by: []
  see-also: []
cross_vault:                  # List of objects, not flat slugs.
  - vault: {name}             # Vault name as registered in _config.yaml's cross_vaults block.
    slug: {slug}
    type: {analog-of | see-also}
sources: []                   # List of sources. Mirrored in body Sources section with annotations.
seed:                         # Provenance. Preserved verbatim from the seed artifact that produced this card.
  prompt: |
    {seed YAML here, indented under prompt: |}
  generated_by: {model-id}
  generated_at: {YYYY-MM-DD}
---
```

### Field notes

- **`title`** is human-readable and may be revised. Don't optimize it for grep; the slug is the stable identifier.
- **`slug`** is immutable. Coining a good one is harder than it looks: prefer general → specific (`premature-abstraction`, not `dont-abstract-too-early`). If the concept might collide with a future card, namespace defensively now.
- **`framing`** drives content emphasis throughout the body. See "Framings" section below.
- **`status`** progresses `draft → stable`, may regress to `needs-review` (set by reviewer skill or human), and ends at `deprecated` only when superseded by another card via `superseded-by`. A `deprecated` card is kept in the vault for history; it is not deleted.
- **`version`** is bumped on substantive meaning change — not typo fixes, formatting, or link additions. A major rewrite that changes the card's thesis warrants a bump. Git carries the file history; `version` carries the semantic history.
- **`links`** keys must all be present even if empty. Empty list (`[]`), not omission. This makes the schema rigid and machine-readable.
- **`cross_vault`** is a list of objects (not strings) because it carries the type and target vault. An empty list is `[]`.
- **`seed.prompt`** preserves the original seed YAML verbatim. This is provenance, reproducibility, and synthesizer fuel — do not paraphrase or "clean up" the seed.

---

## 2. Body structure

The body has **seven mandatory sections in fixed order**. Section headings are H2. No additional top-level sections may be inserted between them. Optional generator-output appendix sections (see below) may be appended after Sources.

1. **One-line definition** (no heading; first body element)
2. **Summary**
3. **Deep dive**
4. **Examples**
5. **Pitfalls and misconceptions**
6. **Adjacent topics**
7. **Sources**

The shape is mandatory. Content depth within a section may be terse (e.g., one sentence in Sources if no formal references exist) but a section may not be omitted.

---

## 3. Per-section guidance

### One-line definition

The first body element after the frontmatter. Markdown blockquote. No heading.

**Purpose:** A reader who knows nothing about the concept gets, in one sentence, an orienting handle on what it is.

**Form:**
- Complete sentence, present tense.
- ≤25 words.
- Definitional, not evaluative. ("X is the practice of Y," not "X is dangerous because Y.")

**Framing notes:** Same form across all four framings. The one-liner is anchor, not argument.

**Example:**
> Premature abstraction is the practice of extracting shared structure from code before the use cases have demonstrated what that structure should be.

---

### Summary

H2: `## Summary`

**Purpose:** Self-contained orientation. A reader who reads only this section should leave with a working understanding of what the concept is, why it matters, and the shape of the rest of the card.

**Length target:** 2–4 paragraphs. Hard ceiling 5 paragraphs.

**Content:**
- Restate the one-liner with more context in the first paragraph.
- Establish *why* the concept matters — what makes it worth a card rather than a one-line definition somewhere else.
- Foreshadow the structure of the deep dive without summarizing it.

**What to avoid:**
- Citations or sources here (those go in Sources).
- Heavy use of jargon that hasn't been introduced. Cards should be readable by someone who knows the domain but not necessarily this concept.
- Tradeoff or debate framing if the framing is `reference` or `tutorial`. Save argument for Deep dive.

**Framing notes:**
- **reference:** Emphasize the concept's place in the conceptual map. What category does it belong to? What does it stand against?
- **discussion:** Establish the tension or tradeoff the concept names. What problem does invoking this concept frame?
- **tutorial:** State the practical question the card answers. What will a reader be able to do after reading?
- **genealogy:** Establish historical anchor. When did this idea crystallize? Who named it?

---

### Deep dive

H2: `## Deep dive`

**Purpose:** The substantive body of the card. This is where framing matters most.

**Length target:** 4–10 paragraphs, optionally with H3 subheadings if the section has internal structure.

**Subheadings:** H3 (`### Subheading`) only. Do not use H4 or below.

**Framing notes:**

- **reference:** Definitional and taxonomic. Decompose the concept into parts. Establish the necessary and sufficient conditions for something to count as an instance. State adjacent concepts and how this differs from each. Avoid prescription.

- **discussion:** Tradeoff-driven. Surface the asymmetries, the competing forces, the cases where the concept's intuition fails. Practitioners' heuristics belong here. The reader should leave understanding the *shape* of the debate, not just one position. Avoid procedural how-to.

- **tutorial:** Procedural. Decision procedures, recognition criteria, handling steps. "How to tell if you're in this situation" → "what to do." Use numbered steps where appropriate. Avoid extended definitional preamble.

- **genealogy:** Historical. Trace the origin, the people, the texts, the prior art the concept built on. Show how the idea evolved and what it displaced. Avoid present-tense procedural framing.

**What to avoid across all framings:**
- Examples — those go in the next section.
- Inline citations as authority — name the source in prose if it matters; the formal citation goes in Sources.
- Over-decomposition into nested subheadings. If you need three levels of nesting, the card is probably trying to be two cards.

---

### Examples

H2: `## Examples`

**Purpose:** Make the concept concrete. A reader who understands the deep dive but has never *seen* the concept in the wild gets recognition patterns here.

**Minimum:** Two examples, drawn from different contexts where possible (e.g., one from application code and one from API design; one from a classic project and one from a recent one). If the concept genuinely admits only one context, document why in a brief note before the examples.

**Length target:** Each example is roughly one paragraph (3–8 sentences). Code blocks are permitted but should be illustrative, not exhaustive — link out to a full reference rather than reproducing it.

**Form:** Use H3 subheadings to label each example with a short descriptive name, not a generic numbering.

```
### Example: extracting a User base class for two slightly different users
[paragraph]

### Example: an HTTP client library's Retry policy interface
[paragraph]
```

**Framing notes:**
- **reference / discussion:** Examples illustrate the concept in operation. Pick examples that illuminate the structure, not edge cases.
- **tutorial:** Examples show the recognition / handling procedure in action. Walk through what a practitioner *did* in the example.
- **genealogy:** Examples are often historical instances — the canonical case the concept was named for, or the modern case that re-popularized it.

**What to avoid:**
- Strawman examples whose only purpose is to make the concept look obvious.
- Examples drawn entirely from one source (especially the same source as the dominant Sources entry).
- Anonymous "imagine you have a class…" examples when concrete real-world ones exist.

---

### Pitfalls and misconceptions

H2: `## Pitfalls and misconceptions`

**Purpose:** Inversions. The mistakes a reader will make if they take the concept at surface level. The misuses, over-applications, and confusions with adjacent concepts.

**Form:** Bullet list. Each item is a short heading (the misconception, in bold) followed by 1–3 sentences of correction.

**Length target:** 3–6 items. If only one or two come to mind, the card may be premature; consider whether it's mature enough to commit.

**Example structure:**

```
- **"Just always wait until you have three instances before extracting."**
  The rule of three is a heuristic, not a rule. It works as a counterweight to extraction reflex,
  not as a literal procedure. Two instances with a clear, stable shared shape can warrant extraction;
  five instances with divergent shapes still don't.

- **"Premature abstraction means premature optimization."**
  Related but distinct. Premature optimization concerns runtime behavior committed before measurement.
  Premature abstraction concerns code structure committed before use cases have stabilized. Both
  share the structural mistake of committing under uncertainty, but at different layers.
```

**Framing notes:**
- **reference:** Misconceptions are usually *categorical* — confusing this concept with adjacent ones. Pitfalls section often points heavily at `contrast` links.
- **discussion:** Pitfalls include the failure modes of each side of the tradeoff. Document both over-application and under-application.
- **tutorial:** Pitfalls are operational mistakes — what people do wrong when applying the procedure.
- **genealogy:** Misconceptions include misattribution of origin and conflation with later refinements.

---

### Adjacent topics

H2: `## Adjacent topics`

**Purpose:** Annotated walkthrough of the typed links from frontmatter. This is the section where the concept's place in the graph is made visible to readers.

**Form:** Organized by link type, in the order: `prerequisite`, `specialization`, `contrast`, `application-of`, `superseded-by`, `see-also`, then `cross_vault`. Skip any group with no links. Each link gets a one-line annotation explaining the relationship — never the linked card's content, only the *relationship*.

**Wikilink format:** Use Obsidian double-bracket wikilinks for in-vault: `[[slug]]` or `[[slug|Display Title]]`. For cross-vault: prose reference with vault and slug, since wikilinks don't traverse vaults: `*systems-thinking* vault: [[premature-optimization]]`.

**Example:**

```
### Prerequisites
- [[abstraction-fundamentals]] — Reading this card assumes familiarity with how abstractions
  encode commitments about future use; that grounding is what makes prematurity visible.

### Contrasts
- [[rule-of-three]] — Counter-heuristic that prescribes waiting for the third instance before
  extracting. Treats the same tradeoff from the opposite direction.
- [[duplication-tolerance]] — The inverse stance: that duplicated code is a lesser cost than
  the wrong abstraction.

### Applications of
- [[yagni-principle]] — Premature abstraction is YAGNI applied to structural commitments rather
  than to features.

### See also
- [[dry-principle]] — Often confused with the inverse of premature abstraction. They are not
  opposites; they operate on different axes.

### Cross-vault
- *systems-thinking* vault: `premature-optimization` — analog-of: same structural mistake at
  the runtime-behavior layer rather than the code-structure layer.
```

**Annotation discipline:**
- Annotations describe the *relationship*, not the linked card's content. "B is a more specific case of A" not "B is when X happens."
- Keep annotations under two sentences. If more is needed, the relationship probably needs to be unpacked in the deep dive.
- Heavy use of `see-also` is a signal that the vocabulary is failing — flag for synthesizer review.

---

### Sources

H2: `## Sources`

**Purpose:** Mirror the `sources` field in frontmatter, with brief annotations explaining what each source contributes to the card's understanding.

**Form:** Numbered or bulleted list. Each item names the source (author, title, date or year, link if available) and a one-sentence note about what it contributes.

**Format example:**

```
1. Sandi Metz, "The Wrong Abstraction" (2016) — Coined the modern framing that the cost of
   the wrong abstraction exceeds the cost of duplication, and named the recovery procedure.

2. Kent Beck, *Tidy First?* (2023) — Frames the same tension as a software-economics question:
   when to take the design loan and when to defer.
```

**If no formal sources exist:** Use a single sentence such as "Synthesized from practice; no canonical citations." Do not invent or pad sources.

**Framing notes:**
- **genealogy:** Sources are often dated and primary. Order chronologically.
- **reference / discussion / tutorial:** Sources are usually the texts that establish the concept and its main framings. Order by influence, not date.

---

## 4. Framings

The four framings are mutually exclusive at card level. A concept that genuinely deserves multiple framings warrants multiple cards (one per framing) connected by `see-also` or `specialization`.

| Framing | Core question | Body emphasis |
|---|---|---|
| `reference` | What is this, precisely? | Definitional, taxonomic, structural |
| `discussion` | What is the tension this names, and how do practitioners navigate it? | Tradeoffs, asymmetries, heuristics |
| `tutorial` | How do I recognize this and what do I do about it? | Decision procedures, handling steps |
| `genealogy` | Where did this come from and how did it evolve? | Historical, primary sources, lineage |

**Choosing a framing:** Default to `discussion` for concepts that name tensions, `reference` for concepts that name categories or structures, `tutorial` for concepts whose value is operational, `genealogy` for concepts whose value is intellectual history.

When the seed didn't specify a framing and the concept could plausibly take more than one, the generator should default to the one the seed's `angle` field most strongly suggests, and surface the choice in `Generator notes`.

---

## 5. Optional appendix sections

These are produced by the `concept-card-generator` skill when relevant, appended after `Sources`, and removed by the human reviewer on integration. Their presence in a card means the card is `draft` status and awaiting human review.

### Proposed additional links

H2: `## Proposed additional links`

**Purpose:** Link candidates the generator surfaced beyond `expected_links`, with reasoning. The human integrates accepted ones into frontmatter and removes the section.

**Form:** Bullet list. Each item names the proposed link (type and target slug), and a sentence of reasoning.

**Example:**
```
- `application-of: design-under-uncertainty` — The concept is fundamentally about commitment
  under incomplete information; that meta-pattern likely deserves its own card and an
  application-of edge here.
- `cross_vault: supply-chain/over-coupling` — analog-of: same structural pattern in
  inter-organizational design. Add only if that vault exists.
```

### Generator notes

H2: `## Generator notes`

**Purpose:** Discrepancies, uncertainties, or framing choices the generator made that warrant human review.

**Example items:**
- Framing was inferred (seed didn't specify); flag for confirmation.
- Existing card on `yagni-principle` frames things slightly differently than this seed's `angle`; surface for human resolution rather than silent reconciliation.
- Forward references (slugs in `expected_links` that don't yet exist as cards in the vault) listed for tracking.

---

## 6. Conventions

### Status lifecycle

```
draft  ──(human review)──▶  stable  ──(reviewer flag)──▶  needs-review  ──(rework)──▶  stable
                              │
                              └─(superseded)──▶  deprecated  (kept; not deleted)
```

- A card is `draft` until a human has read it end-to-end and confirms it represents understanding worth committing.
- `needs-review` is reversible. `deprecated` is terminal but non-destructive.

### Version semantics

- Initial value: `1`.
- Bump (`+1`) when the card's *thesis* changes — its central claim or its dominant framing.
- Do not bump for: typo fixes, formatting, link additions, source additions, example additions that don't change the thesis.
- Git carries file-level history. `version` carries semantic history. They are decoupled.

### Slug rules

- kebab-case ASCII.
- Immutable once assigned. A bad slug is a permanent mistake mitigated only by `superseded-by`.
- Coin from the concept's most general form: `premature-abstraction`, not `dont-abstract-early` or `early-abstraction-mistake`.
- Avoid embedding stance: `rule-of-three` is fine (a named heuristic); `rule-of-three-is-correct` is not.

### Tags vs links

- **Links** are typed graph edges between cards. They have semantics defined in `LINK_VOCABULARY.md`.
- **Tags** are free-form labels for cross-cutting concerns (e.g., `#heuristic`, `#anti-pattern`, `#tdd-era`). They have no graph semantics; they are search aids.
- If a tag is used heavily across many cards and starts to behave like a category, consider promoting it to a card (a tag like `#anti-pattern` becomes a card on `anti-patterns` linked via `specialization`).

### Cross-vault references

- Documented in `_config.yaml` under `cross_vaults`. A cross-vault link can only target a registered vault.
- Cross-vault wikilinks don't render natively in Obsidian; the convention is prose with explicit vault name and backticked slug.

### Section heading discipline

- All seven body sections use exactly the headings specified above. Do not abbreviate or paraphrase (`Examples` not `Worked examples`, `Sources` not `References`).
- H3 subheadings are permitted within Deep dive and Examples only. Other sections do not nest.

---

## 7. Minimal card skeleton

Copy-paste skeleton showing the complete structure with placeholder content. The generator skill produces output in this shape; humans authoring manually can use it as a starting point.

```markdown
---
title: {Title}
slug: {slug}
domain: {domain}
framing: {framing}
status: draft
created: {YYYY-MM-DD}
last_reviewed: {YYYY-MM-DD}
version: 1
tags: []
links:
  prerequisite: []
  specialization: []
  contrast: []
  application-of: []
  superseded-by: []
  see-also: []
cross_vault: []
sources: []
seed:
  prompt: |
    {verbatim seed YAML}
  generated_by: {model}
  generated_at: {YYYY-MM-DD}
---

> {One-line definition. Complete sentence, present tense, ≤25 words.}

## Summary

{2–4 paragraphs. Self-contained orientation: what it is, why it matters, shape of the rest.}

## Deep dive

{4–10 paragraphs. Framing-driven body. H3 subheadings permitted.}

## Examples

### Example: {short descriptive name}

{One paragraph, concrete.}

### Example: {short descriptive name}

{One paragraph, concrete, drawn from a different context where possible.}

## Pitfalls and misconceptions

- **{Misconception in bold.}**
  {1–3 sentences of correction.}

- **{Misconception in bold.}**
  {1–3 sentences of correction.}

- **{Misconception in bold.}**
  {1–3 sentences of correction.}

## Adjacent topics

### Prerequisites
- [[slug]] — {one-line annotation of the relationship}

### Contrasts
- [[slug]] — {one-line annotation of the relationship}

### Applications of
- [[slug]] — {one-line annotation of the relationship}

### See also
- [[slug]] — {one-line annotation of the relationship}

### Cross-vault
- *{vault-name}* vault: `{slug}` — {type}: {one-line annotation}

## Sources

1. {Author, title, year} — {one-sentence note on what it contributes}.
2. {Author, title, year} — {one-sentence note on what it contributes}.
```
