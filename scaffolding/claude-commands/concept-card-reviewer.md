# concept-card-reviewer

Review one or more Concept Cards against the vault's scaffolding. Produce a structured report of errors, warnings, and notes. Do not silently fix anything — report every issue and let the human decide.

---

## Usage

```
/concept-card-reviewer cards/premature-abstraction.md     # single card
/concept-card-reviewer --all                              # lint every card in cards/
/concept-card-reviewer --promote cards/premature-abstraction.md  # strict check for draft → stable
```

`$ARGUMENTS` is one of:
- A file path to a single card.
- `--all` — review every `.md` file in `cards/`.
- `--promote {path}` — run the full check plus the promotion gate (see Step 6).
- Empty — ask the user which card(s) to review before proceeding.

---

## Step 1 — Read the scaffolding

Read all three scaffolding files in full before reading any cards:

1. `CARD_TEMPLATE.md` — canonical structure, section guidance, framing notes, conventions
2. `LINK_VOCABULARY.md` — link type semantics, direction, symmetry, graph invariants
3. `_config.yaml` — domain name, reviewer thresholds, tag conventions, registered cross-vaults

Extract from `_config.yaml`:
- `vault.domain` — for domain field validation
- `reviewer_thresholds.see_also_warn` — maximum `see-also` links before flagging
- `reviewer_thresholds.prerequisite_chain` — maximum prerequisite chain depth before flagging
- `reviewer_thresholds.pitfall_minimum` — minimum pitfall items required
- `reviewer_thresholds.example_minimum` — minimum examples required
- `cross_vaults[].name` — set of valid cross-vault target names

---

## Step 2 — Load the cards under review

For a single card: read the specified file.

For `--all`: list every `.md` file in `cards/`. Read each one. Build an in-memory index: `slug → {frontmatter, file path}` for the full vault. You will need this index for cross-card checks (symmetry, slug existence, circular prerequisites).

For `--promote`: read the specified file, then also read every other card that links to or is linked from it (for symmetry verification).

If a file cannot be read or does not parse as a card (no frontmatter delimiter), report it as **ERROR: unreadable** and skip its content checks.

---

## Step 3 — Schema checks (per card)

Run every check below on each card. Assign a severity to each finding:

- **ERROR** — the card violates the schema or a graph invariant. Blocks promotion to `stable`. Must be fixed.
- **WARNING** — the card deviates from a convention or threshold. Should be fixed; does not block promotion on its own unless it reflects a structural problem.
- **NOTE** — an observation or improvement opportunity. Does not block anything.

### 3.1 Frontmatter field presence

- ERROR if any of these fields is missing: `title`, `slug`, `domain`, `framing`, `status`, `created`, `last_reviewed`, `version`, `tags`, `links`, `cross_vault`, `sources`, `seed`.
- ERROR if any of the six `links` subkeys is missing: `prerequisite`, `specialization`, `contrast`, `application-of`, `superseded-by`, `see-also`. (All six must be present even when empty.)
- ERROR if `seed.prompt` is missing or empty.
- ERROR if `seed.generated_by` or `seed.generated_at` is missing.

### 3.2 Field value validity

- ERROR if `framing` is not one of: `reference`, `discussion`, `tutorial`, `genealogy`.
- ERROR if `status` is not one of: `draft`, `stable`, `needs-review`, `deprecated`.
- ERROR if `domain` does not match `vault.domain` from `_config.yaml`.
- ERROR if `version` is not a positive integer.
- WARNING if `created` or `last_reviewed` is not a valid `YYYY-MM-DD` date.
- ERROR if the filename (without `.md`) does not match the `slug` field.
- ERROR if `slug` contains uppercase letters, spaces, or non-ASCII characters.

### 3.3 Deprecation invariant

- ERROR if `status: deprecated` and `superseded-by` is empty.
- ERROR if `superseded-by` is non-empty and `status` is not `deprecated`.
- ERROR if `superseded-by` contains more than one slug.

### 3.4 Self-link check

- ERROR if any slug in any `links` field equals the card's own slug.

### 3.5 Cross-vault validity

- For each entry in `cross_vault`:
  - ERROR if `vault` is not in `_config.yaml`'s registered `cross_vaults`.
  - ERROR if `type` is not one of: `analog-of`, `see-also`.
  - ERROR if `slug` is missing or empty.

### 3.6 Tags validity

- NOTE if a tag is used that doesn't appear in `_config.yaml`'s `tag_conventions`. (Novel tags are permitted; this is informational only.)

### 3.7 Seed-prompt drift

For each card, parse `seed.prompt` as YAML and compare its `expected_links` against the card's live `links` field.

- NOTE [seed.prompt] if `seed.prompt` is missing, empty, or unparseable as YAML — the structural lint in `scripts/build_index.py` silently skips this case; the reviewer surfaces it as informational so the architect knows the drift check could not run.

If `seed.prompt` parses, collect all slugs from `expected_links` (handling both the typed-dict shape `{prerequisite: [...], contrast: [...], ...}` and the older flat-list shape `[slug-a, slug-b, ...]`), then:

