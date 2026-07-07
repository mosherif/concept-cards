# How to Use Concept Cards

A practical guide to the whole system: what it is, how the pieces fit, and how
to do the things you'll actually do — spawn a vault, generate a card, link
cards, promote, and keep instances in sync.

---

## 1. What the system is

A **Concept Cards vault** is a git-versioned, Obsidian-readable folder of
**cards** — each card a self-contained markdown treatment of one concept, with
a fixed structure and **typed links** to other cards. Cards are produced by AI
**skills** from **seeds**, and advance from `draft` to `stable` only by human
review. One **toolkit** (this repo) is the canonical template and factory;
each vault is an instance of it for a single **domain**. **Cross-vault links**
connect the same structural pattern across domains.

The point is a curated, navigable, versioned knowledge graph that an AI can
extend and a human can trust — not a wiki (which drifts) and not a chat history
(which is unstructured and unversioned).

---

## 2. The pieces

- **The toolkit** (`concept-cards-toolkit`):
  - `scaffolding/` — files copied **verbatim** into every vault: `CARD_TEMPLATE.md`
    (card structure), `LINK_VOCABULARY.md` (the typed-link semantics), the three
    skills, and `scripts/build_index.py` (index + structural linter).
  - `templates/` — files **rendered per vault** with `{{PLACEHOLDER}}`
    substitution: `_config.yaml`, `CLAUDE.md`, README, the three logs, and a
    `docs/` user guide.
  - `scripts/new_vault.py` (spawn a vault) and `scripts/check_drift.py`
    (report scaffolding/docs drift between a vault and the toolkit).
- **A vault** (one per domain): `cards/`, `proposals/` (seed inbox + skill
  outputs), `docs/` (human guide), the three append-only logs (`changelog`,
  `issues-log`, `frictions-log`), `_config.yaml`, `CLAUDE.md`, and the
  auto-generated `_index.{md,json}` / `_orphans.md`.
- **The four skills** (three vault-side in `.claude/commands/`; the seed skill
  runs producer-side in whatever conversation surfaces the concept — it lives at
  [`skills/concept-card-seed/`](skills/concept-card-seed/SKILL.md) and its output
  is specified in [`SEED-FORMAT.md`](SEED-FORMAT.md)):
  - `concept-card-seed` — turns a surfaced concept into a seed artifact (in any
    conversation; strict mode — produces *only* the seed).
  - `concept-card-generator` — turns one seed into one draft card.
  - `concept-card-reviewer` — lints cards against the scaffolding; runs the
    `--promote` gate.
  - `concept-card-synthesizer` — analyzes a whole vault for gaps, clusters, and
    contradictions; proposes seeds. (The "what to card next" tool.)

---

## 3. The card model

Every card has YAML frontmatter (immutable `slug`, `domain`, exactly one
`framing`, `status`, `version`, `tags`, the six `links` keys, `cross_vault`,
`sources`, and a verbatim `seed.prompt`) and seven fixed body sections:
one-line definition, Summary, Deep dive, Examples, Pitfalls and misconceptions,
Adjacent topics, Sources. See `scaffolding/CARD_TEMPLATE.md`.

- **Framings** (pick one): `reference` (what it is), `discussion` (a tension/
  tradeoff), `tutorial` (how to recognize/handle), `genealogy` (history/lineage).
- **Link types** (`scaffolding/LINK_VOCABULARY.md`): six in-vault —
  `prerequisite`, `specialization`, `contrast`*, `application-of`,
  `superseded-by`, `see-also`* (* = symmetric, must be mirrored on both cards);
  two cross-vault — `analog-of`, `see-also`.
- **Tags vs links:** tags are free-form grouping (search aids), defined per
  vault in `_config.yaml`; links are typed graph edges. Group a *family* of
  sibling cards by a shared tag; reserve `see-also` for genuinely illuminating
  pairs (heavy see-also is a signal the vocabulary or scoping is off).

---

## 4. The lifecycle

```
concept surfaces → concept-card-seed → seed → concept-card-generator → draft card
   → human review → (mirror links, build_index) → commit
   → … later … → concept-card-reviewer --promote → stable
```

