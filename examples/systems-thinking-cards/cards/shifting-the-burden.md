---
title: Shifting the burden
slug: shifting-the-burden
domain: systems-thinking
framing: discussion
status: draft
created: 2026-07-06
last_reviewed: 2026-07-06
version: 1
tags: [archetype]
links:
  prerequisite: [balancing-loop, reinforcing-loop]
  specialization: []
  contrast: []
  application-of: []
  superseded-by: []
  see-also: []
cross_vault: []
sources:
  - "Peter Senge, The Fifth Discipline (1990)"
  - "Donella Meadows, Thinking in Systems (2008)"
seed:
  prompt: |
    slug: shifting-the-burden
    title: Shifting the burden
    domain: systems-thinking
    framing: discussion
    justification: >
      First archetype card: demonstrates how loop-type primitives compose
      into a named recurring pattern with a real tension in it.
    angle: >
      The tension between symptomatic and fundamental responses when both
      are genuine balancing loops — and how the quick fix erodes the capacity
      the real fix depends on.
    expected_links:
      prerequisite: [balancing-loop, reinforcing-loop]
      specialization: []
      contrast: []
      application-of: []
      see-also: []
  generated_by: claude-fable-5
  generated_at: 2026-07-06
---

> Shifting the burden is the archetype in which a symptomatic fix relieves a problem faster than the fundamental fix, and thereby erodes it.

## Summary

Shifting the burden names a recurring three-loop structure. A problem symptom can be relieved two ways: a **symptomatic** response (fast, cheap, addresses the symptom) and a **fundamental** response (slow, expensive, addresses the cause). Both are balancing loops on the same symptom — and because the symptomatic loop closes the gap faster, it wins by default whenever the symptom spikes.

The tension is that the two loops are not independent. Each pass through the quick fix reduces the pressure that would have funded the real fix, and often — via a **reinforcing** side-effect loop — degrades the very capacity the fundamental response needs: skills atrophy, the fix's owner becomes indispensable, dependency deepens. The system slides toward permanent reliance on the patch.

This is a discussion card because the pattern names a genuine tradeoff, not a prohibition: symptomatic responses are sometimes exactly right. The judgment is about *which loop is being fed over time*.

## Deep dive

The structure has three parts: two balancing loops sharing one symptom stock, and a reinforcing loop hanging off the symptomatic one. The asymmetry that drives everything is **delay** — the symptomatic loop corrects in hours or days, the fundamental loop in months. Under pressure, the fast loop always fires first, and each firing lowers the symptom that was the only signal recruiting effort toward the fundamental loop.

### The dependency spiral

The reinforcing side-effect is what turns a preference into a trap. Every symptomatic pass makes the next fundamental attempt harder: the expert who hand-patches production becomes load-bearing; the painkiller masks the signal a diagnosis would need; the emergency budget line becomes the budget. Capacity for the fundamental response is a stock, and the archetype quietly drains it.

### When the quick fix is right

Symptomatic response is legitimate triage when the symptom is dangerous, when it buys time explicitly allocated to the fundamental fix, or when the fundamental fix is genuinely unavailable. The archetype describes drift, not any single decision — the failure mode is the *standing pattern* where relief substitutes for repair and nobody re-decides.

### Escaping

Interventions that work share one shape: keep the fundamental loop fed while the symptomatic loop runs. Make the quick fix deliberately inconvenient or time-boxed; route every symptomatic use into a visible ledger (each patch files the repair ticket); protect fundamental-loop capacity as a budget line rather than a residual. Simply banning the quick fix usually fails — the symptom is real, and the ban gets overridden at the first spike.

## Examples

### Example: firefighting versus root-cause engineering

An on-call team hand-restarts a flaky service on every page (minutes, works every time). The restart erases the urgency that would justify the week-long fix, and the restart runbook knowledge concentrates in two people who become permanently on-call. Two quarters later the "temporary" runbook is load-bearing infrastructure.

### Example: contractor dependence

An organization facing a skills gap hires specialists (fast balancing loop) instead of training staff (slow one). Each engagement delivers, and each delivery removes the pain that would have funded training — while internal skill (the fundamental loop's capacity stock) atrophies from disuse. The reinforcing loop completes: the next gap is wider, making contracting look even more obviously correct.

## Pitfalls and misconceptions

- **"The lesson is: never use quick fixes."**
  The archetype is about structural drift, not individual choices. Triage is fine; unexamined *standing* triage that defunds the real fix is the pattern.

- **"We'll do the real fix once things calm down."**
  The quick fix is what prevents things from staying urgent enough to fund the real fix. "Calm" produced by the symptomatic loop is the mechanism of the trap, not a window before it.

- **"This is just procrastination with extra steps."**
  Procrastination is a person deferring; this is a structure selecting. The archetype persists across staff turnover because the loop delays, not the personalities, do the choosing.

## Adjacent topics

### Prerequisites
- [[balancing-loop]] — Both the symptomatic and fundamental responses are balancing loops on the same symptom; the archetype's asymmetry is their delay difference.
- [[reinforcing-loop]] — The dependency spiral that locks the pattern in is a reinforcing side-effect loop draining fundamental capacity.

## Sources

1. Peter Senge, *The Fifth Discipline* (1990) — Names the archetype, including the "eroding goals" and addiction variants this card compresses.
2. Donella Meadows, *Thinking in Systems* (2008) — The addiction framing: the trap as a drift of responsibility from system to intervenor.

## Generator notes

- Framing `discussion` taken from the seed; the archetype names a tension (symptomatic vs. fundamental) rather than a category, per CARD_TEMPLATE §4 defaults.
- This card remains `draft` pending human review (D11); it is the vault's first archetype card and sets the pattern for how archetypes cite loop-type prerequisites.