- For each slug in `seed.prompt.expected_links` that does **not** appear in any of the card's six live `links` fields:
  - On `draft` cards: WARNING [seed.prompt] Slug `{slug}` declared in `seed.prompt.expected_links` but missing from live `links`. Probable causes: (a) deliberate forward-reference drop documented in Generator notes; (b) silent omission (the canonical defect class, first observed in the system's origin vault, 2026-05-02). Downgrade to NOTE if the card's `## Generator notes` section explicitly documents the omission (any prose mentioning the slug as deliberately excluded counts; the reviewer is generous on this match — surfacing for architect awareness is the goal).
  - On `stable`, `needs-review`, or `deprecated` cards: ERROR [seed.prompt] Same as above, but Generator notes are removed on promotion so the documented-omission downgrade does not apply. The drift is a defect: the live `links` must be reconciled with `seed.prompt.expected_links` (typically by adding the missing slug, or by accepting that the seed.prompt was wrong and bumping `version`).

- For each slug in `seed.prompt.expected_links` (typed-dict shape only) where the slug appears in live `links` but under a *different* link type than the seed declared:
  - NOTE [seed.prompt] Link type promotion: seed declared `{slug}` under `expected_links.{seed-type}`; card carries it under `links.{actual-type}`. Probable cause: deliberate generator-side type promotion per `LINK_VOCABULARY.md` §10 decision tree. Surfaced for human awareness; not a defect. The flat-list shape carries no type information, so this check applies only to typed-dict seed shapes.

The structural form of the drift check (without the type-promotion or Generator-notes-aware downgrade) lives in `scripts/build_index.py` as the `seed_prompt_drift` lint. The reviewer's semantic form here adds the severity tiering, the Generator-notes-aware downgrade for `draft` cards, and the type-promotion NOTE.

---

## Step 4 — Body checks (per card)

### 4.1 Section presence and order

Parse the body after the frontmatter closing `---`. The seven mandatory sections must appear in this order:

1. One-line definition (a blockquote `>` as the first body element — no heading)
2. `## Summary`
3. `## Deep dive`
4. `## Examples`
5. `## Pitfalls and misconceptions`
6. `## Adjacent topics`
7. `## Sources`

- ERROR if any mandatory section is missing.
- ERROR if the sections appear out of order.
- ERROR if a section heading is renamed or abbreviated (e.g., `## References` instead of `## Sources`).
- WARNING if any content appears between the frontmatter `---` and the first blockquote (other than whitespace).

### 4.2 One-line definition

- ERROR if the first body element is not a blockquote (`>` prefix).
- WARNING if the one-liner exceeds 25 words.
- WARNING if the one-liner is evaluative rather than definitional (heuristic: look for "should", "must", "dangerous", "bad", "wrong" as first-order claims rather than descriptors of a named practice).

### 4.3 Summary

- WARNING if Summary has fewer than 2 paragraphs.
- WARNING if Summary has more than 5 paragraphs.

### 4.4 Deep dive

- WARNING if Deep dive has fewer than 4 paragraphs and no H3 subheadings (may be too thin).
- ERROR if any H4 or deeper heading appears inside Deep dive.
- NOTE if Deep dive appears to violate framing character (heuristic checks):
  - `reference` framing: flag if procedural numbered steps are present.
  - `discussion` framing: flag if the section reads as purely definitional with no tension or tradeoff language.
  - `tutorial` framing: flag if no procedural structure (numbered steps or explicit "how to" language) is present.
  - `genealogy` framing: flag if no historical names, dates, or texts are mentioned.

### 4.5 Examples

- ERROR if fewer than `reviewer_thresholds.example_minimum` examples are present (default: 2).
- WARNING if all examples appear to come from the same source or same project.
- ERROR if any H4 or deeper heading appears inside Examples.
- NOTE if examples are not labeled with H3 subheadings.

### 4.6 Pitfalls and misconceptions

- WARNING if fewer than `reviewer_thresholds.pitfall_minimum` pitfall items are present (default: 2).
- NOTE if any pitfall item lacks a bolded misconception statement followed by correction text.

### 4.7 Adjacent topics

- WARNING if a link appears in frontmatter but has no corresponding annotation in Adjacent topics.
- WARNING if Adjacent topics contains a wikilink for a slug not present in frontmatter `links`.
- NOTE if a cross-vault entry in frontmatter has no corresponding prose annotation in Adjacent topics.

### 4.8 Sources

- WARNING if Sources section contains no entries and the one-liner does not say "Synthesized from practice."
- NOTE if `sources` frontmatter field is non-empty but Sources section body appears empty (mismatch).

### 4.9 Appendix sections (draft-only)

- NOTE if `## Proposed additional links` or `## Generator notes` sections are present and `status` is `stable`. (These sections should have been removed on integration.)

---

## Step 5 — Graph checks

These checks require the vault index built in Step 2. For single-card review, run only the checks that can be performed with the cards you've read.

### 5.1 Slug existence

- ERROR if any slug in any `links` field does not correspond to a file in `cards/`.
  - Exception: if the card's `status` is `draft`, and the missing slug is documented in `## Generator notes` as a forward reference, downgrade to WARNING.
  - If the card's `status` is `stable`, there is no exception — missing slug is always ERROR.

### 5.2 Symmetry invariant

For each `contrast` link on card A pointing to slug B:
- ERROR if card B does not have A's slug in its `contrast` list.

For each in-vault `see-also` link on card A pointing to slug B:
- ERROR if card B does not have A's slug in its `see-also` list.

When running `--all`, check the full vault. When reviewing a single card, check only the direction you can verify (the card you've read) and note that you cannot verify the mirror without reading the target card.

### 5.3 See-also volume

- WARNING if `see-also` count exceeds `reviewer_thresholds.see_also_warn` (default: 3). Include the count in the warning.

### 5.4 Prerequisite chain depth

- WARNING if any slug in `prerequisite` also has `prerequisite` links (chain depth ≥ 2). Walk the chain to report the full depth and the slugs involved.
- If the depth exceeds `reviewer_thresholds.prerequisite_chain` (default: 2), escalate to WARNING with higher visibility.

### 5.5 Circular prerequisites

- ERROR if following `prerequisite` links from this card ever returns to this card (cycle).

### 5.6 Orphan check (--all only)

- NOTE if a `stable` card has zero incoming links from any other card in the vault. (`draft` cards are exempt.)

---

## Step 6 — Promotion gate (--promote only)

When invoked with `--promote`, after all checks above, apply the promotion gate. A card passes the gate only if all of the following are true:

1. Zero ERRORs (across §3 and §4 checks combined).
2. No `## Generator notes` or `## Proposed additional links` sections present.
3. All slugs in `links` exist as cards in `cards/` (no forward references, even documented ones).
4. `status` is currently `draft` or `needs-review` (if already `stable`, report as already promoted).
5. No seed-prompt drift on the card. Every slug in `seed.prompt.expected_links` appears somewhere in live `links` (any link type — type promotions are fine, matching §3.7 and the structural lint in `scripts/build_index.py`). A drift documented in Generator notes does **not** survive promotion (item 2 removes those notes); resolve the drift before promotion either by adding the missing slug to live `links` or by accepting that the seed.prompt was wrong (which entails a `version` bump and a changelog entry recording the rationale, *before* the promotion edit removes the Generator notes).

`last_reviewed` is **not** a gate item. The reviewer bumps it to today's date as part of the promotion edit (the same edit that changes `status` to `stable` and removes the appendix sections); stale `last_reviewed` does not block the gate on its own.

If the card passes: report **PROMOTION: APPROVED** and instruct the user to apply, in one edit:
- Remove the `## Generator notes` and `## Proposed additional links` sections (and any `---` separator that immediately precedes them).
- Set `status: stable` in frontmatter.
- Update `last_reviewed` to today's date.
- Apply all outstanding symmetry obligations (mirror `contrast`/`see-also` on target cards) if any remain.

If the card fails: report **PROMOTION: BLOCKED** with a list of only the blocking issues (ERRORs from §3/§4, plus any of the gate items 2–5 that fail). Do not list warnings or notes as blockers.

---

## Step 7 — Produce the report

Structure the report as follows. Omit empty sections.

```
# Review: {slug}  ({status})
Reviewed: {today's date}

## Errors  ({count})
{Each error on its own line. Format: ERROR [{section or field}] {description. what to do.}}

## Warnings  ({count})
{Each warning on its own line. Format: WARNING [{section or field}] {description.}}

## Notes  ({count})
{Each note on its own line. Format: NOTE [{section or field}] {description.}}

## Symmetry obligations
{List each card that needs a mirror update. Format: Add `{type}: {this-slug}` to {target-slug}.}
{Omit section if none.}

## Verdict
PASS — no errors found.  |  FAIL — {N} error(s) must be resolved.
{If --promote: add PROMOTION: APPROVED or PROMOTION: BLOCKED with blocking items.}
```

For `--all`, produce one summary table first, then individual card reports for any card with at least one finding:

```
# Vault lint summary
{date}

| Card | Errors | Warnings | Notes | Verdict |
|------|--------|----------|-------|---------|
| {slug} | {n} | {n} | {n} | PASS/FAIL |
...

Vault-level findings:
- {orphan cards}
- {symmetry violations across cards}
- {any circular prerequisite chains}

---
{Individual card reports follow, one per card with findings.}
```

---

## Constraints

- **Do not silently fix anything.** Report every issue. If you notice something to correct, name it and let the human apply it.
- **Do not paraphrase issues.** Be specific: name the field, the section, the slug, the count, and exactly what is wrong and what to do.
- **Do not block on style.** The reviewer checks schema, invariants, thresholds, and framing consistency — not prose quality, vocabulary choices, or authorial decisions that fall within the template's latitude.
- **Do not invent issues.** If a section is thin but meets the minimum threshold, do not warn about it. Apply the thresholds from `_config.yaml`, not personal judgment about depth.
- **Surface, don't resolve.** If the framing seems wrong for the content, flag it as a NOTE and explain why, but do not rewrite the card or recommend a different framing as a definitive answer.