- New cards start `draft` and carry generator appendix sections
  (`Generator notes`, `Proposed additional links`); those are removed **at
  promotion**.
- `draft → stable → needs-review` are the live transitions; `deprecated`
  (paired with exactly one `superseded-by`) is terminal but the card is kept.
- `version` bumps only on a **thesis** change — never for typos, links, or
  status. Git carries file history; `version` carries semantic history.

Seeds come from three places: **mining** a corpus, **synthesizing** from
general knowledge, or the **synthesizer** surfacing a gap. All three feed the
same generator.

---

## 5. Multiple vaults and cross-vault links

**One vault per domain** (D5). A card's `domain` must equal the vault's; the
reviewer rejects mismatches. A concept in a different domain belongs in a
different vault. When the *same structural pattern* recurs across domains,
connect them with a cross-vault `analog-of` (or a looser `see-also`):

1. Register the target vault in the source vault's `_config.yaml` under
   `cross_vaults` (do this **before** creating the link).
2. Add the entry to the card's `cross_vault` list (`{vault, slug, type}`).
3. Annotate it in the card's Adjacent topics under `### Cross-vault` using
   prose (cross-vault wikilinks don't render in Obsidian).

Cross-vault links are deliberately authored and human-verified — there is no
cross-vault `application-of`, so an applied card that *uses* a foundational
concept is recorded as its `analog-of`. This is how applied vaults (e.g.
distributed-systems) connect down to foundational ones (e.g. queueing-theory).

---

## 6. How to … (quick reference)

**Spawn a vault**
```
python scripts/new_vault.py /path/to/<name>-cards \
  --name <name>-cards --domain <domain> --description "…"
```
Then edit the new `_config.yaml` (add domain `tag_conventions`), register any
`cross_vaults`, run `python scripts/build_index.py`, and make the initial
commit. (Spawner commits nothing — per D7, the human commits.)

**Generate a card** — drop a seed in the vault's `proposals/new-cards/` (or
pass inline) and run `/concept-card-generator <seed>`. It writes one draft card,
preserves the seed verbatim, surfaces forward references and symmetry
obligations, and does **not** author companion cards (D2).

**Link two cards** — add the slug to the source card's `links.<type>`; if the
type is symmetric (`contrast`/`see-also`), add the mirror on the target in the
same edit; annotate both in Adjacent topics; run `build_index.py`. Link
additions do not bump `version`. (See any vault's `docs/walkthroughs/linking-cards.md`.)

**Promote a card** — `/concept-card-reviewer --promote cards/<slug>.md`. If it
passes: remove the appendix sections, set `status: stable` and `last_reviewed`
to today, apply outstanding mirror obligations, rebuild, commit. (See
`docs/walkthroughs/revising-and-promoting-a-card.md`.)

**Keep a vault in sync with the toolkit** —
`python scripts/check_drift.py /path/to/vault` (scaffolding is content-checked;
docs are presence-checked). Improvements land in the toolkit first, then sync
out; record divergences in the vault's `changelog.md`.

**Find what to card next** — run `/concept-card-synthesizer` (optionally
`--seeds`) on a vault for a gap report and ready-to-generate seed proposals.

---

## 7. Discipline that keeps it trustworthy

- **Claude proposes; the human edits and commits** (D7). Skills write cards and
  proposals; they don't promote or commit.
- **One card per deliberate commitment** (D2). Forward references stay forward
  references; companion cards need their own seeds.
- **Operational/meta docs go in `docs/` or the toolkit, never in `cards/`** —
  cards are domain concepts; "how to run the vault" has no domain.
- **Surface, don't absorb.** When a spec conflicts, a seed is ambiguous, or a
  decision is the architect's, log it (`issues-log.md`) and flag it rather than
  resolving silently.
- **The directory is authoritative.** On any conflict, the files win over
  memory or chat. `build_index.py` exits non-zero on structural violations;
  keep it green.

The per-vault `CLAUDE.md` is the load-bearing file for any agent working in a
vault — it holds the locked decisions D1–D11, the vocabulary, the three logs,
and the when-to-push-back triggers. Read it first.
