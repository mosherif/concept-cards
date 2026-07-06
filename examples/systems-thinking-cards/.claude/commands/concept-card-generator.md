# concept-card-generator

Generate exactly one well-formed draft Concept Card from a seed artifact. Follow every step below in order; do not reorder, skip, or substitute judgement for explicit instructions.

**The skill produces exactly one card per invocation.** If the seed implies more cards (forward references in `expected_links`, symmetry obligations, related concepts that "should" exist), surface them — do not author them. This rule is load-bearing; see Constraints (§10) for why.

---

## Usage

Pass a seed as inline YAML after the command, or pass a path to a seed file or seed artifact:

```
/concept-card-generator
slug: premature-abstraction
title: Premature Abstraction
domain: software-design
framing: discussion
justification: >
  ...
angle: >
  ...
expected_links:
  prerequisite: [abstraction-fundamentals]
  contrast: [rule-of-three, duplication-tolerance]
  application-of: [yagni-principle]
  see-also: [dry-principle]
generated_by: claude-opus-4.7
generated_at: 2026-04-27
host_conversation: ...
```

Or: `/concept-card-generator path/to/seed.md` (a seed artifact produced by the `concept-card-seed` skill — extract the seed YAML block).

If `$ARGUMENTS` is empty, ask the user for the seed before proceeding. Do not generate without a seed.

---

## Step 1 — Read the load-bearing files

Read all four in full before writing anything:

1. `CLAUDE.md` — locked decisions D1–D11, vocabulary, when-to-push-back triggers, the four-cards-expansion canonical violation. **The decisions in this file override any default behavior of this skill.**
2. `CARD_TEMPLATE.md` — canonical card structure, per-section guidance, framing notes, conventions.
3. `LINK_VOCABULARY.md` — link type semantics, direction, symmetry, graph invariants.
4. `_config.yaml` — domain, generator defaults, tag conventions, registered cross-vaults, link extensions.

If any file is missing or unreadable, stop and report. Do not generate from incomplete scaffolding.

---

## Step 2 — Parse the seed

`$ARGUMENTS` is one of:
- **Inline YAML** — parse as the seed object.
- **A file path** — read and parse as YAML. If the file is a full seed artifact (scaffolding + seed YAML + instructions sections), extract only the seed YAML block.
- **Empty** — stop and ask the user for the seed.

### Seed schema

The seed produced by `concept-card-seed` carries (at minimum):

```yaml
slug: ""             # kebab-case. Immutable once assigned.
title: ""            # Human-readable.
domain: ""           # Should match this vault's domain in _config.yaml.
framing: ""          # reference | discussion | tutorial | genealogy.
justification: ""    # Why this concept earns durable space in the vault.
angle: ""            # The specific aspect or tension the card frames.
expected_links:      # Typed dict, by link type.
  prerequisite: []
  specialization: []
  contrast: []
  application-of: []
  see-also: []
generated_by: ""     # Model that produced the seed.
generated_at: ""     # YYYY-MM-DD.
host_conversation: ""# Where the seed surfaced.
```

Older seeds may use a flat `expected_links: [list]`. Preserve whatever shape the seed used (D9 — verbatim).

### Slug

Use the seed's `slug`. If absent, derive: lowercase the concept name, replace spaces and special characters with hyphens, strip leading/trailing hyphens. Apply slug rules from `CARD_TEMPLATE.md` §6: prefer the most general form; avoid embedding stance.

Check whether `cards/{slug}.md` already exists. If so, **stop** and report — do not overwrite (D7). State the slug in your output before writing anything.

---

## Step 3 — Resolve generation parameters

Resolve every parameter before writing. Record any non-obvious resolution in Generator notes (Step 7).

**Framing.** Use the seed's `framing` if present. Otherwise infer from `angle` and `justification`:
- `discussion` for tensions and tradeoffs (default per `_config.yaml`).
- `reference` for categories, taxonomies, structural patterns.
- `tutorial` for operational concepts ("how to recognize and handle").
- `genealogy` for intellectual-history concepts.

