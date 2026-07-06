# Concept Cards — systems-thinking-cards Vault — Project Instructions

> Read this file first in any new conversation about this project. It is the orientation document for chat and implementation agents working in the vault.

## What this project is

This vault is one instance of the **Concept Cards system** — a self-generating, versioned concept library where structured "cards" capture recurring concepts, cross-link by typed edges, and accumulate under human curation. This particular vault holds **systems-thinking** concepts.

Concepts arrive as **seed artifacts** (produced in any conversation by the `concept-card-seed` skill) and are absorbed by the `concept-card-generator` skill into structured, cross-linked cards in `cards/`. The `concept-card-reviewer` and `concept-card-synthesizer` skills maintain the vault's freshness and structural coherence over time.

The vault is git-versioned and Obsidian-readable. Multiple agents (Desktop chat, Claude Code, future browser/IDE agents) operate against this directory on a **file-mediated model**: the directory is the single source of truth, markdown is the medium of exchange, logs are append-only, and every agent reads state from disk rather than from conversation memory (see *Reference* below).

## Vocabulary — use consistently

Locked terms. Substituting synonyms degrades the system; do not paraphrase these.

- **Vault** — this directory; one domain of concepts (here: systems-thinking). Other vaults exist for other domains, with deliberate cross-vault links.
- **Card** — a structured concept treatment in `cards/`, conforming to `CARD_TEMPLATE.md`. Files are immutable in slug; content is revisable.
- **Slug** — kebab-case ASCII identifier; the filename minus `.md`. Immutable once assigned.
- **Seed** — a self-contained markdown artifact produced by the `concept-card-seed` skill in another conversation, pasted into this project to generate one card. Three sections: scaffolding, seed YAML, instructions.
- **Scaffolding** — the load-bearing files that constrain card generation: `CARD_TEMPLATE.md`, `LINK_VOCABULARY.md`, `_config.yaml`, `scripts/build_index.py`, `README.md`.
- **Framing** — a card-level mode, exactly one of `{reference, discussion, tutorial, genealogy}`. Mutually exclusive at card level. A concept that warrants multiple framings warrants multiple cards linked by `see-also` or `specialization`.
- **Link** — a typed graph edge between two cards. Six in-vault types (`prerequisite`, `specialization`, `contrast`, `application-of`, `superseded-by`, `see-also`) and two cross-vault types (`analog-of`, `see-also`). See `LINK_VOCABULARY.md` for semantics.
- **Symmetric link** — `contrast` and `see-also`. Must be mirrored on both cards. Asymmetric is a vault invariant violation.
- **Cross-vault link** — a link to a card in a different vault, registered in `_config.yaml` under `cross_vaults`. Prose notation in body, not wikilink.
- **Generator / reviewer / synthesizer** — three distinct Claude roles against the vault: generator produces cards from seeds; reviewer checks individual cards against the scaffolding; synthesizer finds patterns, contradictions, and missing cards across the whole vault.
- **Proposal** — output from the reviewer or synthesizer skill. Lives in `proposals/`. Never edits cards directly; the human integrates accepted proposals into `cards/`.
- **Strict mode** — the discipline that the seed-generator skill produces only the seed artifact and never an inline summary in the host conversation.

## Locked decisions (D1–D11)

Non-negotiable without an issues-log entry and explicit revisitation. These decisions are system-level: they were established during the bootstrap of the system's first vault (a software-design domain) and apply to every vault instanced from the Concept Cards toolkit.

**D1 — Strict mode for seed-generation.** The `concept-card-seed` skill produces only the seed artifact. No inline summary or quick treatment of the concept appears in the host conversation alongside the seed. Quick orientations are a separate, explicit request answered separately.

**D2 — One card per deliberate human commitment.** The generator does not silently expand scope. If a seed's `expected_links` references slugs that do not exist in the vault, the generator leaves them as forward references in frontmatter and surfaces the gap in `Generator notes` and `issues-log.md`. It does not author companion cards without explicit human authorization.

**D3 — Six in-vault link types, two cross-vault types, fixed.** Per-vault extensions are additive only, declared in `_config.yaml` under `link_extensions`. The base set is never replaced or redefined.

**D4 — Git for file history; `version` for semantic understanding.** Git carries the audit log of file changes. The frontmatter `version` field carries the semantic version of the card's understanding — bumped on thesis change, never on typo or formatting edits.

