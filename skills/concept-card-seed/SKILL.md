---
name: concept-card-seed
description: Generate a Concept Card seed — a self-contained handoff artifact that the user pastes into their Concept Cards vault project, where the actual card is generated. Use when the user wants to capture a concept that surfaced in conversation as a structured, durable, cross-linkable card in their concept library. Triggered by phrases like "make a concept card on [X]", "seed a card on [X]", "card-ify this concept", "generate a concept card seed", or "concept card on [X] in [framing] mode". Produces the seed in the host conversation only — the host conversation is never used to generate the card itself, preserving context hygiene.
---

# Concept Card Seed

## Purpose

Generate a **seed artifact** for a Concept Card without polluting the host conversation with the card's full treatment. The artifact is copy-pasted into a dedicated Concept Cards vault (spawned from the Concept Cards toolkit: Obsidian-readable, git-versioned, with its own conventions), where the sibling `concept-card-generator` skill produces the actual card.

This skill is the **bridge** between concepts surfacing in any conversation and a durable, cross-linked concept library. It deliberately does NOT generate card content itself — that is the vault's job.

**Key distinctions:**

| | This skill | concept-card-generator (vault-side) |
|---|---|---|
| Where it runs | Any conversation | The dedicated Concept Cards vault |
| What it produces | A seed artifact | An actual card file in the vault |
| Context source | Host conversation framing | The seed + existing vault state |
| Output destination | Markdown the user copies | A file in `cards/` staged for commit |

## Strict Mode

This skill is **strict by design** (locked decision D1). It produces a seed artifact only — never an inline summary or quick treatment of the concept in the host conversation. If the user wants a quick orientation in the current conversation, that is a separate request answered separately.

The strict boundary protects two things:

1. **Host conversation context hygiene** — every card seeded here represents a deliberate decision to commit a concept to the library, not a casual aside.
2. **Vault quality** — cards are generated in the project that has full vault context, not in a conversation that happens to have raised the concept.

If the user asks for "just a quick summary here" alongside the seed, decline politely and offer to seed the card now and produce a quick orientation as a separate, explicit request.

## When to Generate

**Explicit triggers:**
- "Make a concept card on [X]"
- "Seed a card on [X]"
- "Card-ify this concept"
- "Generate a concept card seed for [X]"
- "Concept card on [X], discussion mode" (with explicit framing)
- "Add [X] to the [domain] vault"

**Required user-supplied inputs:**
- The concept name (will become title and slug source)
- Optionally: framing, target vault, expected links

**What NOT to do:**
- Never generate a seed unsolicited, even if a concept obviously deserves one. The user decides what enters the library.
- Never produce an inline summary of the concept in the host conversation alongside the seed.
- Never paste the seed directly into a vault — the user does the paste manually.

## Inputs to Capture

Before generating, gather (from user or by inference from the conversation):

| Input | Source | Notes |
|---|---|---|
| `title` | User | Human-readable concept name |
| `slug` | Derived | kebab-case from title; ask user to confirm |
| `domain` / vault | User | Which vault this card belongs to |
| `framing` | User or inference | One of: `reference`, `discussion`, `tutorial`, `genealogy` |
| `angle` | Conversation context | The specific lens the concept was being considered from |
| `justification` | Conversation context | Why this deserves a card; what recurring use it has |
| `expected_links` | Inference | Slugs of cards in the target vault that likely connect to this one |