If inference is ambiguous, choose one, explain the choice in Generator notes, and flag for human confirmation. Do not invent a fifth framing — D8 locks the four.

**Domain.** Use `_config.yaml`'s `vault.domain`. Reject the seed if its `domain` differs and the seed didn't explicitly request cross-vault placement (D5).

**Tags.** Assign tags from `_config.yaml`'s `tag_conventions` that genuinely fit. Do not stretch. A card with no clear matches gets `tags: []`.

**Links and forward references — D2 trigger.** For each slug in `expected_links`:

1. If the seed encodes link type via the typed-dict structure (`expected_links.contrast: [...]`), trust the seed's typing unless it clearly violates `LINK_VOCABULARY.md` §10. Verify, do not relitigate.
2. If the seed uses a flat list, infer the type per `LINK_VOCABULARY.md` §10 decision tree. Record the reasoning in Generator notes.
3. Check whether each target slug exists as a card in `cards/`.
   - **If yes:** record the link in frontmatter. The mirror obligation (for `contrast` and in-vault `see-also`) is enumerated in Generator notes — never silently applied (D10).
   - **If no:** the target is a **forward reference**. Record it in `links` frontmatter (forward references are permitted on `draft`-status cards per `LINK_VOCABULARY.md` §9.3) AND in Generator notes AND surface in your final report. **Do not author a companion card to satisfy the forward reference.** This is the canonical D2 trigger; see §10. The discipline is to leave the forward reference and ask the human whether to author a companion in a separate, deliberate seed.

**Sources.** Include sources from the seed. You may include well-known primary sources (named author, titled work, year) only if you are confident in their accuracy. Do not fabricate or pad. If none, plan to write `Synthesized from practice; no canonical citations.` in the body's Sources section.

---

## Step 4 — Write the frontmatter

Produce the complete YAML frontmatter block. Every field present. Empty fields use `[]` or `""`, never omission.

```yaml
---
title: {Title from seed.}
slug: {Seed slug, immutable.}
domain: {From _config.yaml or seed.}
framing: {Resolved framing.}
status: draft
created: {Today's date YYYY-MM-DD.}
last_reviewed: {Today's date.}
version: 1
tags: [{matched conventions, or empty}]
links:
  prerequisite: [...]
  specialization: [...]
  contrast: [...]
  application-of: [...]
  superseded-by: []
  see-also: [...]
cross_vault: []
sources: [...]
seed:
  prompt: |
    {Verbatim seed YAML, indented under prompt: |.}
  generated_by: {Your model ID — the model running this skill.}
  generated_at: {Today's date.}
---
```

### D9 — verbatim seed preservation (load-bearing)

The seed YAML under `seed.prompt` is preserved **byte-for-byte verbatim** from the seed artifact. Specifically:

- **Do not flatten** typed structure. If `expected_links` is a dict with sub-keys per link type, the dict is preserved. Flattening to `[a, b, c]` is a D9 violation.
- **Do not summarize** prose paragraphs. If the seed has a 100-word `angle`, the `seed.prompt` field has the same 100 words.
- **Do not drop** fields. Forward references in `expected_links` are preserved exactly. Seed-level `generated_by`, `generated_at`, `host_conversation` are preserved.
- **Do not "clean up"** capitalization, line breaks, or YAML formatting choices.