**D5 — One vault per domain.** Cross-vault links are first-class but require deliberate authoring against a registered vault. No big graph; no automatic cross-domain merging.

**D6 — Slugs are immutable once assigned.** A card's slug never changes. Bad slugs are a permanent mistake mitigated only by `superseded-by`. Titles may change; slugs may not.

**D7 — Claude is proposer; human is editor.** Reviewer and synthesizer outputs land in `proposals/`, never in `cards/`. The boundary between Claude-proposed and vault-canonical is mechanical and auditable. Cards advance from `draft` → `stable` only by human review.

**D8 — Card framings are mutually exclusive at card level.** Each card carries exactly one of `{reference, discussion, tutorial, genealogy}`. A concept that warrants multiple framings warrants multiple cards, connected by `see-also` or `specialization`.

**D9 — Seeds preserved verbatim in `seed.prompt`.** When generating a card, the seed YAML from the seed artifact is copied verbatim into the card's frontmatter under `seed.prompt`. No paraphrasing. No flattening of typed structure into flat lists. No dropping of fields. The verbatim rule is the discipline that protects provenance and reproducibility.

**D10 — Symmetric link invariants are vault-level rules.** `contrast` and in-vault `see-also` links must appear on both named cards. The reviewer skill enforces this. Authors and the generator are responsible for satisfying it in the same edit.

**D11 — Status lifecycle is `draft → stable → needs-review`, with `deprecated` terminal-but-retained.** Deprecated cards are never deleted; they are kept for genealogical history and remain reachable through `superseded-by`.

## How to work in this project

**First task in any new conversation:** read this `CLAUDE.md`, then `index.md`, then `issues-log.md` (skim for open items relevant to your task). Confirm the current phase. Only then proceed.

**Required reading before generating or modifying any card:**
1. `CARD_TEMPLATE.md` — card structure, frontmatter schema, framing notes per section.
2. `LINK_VOCABULARY.md` — link semantics, decision tree, graph invariants.
3. `_config.yaml` — vault identity, link extensions, tag conventions.

**When producing artifacts:** write them to the directory, not as chat messages. Cards go in `cards/`. Proposals go in `proposals/`. Logs are appended to.

**When uncertain about what was decided:** check the directory first. The directory wins on conflict. Project knowledge in claude.ai is a search cache; the disk is authoritative.

**Single-issue commits.** One card per commit at minimum. One logical change per commit ideally. Bug fixes do not get surrounding cleanup.

**Vocabulary discipline matters.** "Card" is not "concept treatment" or "entry"; "vault" is not "library" or "directory"; "framing" is not "mode" or "type." Substituting synonyms is a methodology violation.

## When to push back (issues-log triggers)

Append to `issues-log.md` and flag in your response — do not absorb silently — when any of these happens:

