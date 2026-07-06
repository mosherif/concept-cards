# concept-card-synthesizer

Analyze the vault as a whole. Surface gaps, contradictions, vocabulary failures, and synthesis opportunities. Produce a structured report and, when requested, seed proposals for missing cards. Do not generate cards directly — produce seeds and let the generator do it.

---

## Usage

```
/concept-card-synthesizer              # full vault analysis
/concept-card-synthesizer --gaps       # gap analysis only
/concept-card-synthesizer --seeds      # full analysis + seed proposals for identified gaps
/concept-card-synthesizer --map        # vault structure map only (no gap analysis)
/concept-card-synthesizer --since YYYY-MM-DD  # scope to cards created or reviewed since date
```

`$ARGUMENTS` controls the mode. Multiple flags may be combined: `--gaps --seeds`.

---

## Step 1 — Read the scaffolding

Read all three scaffolding files in full before reading any cards:

1. `CARD_TEMPLATE.md` — card structure and framing semantics
2. `LINK_VOCABULARY.md` — link type semantics and graph invariants
3. `_config.yaml` — synthesizer thresholds, domain, registered cross-vaults, tag conventions

Extract from `_config.yaml`:
- `vault.domain` and `vault.description`
- `synthesizer.link_density_warn`
- `synthesizer.see_also_cluster`
- `synthesizer.orphan_warn`
- `cross_vaults` — registered external vaults

---

## Step 2 — Load the vault

Read every `.md` file in `cards/`. For each card, extract:
- `slug`, `title`, `framing`, `status`, `version`, `tags`
- Full `links` object (all six types)
- `cross_vault` list
- `created` and `last_reviewed` dates
- Body text (for content analysis in gap detection and contradiction scanning)

Build the following indexes:
- **Forward index:** `slug → {frontmatter, body}`
- **Reverse link index:** `slug → list of (source-slug, link-type)` — every card that links *to* this slug, and via what type
- **Tag index:** `tag → [slugs]`
- **Framing index:** `framing → [slugs]`

If `--since` is specified, note which cards fall within the date range — but still load the full vault for graph analysis. Scope only the reporting output to the date range, not the analysis.

Report the vault size at the top of the output: total cards, breakdown by status and framing.

---

## Step 3 — Structural health

Run these checks against the full vault. These are quantitative; they complement the reviewer's per-card checks by looking at vault-wide patterns.

### 3.1 Link density

For each card, compute its total typed link count (sum across all six in-vault link types).

Compute the vault-wide average typed link count per card.

Flag any `stable` card whose link count is below `synthesizer.link_density_warn × (total cards)`. These are candidates for reconnection — they may be isolated concepts or may need prerequisite or see-also links added.

### 3.2 Orphan detection

If `synthesizer.orphan_warn` is true: find every card that has zero entries in the reverse link index (no other card links to it). Flag `stable` orphans as structural concerns. Note `draft` orphans separately — they are expected during early vault growth.

An orphan card either:
- Represents a genuinely foundational concept that nothing depends on yet (acceptable — note it).
- Is a card the vault has not yet "grown around" (suggests missing links elsewhere).
- Is a duplicate or near-duplicate of another card that has absorbed its traffic.

Do not automatically recommend deletion. Characterize each orphan briefly.

### 3.3 See-also cluster detection

Find every slug that appears as a `see-also` target on three or more distinct cards (`synthesizer.see_also_cluster` threshold). For each such slug:
- If the slug is an existing card: the cluster suggests the link type may be wrong for most of those relationships. Surface for vocabulary review.
- If the slug is *not* an existing card: the cluster strongly suggests a missing card. Add to gap list (Step 4).

### 3.4 Specialization hierarchy depth

Build the `specialization` DAG (each card points to its general concept). Flag any chain of depth ≥ 3 — a three-level hierarchy may benefit from an explicit mid-level card or a "family overview" card at the root.

### 3.5 Application-of convergence

Find any slug that is the `application-of` target of three or more distinct cards. This pattern suggests the principle is a load-bearing hub. If the hub card's depth and breadth are significantly below those of its application cards, flag it for expansion or splitting.

### 3.6 Contrast asymmetry (vault-wide)

Find all contrast pairs where only one card in the pair carries the link. The reviewer catches these per-card; the synthesizer surfaces them vault-wide in aggregate so the human can see the full scope of symmetry debt at once.

---

## Step 4 — Gap analysis

This is the synthesizer's primary creative function. Identify concepts that are *implied* by the current vault but do not yet have cards. Use multiple detection methods:

### 4.1 Broken forward references

Enumerate every slug referenced in any `links` field that does not exist as a card in `cards/`. These are the most explicit gaps — the vault has already named them.