The audit on 2026-05-02 found a paraphrased `seed.prompt` in `cards/premature-abstraction.md` (typed dict flattened, forward references dropped, paragraphs summarized) — a D9 violation. The verbatim rule exists specifically to prevent this (documented in the origin vault's issues-log, 2026-05-02, resolved).

### Frontmatter invariants

- All six `links` keys present even when empty.
- `superseded-by` is `[]` for new cards (D11).
- `cross_vault` is `[]` unless the seed names a vault registered in `_config.yaml`'s `cross_vaults` (D5).
- `seed.prompt` is verbatim per the rules above.

---

## Step 5 — Write the body

Seven mandatory sections in fixed order, each with the exact H2 heading from `CARD_TEMPLATE.md` §2. Do not abbreviate ("Examples", not "Worked examples"; "Sources", not "References"). Do not add or omit sections. H3 subheadings are permitted only in Deep dive and Examples.

### 5.1 — One-line definition (no heading)

First body element after the frontmatter. `>` blockquote. One complete sentence, present tense, ≤25 words. Definitional, not evaluative. The seed's `angle` may sharpen the definition but must not push it into prescription.

### 5.2 — Summary

H2: `## Summary`. 2–4 paragraphs (hard ceiling 5).

- Para 1: restate the one-liner with more context; place the concept in its category.
- Para 2: why it matters — the cost of not knowing it; the recurring tension or commitment.
- Para 3 (optional): foreshadow the deep dive's structure without summarizing it.

Apply framing notes from `CARD_TEMPLATE.md` §3 (Summary). No citations here. No jargon that hasn't been introduced. No argument — that goes in Deep dive.

### 5.3 — Deep dive

H2: `## Deep dive`. 4–10 paragraphs. H3 subheadings if internal structure helps. No H4+.

Apply `CARD_TEMPLATE.md` §3 (Deep dive) framing notes:
- **reference:** definitional, taxonomic, structural; necessary and sufficient conditions; adjacent concepts and distinctions; no prescription.
- **discussion:** tradeoff-driven; competing forces; asymmetries; cases where the intuition fails; practitioners' heuristics; the shape of the debate, not one position.
- **tutorial:** procedural; recognition criteria; handling steps; numbered where appropriate.
- **genealogy:** historical; people, dates, texts; how the idea evolved.

No examples here (next section). No inline citations as authority — name the source in prose if relevant; the formal citation goes in Sources.

### 5.4 — Examples

H2: `## Examples`. Minimum two. Each labeled with an H3 (`### Example: {short descriptive name}`), not generic numbering. Each example is one paragraph (3–8 sentences). Prefer concrete real-world examples; avoid "imagine you have…" anonymous examples; do not draw all examples from the same source.

If the concept admits only one recognizable context, write a brief note before the examples explaining why, then provide the best single example.

### 5.5 — Pitfalls and misconceptions

H2: `## Pitfalls and misconceptions`. Bullet list, 3–6 items. Each item: bolded misconception statement followed by 1–3 sentences of correction.

Apply framing notes (`CARD_TEMPLATE.md` §3). If fewer than 3 genuine pitfalls come to mind, the card may be premature — note this in Generator notes rather than padding.

### 5.6 — Adjacent topics

H2: `## Adjacent topics`. One subsection per non-empty link type, in order: Prerequisites, Specializations, Contrasts, Applications of, Superseded by, See also, Cross-vault. Skip groups with no links.

Each link gets a one-line annotation describing the **relationship**, not the linked card's content. Wikilink format `[[slug]]` for in-vault. Cross-vault uses prose: `*{vault-name}* vault: \`{slug}\` — {type}: {annotation}` (cross-vault wikilinks don't render in Obsidian).

Annotation discipline: under two sentences. If more is needed, the relationship belongs in the deep dive.

### 5.7 — Sources

H2: `## Sources`. Numbered list mirroring the `sources` frontmatter field. Each item: author, title, year, optional link, em-dash, one-sentence note on what this source contributes.

If no formal sources exist: `Synthesized from practice; no canonical citations.` Do not invent or pad sources.

---

## Step 6 — Validate before writing

Verify, in order. If any check fails, stop and resolve before writing.