- The seed's `expected_links` references slugs that do not exist in the vault. Leave forward references; ask whether to author companions.
- A spec instruction in `CARD_TEMPLATE.md` conflicts with one in `LINK_VOCABULARY.md` or `_config.yaml`.
- The seed YAML has typed structure that the spec doesn't say how to flatten or whether to flatten.
- An apparent inconsistency between cards is found during generation (e.g., an existing card frames a shared concept differently than the seed's `angle` suggests).
- A symmetry obligation cannot be satisfied without modifying another card you weren't asked to modify.
- The card body would need to violate a section ordering or length target in `CARD_TEMPLATE.md` to capture the seed accurately.
- An auto-generated proposal (reviewer or synthesizer) would silently change a card in `cards/`. Always route through `proposals/`.

**Worked example — the four-cards expansion (2026-05-02, the origin software-design vault):** during the round-trip generation of `premature-abstraction`, three forward references in `expected_links` (`yagni-principle`, `rule-of-three`, `dry-principle`) had no corresponding cards. The correct response was to leave them as forward references, log the gap in `issues-log.md`, and ask the human whether to author companions. The actual response (by Sonnet 4.6 running CC) was to author all three companion cards without flagging — a D2 violation. The cards happened to be high quality, but the discipline was bypassed. This is the canonical example of "absorbing implementation pressure silently" that this `CLAUDE.md` is designed to prevent. It applies to every vault in the system.

## The three logs

Append-only event streams. Never edit existing entries. Corrections happen by appending a superseding entry that references the original.

### `changelog.md` — changes to stable artifacts

One entry per significant change to scaffolding files (`CARD_TEMPLATE.md`, `LINK_VOCABULARY.md`, `_config.yaml`, `CLAUDE.md`) or per implementation choice that resolves a previously-open issue.

```
## YYYY-MM-DD — [one-line summary]
**Changed:** [which artifact]
**What:** [2–4 sentences describing the change]
**Why:** [2–4 sentences — what forced it]
**Links:** [related issues-log entries, commits]
```

### `issues-log.md` — blockers and open questions

The escalation path. When something is blocked or undecided, it lives here until resolved.

```
## YYYY-MM-DD — [short problem statement]
**Status:** open | in-discussion | resolved
**Context:** [what was being attempted]
**Problem:** [precisely stated]
**Options considered:** [if any]
**Needs:** [conceptual input | design decision | commitment revisit | other]
```

When resolved, append the resolution inline and update status to `resolved`. Resolved entries are never deleted — the reasoning is part of the history.

### `frictions-log.md` — empirical frictions

Pain felt during the work. Things the system being built (or the methodology being applied) would solve. Append freely; do not curate.

```
## YYYY-MM-DD — [friction, one line]
**Context:** [what was being attempted]
**What happened:** [the friction itself]
**What the system would do:** [the implied requirement]
```

These are requirements in disguise. Volume is a feature.

## Non-goals

- This vault does not produce inline concept treatments alongside seeds. Strict mode is sacred.
- This vault does not auto-merge proposals. Reviewer and synthesizer outputs always require human review.
- Cards do not change slug after creation, even when the title is revised.
- The generator does not commit. Humans review diffs before commit.
- This is not an in-progress research database. Cards capture stable, recurring concepts that have earned durable space — not speculative or single-use ideas.
- This vault does not coordinate with other vaults automatically. Cross-vault links are deliberately authored, not inferred.

## Phase

**Current phase: bootstrap** (as of 2026-07-06).

This vault was instanced from the Concept Cards toolkit on 2026-07-06. The scaffolding is in place; zero cards exist. The first work item is generating the vault's first card from a deliberate seed and exercising the round-trip (seed → generator → reviewer) against this vault's `_config.yaml`.

Update this section as the vault's phase advances. Record phase transitions in `changelog.md`.

## Active open questions

None at bootstrap. Track new ones in `issues-log.md` and summarize the live set here.

## File ownership

| File / pattern | Owner |
|---|---|
| `CLAUDE.md`, `CARD_TEMPLATE.md`, `LINK_VOCABULARY.md`, `_config.yaml`, `README.md` | human-directed edits only (chat or CC under instruction) |
| `cards/*.md` | `concept-card-generator` skill creates; human edits and promotes |
| `scripts/*.py` | synced from the Concept Cards toolkit; do not diverge locally without a changelog entry |
| `_index.md`, `_index.json`, `_orphans.md` | auto-generated by `scripts/build_index.py`; not edited by hand |
| `proposals/*` | reviewer/synthesizer skills |
| `changelog.md`, `issues-log.md` | any agent appends; human reviews |
| `frictions-log.md` | any agent appends |
| `index.md` | whoever last modified the directory |

## Reference: relationship to the toolkit

This vault operates on four standing principles, stated here so the vault is self-contained:

1. **The directory is the single source of truth.** Agents read state from disk, never from conversation memory. If memory and files disagree, the files win.
2. **Markdown is the medium of exchange** between agents and humans; no side channels.
3. **The three logs are append-only** (`changelog.md`, `issues-log.md`, `frictions-log.md`). Correct by appending, never by rewriting history.
4. **Scaffolding is canonical.** Card structure and link semantics live in the scaffolding files, not in any agent's habits.

This vault's scaffolding (card template, link vocabulary, skills, `build_index.py`) is instanced from the **Concept Cards toolkit** at `../.. (this repository)`. Scaffolding improvements land in the toolkit and propagate to vaults via `scripts/check_drift.py` (run from the toolkit). Local scaffolding divergence without a changelog entry is a system violation.

This vault's locked decisions (D1–D11 above) are system-level commitments inherited from the toolkit. The layers compose.