Group by frequency: slugs referenced by multiple cards are higher-priority gaps than those referenced by one.

### 4.2 Body text mining

Scan the body text of every card for:
- **Named concepts** mentioned substantively (not just in passing) that do not have cards. A concept is "substantive" if it appears in the Deep dive or Summary with enough context that a reader would want to follow a link.
- **Named heuristics or principles** cited in Pitfalls or Deep dive that are not in `expected_links` and don't have cards.
- **Named people or texts** in Sources that are associated with a concept that doesn't have a card.

This is inference, not certainty. Flag candidates with reasoning; do not claim they are definite gaps.

### 4.3 Contrast-implied cards

For every `contrast` link pair (A ↔ B), check whether there is a card that synthesizes the tension between them. If A and B represent the poles of a genuine tradeoff, there is often a legitimate card for the tradeoff itself (framing: `discussion`). Flag if the tension-card is missing and the pairing is significant.

### 4.4 Specialization-implied generals

For every `specialization` link (A is a specialization of B), check that B exists. (If B doesn't exist, it's already in broken forward references.) Additionally: if two or more cards specialize the same concept B but B's card doesn't exist, the gap is higher-priority — flag it explicitly as a "missing general concept."

### 4.5 Tag-implied cards

For each tag in the tag index that appears on five or more cards: check whether there is a concept card that the tagged cards could `specialization` link to. Heavy use of a tag often signals that the tag's concept deserves a card of its own. Flag the tag, its frequency, and a proposed slug.

### 4.6 Application-of-implied principles

For every `application-of` link (A applies B), check that B exists. (Missing B is already in broken forward references.) Additionally: if three or more cards claim to apply the same principle B, and B's card is thin (fewer than 6 paragraphs in Deep dive), flag B for expansion.

---

## Step 5 — Contradiction detection

Scan for evidence that two or more cards make conflicting claims. This requires content reasoning, not just structural analysis — flag conservatively. A genuine contradiction is rare and serious; do not over-flag disagreements that are actually different framings of the same tension.

### 5.1 Thesis conflicts

For each pair of cards connected by a `contrast` link, check whether either card's summary or deep dive explicitly claims to supersede or refute the other card's thesis — rather than standing in productive tension with it. A productive tension is two valid stances; a thesis conflict is one card claiming the other is wrong.

Flag only if the conflict is explicit in the text, not inferred. Surface the exact language from each card.

### 5.2 Definition divergence

If two or more cards define the same term differently in their one-line definitions or summaries — and neither card has a `contrast` or `superseded-by` link to the other — flag as a potential conflict. This often indicates duplicate cards or a vocabulary collision.

### 5.3 Duplicate candidates

Find pairs of cards with:
- Very similar titles or slugs (edit distance heuristic), or
- Overlapping one-line definitions, or
- One card's slug appearing in another card's body as a substantive synonym.

Flag as "potential duplicate" with the two slugs and a brief note on the overlap. Do not recommend merging — recommend human review.

### 5.4 Stale stable cards

