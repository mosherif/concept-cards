---
title: Feedback loop
slug: feedback-loop
domain: systems-thinking
framing: reference
status: stable
created: 2026-07-06
last_reviewed: 2026-07-06
version: 1
tags: [foundational]
links:
  prerequisite: [stocks-and-flows]
  specialization: []
  contrast: []
  application-of: []
  superseded-by: []
  see-also: []
cross_vault: []
sources:
  - "Donella Meadows, Thinking in Systems (2008)"
  - "Peter Senge, The Fifth Discipline (1990)"
seed:
  prompt: |
    slug: feedback-loop
    title: Feedback loop
    domain: systems-thinking
    framing: reference
    justification: >
      The mechanism that makes systems behave rather than merely accumulate;
      required grounding for the loop-type and archetype cards.
    angle: >
      Define the closed causal chain precisely — stock to signal to flow and
      back — so the reinforcing/balancing distinction can be purely structural.
    expected_links:
      prerequisite: [stocks-and-flows]
      specialization: []
      contrast: []
      application-of: []
      see-also: []
  generated_by: claude-fable-5
  generated_at: 2026-07-06
---

> A feedback loop is a closed causal chain in which a stock's level influences a flow that in turn changes that same stock.

## Summary

A feedback loop exists whenever a system's state feeds back into the processes that change that state. The defining structure is circular causality through a stock: the stock's level is sensed (perhaps with delay and distortion), the signal drives a decision or physical response, the response alters a flow, and the flow changes the stock that started the chain.

Loops are what make systems *behave* — without them, stocks just drift under external flows. With them, systems seek goals, resist correction, amplify small differences, oscillate, and surprise their operators. Nearly every dynamic pattern this vault's other cards describe is some arrangement of feedback loops around stocks.

The loop concept is deliberately structural, not evaluative: identifying a loop says nothing yet about whether it stabilizes or destabilizes. That split is carried by the two loop-type cards that specialize this one.

## Deep dive

The anatomy of a feedback loop has four parts: a **stock**, a **sensing** of the stock (which may be delayed, sampled, or biased), a **rule** converting the sensed value into action, and a **flow** through which the action changes the stock. Any of the four can be physical or informational; a thermostat and a social norm are the same shape.

### Loops are defined by structure, not intent

A loop exists whether or not anyone designed it. Informal loops — reputation feeding hiring feeding output feeding reputation — behave with the same mathematics as engineered controllers. The analytical move is always the same: find the stock, then trace how its level comes back around to its own flows.

### Delays are part of the loop

The sensing and response steps take time, and the delay is not an imperfection to abstract away — it is a structural property that determines behavior. A loop that would be smoothly stabilizing with instant response will overshoot and oscillate when its correction arrives late. Same polarity, different delay, qualitatively different behavior.

### Dominance shifts

Real systems contain many loops sharing stocks, and behavior at any moment reflects whichever loop currently dominates. Growth phases end not because the growth loop disappears but because a limiting loop gains strength. Reading a system means asking which loop is dominant now and what would shift dominance.

## Examples

### Example: a hiring pipeline that regulates itself

Open headcount (stock) is sensed weekly; recruiting effort (flow rule) scales with openings; hires drain the stock. The loop seeks zero openings. The multi-week delay between effort and signed offers makes the loop overshoot after sudden growth targets: by the time early recruiting lands, effort is still high, and the team overshoots headcount.

### Example: word-of-mouth product growth

Users (stock) generate recommendations proportional to their number; recommendations drive sign-ups (inflow); more users generate more recommendations. The loop's gain compounds — the signature of a loop whose feedback amplifies rather than corrects, unpacked in the reinforcing-loop card.

## Pitfalls and misconceptions

- **"Feedback means someone giving an opinion."**
  Colloquial "feedback" is one instance (sensed output returning to influence behavior), but the concept is structural circular causality, not commentary.

- **"A causal chain that eventually returns is automatically important."**
  Loop existence is cheap; loop *strength* and *delay* determine relevance. Weak loops are legitimately ignorable until conditions strengthen them.

- **"Loops can be understood one at a time."**
  Single-loop analysis explains single behaviors, but real trajectories come from loops trading dominance. Isolating one loop is a modeling step, not a conclusion.

## Adjacent topics

### Prerequisites
- [[stocks-and-flows]] — The loop's circular chain runs through a stock; without the stock/flow distinction, "the state feeds back into its own rate of change" cannot be stated precisely.

## Sources

1. Donella Meadows, *Thinking in Systems* (2008) — Defines feedback as the mechanism by which stocks regulate themselves, with the thermostat and population examples this card compresses.
2. Peter Senge, *The Fifth Discipline* (1990) — Establishes circular causality as the core perceptual shift of systems thinking, against event-chain explanation.