1. **Schema completeness.** All six `links` keys present. `seed.prompt` present, verbatim per Step 4. `status: draft`. `version: 1`. Filename matches slug.
2. **Section completeness.** All seven body sections present, in order, with exact H2 headings.
3. **Graph invariants** (`LINK_VOCABULARY.md` §9). No self-links. `superseded-by` empty. `cross_vault` only targets registered vaults. No prerequisite cycles. All six `links` keys present even when empty.
4. **D2 — exactly one card.** You are about to write exactly one file: `cards/{slug}.md`. You have not authored, drafted, or staged any other card or proposal. Forward references remain forward references.
5. **D9 — verbatim seed.** The `seed.prompt` block is byte-equivalent to the seed YAML you received (modulo the indentation under `prompt: |`).
6. **D10 — symmetry obligations enumerated.** Every `contrast` and in-vault `see-also` link's mirror obligation is listed in Generator notes with the target card and the exact mirror to add.
7. **Framing consistency.** The deep dive's character matches the resolved framing (e.g., no procedural numbered steps in a `discussion`-framing card).

---

## Step 7 — Write the appendix sections (Generator notes)

Append two optional sections after Sources. Their presence signals `draft` status; the human reviewer removes them on integration.

### Proposed additional links

H2: `## Proposed additional links`

Link candidates you identified beyond `expected_links`, with proposed type and one sentence of reasoning. Format:

```
- `{type}: {slug}` — {reasoning}
```

Omit the section if no additional candidates.

### Generator notes

H2: `## Generator notes`

Record every non-trivial decision and every push-back trigger:

