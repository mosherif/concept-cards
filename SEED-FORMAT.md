# Seed format

A **seed** is the artifact that feeds the `concept-card-generator` skill: a small YAML block capturing a concept worth committing to a vault, authored at the moment the concept surfaces in a conversation. Seeds exist so that card generation is a *deliberate, single-card* act (D2) with durable provenance (D9) — the seed YAML is preserved verbatim inside the generated card's `seed.prompt` frontmatter, forever.

You can produce seeds with the [`concept-card-seed` skill](skills/concept-card-seed/SKILL.md) in any conversation (it runs producer-side — install it as a user skill in claude.ai/Claude Code, not in the vault), or write them by hand. Either way, the generator consumes the same schema.

## Schema

```yaml
slug: ""             # kebab-case. Immutable once assigned; becomes the card filename.
title: ""            # Human-readable.
domain: ""           # Must match the target vault's domain in _config.yaml (D5).
framing: ""          # reference | discussion | tutorial | genealogy. May be omitted;
                     # the generator infers from angle and flags the inference.
justification: ""    # Why this concept earns durable space in the vault.
angle: ""            # The specific aspect or tension the card should frame.
expected_links:      # Typed dict, by link type. Slugs may be forward references —
  prerequisite: []   # cards that don't exist yet; the generator records them and
  specialization: [] # does NOT author companion cards to satisfy them (D2).
  contrast: []
  application-of: []
  see-also: []
generated_by: ""     # Model (or "human") that produced the seed.
generated_at: ""     # YYYY-MM-DD.
host_conversation: "" # Where the seed surfaced (free-form; optional).
```

## Rules

- **One seed, one card.** A seed produces exactly one card per generator invocation. Forward references in `expected_links` stay forward references until a human authors deliberate seeds for them (D2 — see the four-cards incident in the toolkit README's Provenance section).
- **Verbatim preservation (D9).** Whatever shape the seed has — including a legacy flat `expected_links: [a, b, c]` list — is preserved byte-for-byte in the card. Don't "clean up" old seeds; the provenance is the point.
- **Seeds are strict-mode artifacts (D1).** A seed-authoring skill produces *only* the seed — no inline summary or mini-treatment of the concept in the host conversation. Quick orientations are a separate, explicit request.
- **Where seeds go.** Drop seed files in the target vault's `proposals/new-cards/`. Pending seeds appear in `_index.md` (built by `build_index.py`); the generator consumes them from there, archiving to `_consumed/` or deleting per the vault's `system.phase` setting.
- **`expected_links` drives lint.** `build_index.py` checks that every slug named in a card's preserved seed appears somewhere in the card's live links (`seed_prompt_drift`) — so a seed's link expectations are commitments the card must either honor or the human must consciously revise.

## Minimal hand-written example

```yaml
slug: goodharts-law
title: Goodhart's law
domain: systems-thinking
framing: discussion
justification: >
  Recurs in every conversation about metrics and incentives; deserves one
  canonical treatment instead of repeated re-derivation.
angle: >
  Why targeting a measure changes the system that produced it — the
  balancing loop that forms around the metric rather than the goal.
expected_links:
  prerequisite: [balancing-loop]
  specialization: []
  contrast: []
  application-of: []
  see-also: []
generated_by: human
generated_at: 2026-07-06
host_conversation: "metrics discussion"
```
