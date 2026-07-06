# User Guide — systems-thinking-cards Concept Cards Vault

This directory holds **human-facing user documentation** for the Concept Cards system as instantiated in this vault. If you are a human curator — adding cards, linking them, reviewing, promoting, maintaining the graph — start here.

If you are an **AI agent**, start at the vault root's `../CLAUDE.md` instead. That file holds the agent project instructions, the locked decisions D1–D11, and the load-bearing rules for any agent working in the vault. The two layers have different audiences and scopes; both are authoritative for their lanes.

---

## What these docs are (and are not)

These docs cover **how to operate the vault**: how a concept becomes a card, how cards are linked, how they are revised, promoted, and deprecated, and how the skills (`concept-card-seed`, `concept-card-generator`, `concept-card-reviewer`, `concept-card-synthesizer`) fit together.

They are **not** a tutorial on the systems-thinking concepts the cards capture — for that, read the cards themselves. Operational guidance lives here in `docs/` precisely because it is not domain content: a card's `domain` field must match the vault's domain, so "how to run the vault" can never be a card. Keep that boundary clean.

---

## The seed → card → maintenance lifecycle

```
   [host conversation]              [this vault]                          [over time]
        │                               │                                     │
   concept surfaces                     │                                     │
   invoke concept-card-seed             │                                     │
        │                               │                                     │
        seed artifact ───────────► inbox (proposals/new-cards/)               │
                                        │                                     │
                                   concept-card-generator ──► card (draft)    │
                                        │                                     │
                                   human review + mirror links                │
                                        │                                     │
                                   build_index.py + commit                    │
                                        │                                     │
                                        └──────────────────────────► review, link, revise,
                                                                       promote, deprecate
```

Stages up to the first commit are covered in **Adding a card**. Everything to the right — the long tail of curation — is covered in **Linking cards** and **Revising and promoting a card**.

---

## Walkthroughs

- **[Adding a card](walkthroughs/adding-a-card.md)** — the intake workflow: seed → generator → review → mirror → index → commit.
- **[Linking cards](walkthroughs/linking-cards.md)** — choosing a link type, adding it, satisfying symmetry, annotating, and linting; plus cross-vault links.
- **[Revising and promoting a card](walkthroughs/revising-and-promoting-a-card.md)** — version bumps, the `draft → stable` promotion gate, status regressions, and deprecation.

Add vault-specific examples to each walkthrough as you exercise the workflows — the system's first vault anchored every walkthrough to concrete cards from its own history, and yours should too.

---

## When stuck

- **`build_index.py` exits 1 with violations** — the lint output names the broken invariant. See `../LINK_VOCABULARY.md` §9 and the script's docstring (`../scripts/build_index.py`). Common cases: asymmetric `contrast`/`see-also` (a mirror was missed), filename/slug mismatch (an incomplete rename), missing `links` keys (all six are required even when empty).
- **A skill surprises you** — read the skill file in `../.claude/commands/{skill-name}.md`. Each skill's procedure is fully documented; surprises usually mean an ambiguous seed or an unexpected default.
- **Unsure whether to do X under the locked decisions** — `../CLAUDE.md` "When to push back" lists the trigger cases. If yours fits, append to `../issues-log.md` and stop rather than absorbing the decision silently.
- **You want the history** — read the three append-only logs in order: `../changelog.md` (stable-artifact changes), `../issues-log.md` (open and resolved questions), `../frictions-log.md` (empirical pain).