For every `stable` card, check `last_reviewed`. If more than 365 days have passed (relative to today's date), flag as a staleness candidate. The card may still be correct, but it has not been explicitly confirmed recently.

---

## Step 6 — Vocabulary failure detection

Identify patterns that suggest the link vocabulary (LINK_VOCABULARY.md) is under-serving the vault.

### 6.1 See-also clusters (structural repeat)

Already surfaced in §3.3. Here, go further: for each see-also cluster, characterize the relationship shared by the cards in the cluster. If the shared relationship has a consistent structural description (e.g., "all these cards refer to X as a motivating context"), propose a candidate link type name, direction, and reading. Format the proposal per LINK_VOCABULARY.md §11.

### 6.2 High see-also volume cards

List every card with more than `reviewer_thresholds.see_also_warn` see-also links (this overlaps with the reviewer, but the synthesizer surfaces the pattern vault-wide). These cards are candidates for vocabulary refinement — their see-also links may be masking more specific relationships.

### 6.3 Missing inverse patterns

Identify relationship types that are heavily used in one direction and would benefit from an inverse. Example: if many cards have `application-of` links, but no navigation exists from the principle card to its applications, the lack of an inverse may be creating navigation dead ends. Flag if the pattern is widespread.

---

## Step 7 — Synthesis opportunities

Identify opportunities for new cards that would emerge *from the structure* of existing cards, not from any single card's content.

### 7.1 Family overview cards

For any `specialization` sub-tree with three or more leaf cards and a root card, check whether the root card covers the full family or focuses on the root concept alone. If the root card doesn't synthesize the family's variation, propose a new card that does.

### 7.2 Tradeoff cards

For each prominent `contrast` pair (connected by contrast links on both sides, with high link degree), check whether there is a card that names and frames the tradeoff. If not, it is a synthesis opportunity — a `discussion`-framing card that holds the tension between the two poles.

### 7.3 Genealogy gaps

If the vault has several `reference` or `discussion` cards on related concepts, check whether any of them are historically connected in a way that warrants a `genealogy` card. A `genealogy` card is especially warranted when multiple cards cite the same primary texts or the same historical figure.

---

## Step 8 — Seed proposals (--seeds only)

For every confirmed gap from Step 4 (broken forward references are confirmed; body-text candidates are proposed), produce a seed YAML block suitable for passing directly to `concept-card-generator`.

For each seed:
- Set `concept` to the gap's name.
- Infer `framing` from the gap's role in the vault (e.g., a principle implied by application-of links → `reference`; a tension between two contrast-linked cards → `discussion`).
- Set `angle` to the specific aspect that the existing vault's cards suggest is most important.
- Set `expected_links` to every existing card that references this slug.
- Add a brief `notes` field explaining where the gap was detected.

Format:

````
### Seed: {concept-name}

Detected via: {broken forward reference | body text mining | tag cluster | contrast-implied | ...}
Referenced by: {list of cards that link to this slug, if any}

```yaml
concept: {concept name}
slug: {proposed slug}
framing: {inferred framing}
angle: {specific aspect the vault most needs}
expected_links:
  - {slug of every card that already references this concept}
notes: >
  {one or two sentences on the gap's origin and why this framing was chosen}
```
````

Prioritize seeds: list broken forward references first (highest confidence), then tag clusters, then body-text candidates (lowest confidence, clearly labeled as "inferred").

---

## Step 9 — Vault map (--map or always included in full report)

Produce a concise structural map of the vault for human orientation. Format:

```
## Vault map
{date}  ·  {N} cards  ({N} stable, {N} draft, {N} needs-review, {N} deprecated)

### By framing
- reference ({N}): {slug list}
- discussion ({N}): {slug list}
- tutorial ({N}): {slug list}
- genealogy ({N}): {slug list}

### By tag
- {tag} ({N}): {slug list}

### High-degree nodes (most linked-to cards)
{top 5 by incoming link count, with count}

### Isolated cards (0–1 total links)
{list, with status}

### Specialization trees
{each rooted tree, indented}
  {root-slug}
    └─ {child-slug}
         └─ {grandchild-slug}

### Contrast pairs
{A} ↔ {B}
...
```

For large vaults (> 50 cards), abbreviate slug lists to counts.

---

## Step 10 — Produce the report

Structure the full report as follows. Omit sections that have no findings. Use `--gaps`, `--seeds`, or `--map` flags to limit output to specific sections.

```
# Synthesis report: {vault.name}
{date}  ·  {N} cards analyzed

{Vault map (§9)}

---

## Structural health
{Link density flags}
{Orphan list}
{See-also clusters}
{Specialization hierarchy flags}
{Application-of convergence flags}
{Contrast asymmetry summary}

---

## Gaps  ({N} confirmed, {N} proposed)

### Confirmed gaps (broken forward references)
{slug — referenced by: [list] — priority: high/medium/low}

### Proposed gaps (inferred)
{concept name — detection method — confidence: medium/low}

---

## Contradictions and duplicates
{Each flagged pair with the exact conflicting language or slug overlap}

---

## Vocabulary failures
{See-also clusters with candidate link type proposals}
{High see-also volume cards}

---

## Synthesis opportunities
{Family overview candidates}
{Tradeoff card candidates}
{Genealogy card candidates}

---

## Staleness
{stable cards not reviewed in > 365 days, sorted oldest first}

---

## Seed proposals  (if --seeds)
{One seed block per confirmed gap, then inferred gaps clearly labeled}

---

## Recommended next actions
{Ordered list of 3–5 highest-leverage actions for the vault maintainer, derived from
the findings above. Be specific: name the slugs, the action, and the expected outcome.}
```

---

## Constraints

- **Do not generate cards.** Produce seeds; let the generator do it.
- **Do not edit existing cards.** Flag issues; let the reviewer and human resolve them.
- **Distinguish confidence levels.** Broken forward references are confirmed gaps. Body-text and tag inferences are proposed gaps. Label clearly.
- **Do not over-flag contradictions.** A productive tension between two contrast-linked cards is not a contradiction. Flag only explicit thesis conflicts or definition collisions.
- **Prioritize by impact.** A gap referenced by five cards matters more than a gap referenced by one. A stale stable card at the hub of the graph matters more than an isolated draft. Rank findings by structural consequence, not by detection order.
- **Do not recommend deletion.** Orphans, duplicates, and stale cards are flagged for human review. The synthesizer does not destroy work.