**Framing inference rules** (when user doesn't specify):

- If the concept came up as a definition or rule → `reference`
- If it came up as a tradeoff or debate → `discussion`
- If it came up as "how to recognize / handle" → `tutorial`
- If it came up as historical / "where did X come from" → `genealogy`

When ambiguous, default to `discussion` and surface the choice to the user explicitly so they can override.

**Justification check:** Before generating, internally verify the seed has a real justification beyond "this came up." A concept worth a card has either recurring relevance, foundational status, or cross-domain analogs. If the justification is thin, ask the user to confirm before producing the seed. This is the cheap commitment moment that protects the library from sprawl.

## Output Structure

A single markdown artifact with two delimited sections. (Vault creation is not this skill's job — vaults are spawned from the toolkit with `scripts/new_vault.py`, which installs all scaffolding. Seeds assume the vault exists.)

````markdown
# Concept Card Seed: {Title}

<!-- ============================================================ -->
<!-- SECTION 1: SEED METADATA                                      -->
<!-- Machine-readable specification for this card.                 -->
<!-- ============================================================ -->

## Seed

```yaml
slug: {kebab-case-slug}
title: {Title}
domain: {domain}
framing: {framing}
justification: >
  {Why this deserves a card; recurring use; foundational status;
  cross-domain analogs.}
angle: >
  {The specific lens. Scopes the treatment without dragging host
  conversation specifics into the vault.}
expected_links:
  prerequisite: [{slugs}]
  specialization: [{slugs}]
  contrast: [{slugs}]
  application-of: [{slugs}]
  see-also: [{slugs}]
generated_by: {model}
generated_at: {YYYY-MM-DD}
host_conversation: {short-conversation-identifier-if-known}
```

<!-- ============================================================ -->
<!-- SECTION 2: GENERATION INSTRUCTIONS                            -->
<!-- The prompt the Concept Cards vault executes.                  -->
<!-- ============================================================ -->

## Instructions

Generate a concept card for the seed above, following `CARD_TEMPLATE.md`
and the vault's authoring conventions.

Specifically:

1. Read `_config.yaml` to confirm domain, link types, and any vault-local
   extensions to the base six link types.
2. Read existing cards in `cards/` whose slugs appear in `expected_links`
   to ensure the new card's framing is consistent with established usage.
3. Produce the card at `cards/{slug}.md` with frontmatter populated per
   schema and body sections drafted per template.
4. Set `status: draft`. The human reviews before promoting to `stable`.
5. Preserve the seed YAML in frontmatter under the `seed:` key, verbatim.
6. Run `scripts/build_index.py` to refresh `_index.md` and `_index.json`.
7. Stage the changes for commit; do not commit automatically.

Do not invent links beyond `expected_links` without flagging them
explicitly in a section at the end titled "Proposed additional links"
with reasoning for each. Do not author companion cards for forward
references (D2 — one card per seed).
````

## Link Vocabulary (for choosing `expected_links` without vault access)

Summarized from `LINK_VOCABULARY.md`, which is authoritative:

| Type | Reading of `A → B` | Symmetric? |
|---|---|---|
| `prerequisite` | Understanding B is required to understand A | No |
| `specialization` | A is a narrower, more specific form of B | No |
| `contrast` | A and B are best understood in opposition | Yes |
| `application-of` | A applies a principle from B in a specific domain | No |
| `see-also` | Related in a way no other type captures | Yes |

(`superseded-by` exists but never appears in seeds — new cards supersede nothing.) Cross-vault: `analog-of` (same structural pattern across domains) and `see-also` (weaker mention).

`see-also` is the escape hatch and should be the rarest. Heavy `see-also` usage signals a vocabulary gap and should be flagged.

## Generation Guidelines

**Confirm slug before output.** Slugs are immutable once cards exist. A bad slug now is a broken link forever. Show the proposed slug to the user and let them refine before generating the artifact.

**Keep `angle` tight.** Too thin and the generator defaults to a generic textbook treatment. Too thick and the host conversation specifics pollute the card. The right zone: enough to scope the treatment, nothing about the host conversation's particulars.

**Respect strict mode.** No inline summary of the concept in the host turn. Produce only the seed artifact. If the user asks for a quick orientation, treat that as a separate explicit request.

**Surface inferred choices.** When framing, expected_links, or other fields are inferred rather than user-specified, state the inference explicitly so the user can correct before pasting.

## Quality Checklist

Before finalizing, verify:

- [ ] Title is human-readable and unambiguous
- [ ] Slug is kebab-case, immutable-quality (won't need renaming)
- [ ] Domain corresponds to a real or planned vault
- [ ] Framing is one of the four canonical values
- [ ] Justification is concrete, not "this came up"
- [ ] Angle scopes the treatment without leaking host conversation specifics
- [ ] Expected links use slugs that exist or are likely to exist in the target vault
- [ ] Section delimiters are intact and HTML comments are correct
- [ ] No inline summary of the concept appears in the host conversation turn

## Output

Save the artifact as a markdown file named `concept-card-seed-{YYYY-MM-DD}-{slug}.md` (in whatever output location the host environment provides), or present it directly for copy-paste. Then add a brief note explaining:

1. Where to paste it: the target vault's `proposals/new-cards/` directory
2. That card generation happens in the vault (`/concept-card-generator`), not here

## Integration with the Other Concept Card Skills

| Skill | Runs in | Purpose |
|---|---|---|
| `concept-card-seed` (this) | Any conversation | Produce seed artifact for paste into the vault |
| `concept-card-generator` | The vault | Generate the actual card from a seed |
| `concept-card-reviewer` | The vault | Lint cards against scaffolding; run the promotion gate |
| `concept-card-synthesizer` | The vault | Find patterns, contradictions, missing cards across the vault |

This skill is the **producer-side** boundary of the system. The other three are **vault-side**, installed by `new_vault.py` into each vault's `.claude/commands/`, and assume filesystem access to the vault.