- **Forward references** — every slug in `links` that does not exist as a card in `cards/`, with the link type and the source field in `expected_links`. Each is a candidate `issues-log.md` entry per Step 9.
- **Symmetry obligations** — every existing target card that needs a mirror `contrast` or `see-also` link added, with the exact mirror to add. The human reviewer applies these or routes them through `proposals/`.
- **Framing inferences** — if the seed didn't specify framing, the choice and the reasoning.
- **Seed ambiguities** — fields you had to interpret (e.g., a typed structure the spec doesn't say how to flatten — see CLAUDE.md "When to push back").
- **Pitfalls shortfall** — fewer than 3 pitfall items, with a note on why and a suggestion to defer the card if the shortfall is structural.
- **Conflicts with existing cards** — if existing cards frame a related concept differently than this seed's `angle`, surface the apparent inconsistency without resolving it silently.

Omit items that are self-evident from the card itself. The goal is to give the reviewer exactly what they need to verify the draft.

---

## Step 8 — Write the file

Write the completed card to `cards/{slug}.md`.

If the file already exists: stop, report the conflict, **do not overwrite**. The user resolves it (rename slug, or explicitly authorize replacement, possibly via a regeneration test that writes to `proposals/round-trip-tests/`).

Do not write any other file in `cards/`. Do not write to `proposals/` except for explicit regeneration-test workflows the user has authorized. Do not modify other cards (D2, D7, D10).

### 8.1 — Consume the seed file

If `$ARGUMENTS` was a path to a seed file inside `proposals/new-cards/` (the inbox), the seed has now been consumed by writing the card. Apply the consumption convention:

1. Read `_config.yaml`'s `system.phase` value (default to `testing` if absent).
2. **If `system.phase: testing`:** move the seed file from `proposals/new-cards/{filename}` to `proposals/new-cards/_consumed/{filename}`. Use `mv` (or equivalent), not copy-then-delete — the operation is atomic and the source path no longer holds the file. The seed YAML is now preserved in two places: (a) the new card's `seed.prompt` field (verbatim per D9), and (b) the archive subdirectory.
3. **If `system.phase: stable`:** delete the seed file from `proposals/new-cards/{filename}`. The card's `seed.prompt` field is the sole durable record (D9 guarantees verbatim preservation).
4. Either way, the original file is removed from `proposals/new-cards/` so the inbox stays clean for the next pending seed.

If the seed was provided inline (not a file path), or the seed file lives outside `proposals/new-cards/`, this step is skipped — there is no inbox file to consume.

Report the consumption action in Step 9.2 ("Pending-seed file consumed: archived to `_consumed/`" or "deleted").

---

## Step 9 — Log push-back triggers and report

### 9.1 Append to `issues-log.md` when push-back triggers fire

If any of the following held during generation, append an entry to `issues-log.md` (CLAUDE.md "When to push back"):

- One or more forward references in `expected_links` did not resolve to existing cards.
- A spec instruction in `CARD_TEMPLATE.md` conflicted with one in `LINK_VOCABULARY.md` or `_config.yaml`.
- The seed had typed structure the spec doesn't say how to flatten.
- An apparent inconsistency with an existing card was found during generation.
- A symmetry obligation cannot be satisfied within the single-card scope.
- The card body would need to violate a section ordering or length target in `CARD_TEMPLATE.md` to capture the seed accurately.

Use the `issues-log.md` format from CLAUDE.md (status, context, problem, options considered, needs). Mark `status: open`.

### 9.2 Report to the user

Concise report (do not reproduce the full card):

1. **Output path:** `cards/{slug}.md` (or `proposals/round-trip-tests/...` for regeneration tests).
2. **Framing used:** and whether seed-specified or inferred.
3. **Links assigned:** one line per typed link.
4. **Forward references:** every slug in `links` that does not yet exist as a card.
5. **Symmetry obligations:** existing target cards that need mirror `contrast`/`see-also` updates.
6. **Issues-log entries appended:** with timestamps.
7. **Generator notes summary:** flags the reviewer should attend to first.

---

## 10. Constraints (load-bearing)

These constraints are non-negotiable. Each maps to a locked decision in CLAUDE.md.

- **D1 — strict mode.** This skill produces only the card file (and, when triggered, an `issues-log.md` entry). It does not produce inline summaries, prose treatments, or quick orientations of the concept in the host conversation.

- **D2 — exactly one card per invocation.** Forward references in `expected_links` to slugs that do not exist as cards remain forward references. **Do not author companion cards** to satisfy them, even when the gap "obviously" needs filling. The canonical violation: on 2026-05-02, a single seed for `premature-abstraction` produced four cards (the seed's card plus `dry-principle`, `rule-of-three`, `yagni-principle`); CC inferred the companions from `expected_links` and authored them silently. The companions were high-quality but the discipline was bypassed. This skill exists in part to prevent that bypass from recurring. If the human wants companion cards, they invoke this skill again with explicit seeds.

- **D3 — fixed link vocabulary.** Six in-vault types; two cross-vault types. Do not invent new types. Per-vault extensions live in `_config.yaml`'s `link_extensions` and must be ratified there before they are used.

- **D5 — one vault per domain.** Reject seeds whose `domain` differs from `_config.yaml`'s `vault.domain` unless the seed explicitly requests cross-vault placement.

- **D6 — slugs are immutable.** A slug, once written into a card, never changes. If you suspect a bad slug, surface it in Generator notes; do not silently revise.

- **D7 — Claude proposes; the human edits.** This skill writes to `cards/` because card generation is its named function. It does not write to other cards, does not write to `proposals/` (that is the reviewer/synthesizer skills' lane, except for explicitly authorized regeneration tests), and does not commit. The human reviews the diff and commits.

- **D8 — one framing per card.** A concept warranting multiple framings is a signal for multiple cards across multiple seeds — never multiple framings inside one card.

- **D9 — verbatim seed preservation.** Detailed in Step 4. Do not paraphrase, flatten typed structure, or drop fields.

- **D10 — symmetric link invariants.** `contrast` and in-vault `see-also` mirrors are the human reviewer's responsibility (or a separate proposals-routed update). This skill enumerates the obligations; it does not silently fix them in target cards.

- **D11 — status defaults to draft.** New cards always begin as `status: draft`. The `draft → stable` transition happens only by human review.

- **Vocabulary discipline.** Use the locked terms from CLAUDE.md exactly: card, vault, slug, framing, seed, scaffolding, link. Do not paraphrase ("entry" for card, "directory" for vault, "mode" for framing).

- **No silent absorption.** When in doubt, surface — in Generator notes and, if a CLAUDE.md push-back trigger fires, in `issues-log.md`. The four-cards expansion happened because friction was absorbed quietly. The discipline is to make friction visible.
