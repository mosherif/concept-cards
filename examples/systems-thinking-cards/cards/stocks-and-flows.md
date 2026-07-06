---
title: Stocks and flows
slug: stocks-and-flows
domain: systems-thinking
framing: reference
status: stable
created: 2026-07-06
last_reviewed: 2026-07-06
version: 1
tags: [foundational]
links:
  prerequisite: []
  specialization: []
  contrast: []
  application-of: []
  superseded-by: []
  see-also: []
cross_vault: []
sources:
  - "Donella Meadows, Thinking in Systems (2008)"
  - "Jay Forrester, Industrial Dynamics (1961)"
seed:
  prompt: |
    slug: stocks-and-flows
    title: Stocks and flows
    domain: systems-thinking
    framing: reference
    justification: >
      The primitive vocabulary of system structure; every other card in the
      vault assumes it. Foundational cards get authored first.
    angle: >
      Distinguish the two element types precisely, so later cards can say
      "feedback loop" without re-deriving what accumulates and what moves.
    expected_links:
      prerequisite: []
      specialization: []
      contrast: []
      application-of: []
      see-also: []
  generated_by: claude-fable-5
  generated_at: 2026-07-06
---

> Stocks are accumulations that persist over time; flows are the rates that fill or drain them.

## Summary

Stocks and flows are the two primitive element types in the structure of any dynamic system. A stock is anything that accumulates and can be measured at an instant — water in a bathtub, cash in an account, trust in a relationship, bugs in a backlog. A flow is a rate that changes a stock over time — the faucet and the drain, income and spending, bug-introduction and bug-fixing.

The distinction matters because stocks give systems memory and inertia. A stock changes only through its flows, so it cannot jump: turning a faucet off does not empty the tub. Most counterintuitive system behavior — delays, momentum, overshoot — traces back to some stock that observers were treating as if it could respond instantly.

This card fixes the vocabulary that the vault's feedback and archetype cards build on.

## Deep dive

A stock is defined by three properties. It is measurable at a point in time, without reference to history ("the tub holds 40 liters *now*"). It changes only via its inflows and outflows — there is no third way. And it decouples its flows from each other: inflow and outflow can differ for long periods, with the stock absorbing the difference.

A flow is defined per unit of time and has no instantaneous value in the stock's units — asking "how much income is there right now?" only makes sense as a rate. Flows are where policies, decisions, and interventions live; stocks are where their consequences accumulate.

### Identifying stocks in the wild

The test is the freeze test: stop time, and whatever still has a value is a stock. Freeze a company and the headcount, cash, codebase size, and reputation are all still there; the hiring rate and burn rate are not. Quantities that survive the freeze accumulate; quantities that vanish are rates.

### Why the distinction is load-bearing

System behavior is dominated by its stocks' time constants. A stock drained by a small net outflow takes a long time to empty regardless of how urgently anyone wants it emptied; a stock filled for years cannot be rebuilt in weeks after a collapse. Mistaking a stock problem for a flow problem produces interventions that are correct in direction and useless in magnitude.

## Examples

### Example: technical debt as a stock

A team treats "we'll slow down feature work for two sprints" as a fix for accumulated technical debt. The debt is a stock built up over years; the two-sprint reduction in debt-creating flow barely changes its level. The freeze test would have set expectations: the stock persists until cumulative repair flow matches cumulative creation flow.

### Example: atmospheric CO₂

Emissions targets are flow targets, but climate outcomes track the stock of atmospheric CO₂. Halving emissions does not halve the problem — it slows the rate at which the stock keeps rising. The stock/flow confusion here is well documented: majorities of educated subjects, asked to sketch emissions paths that stabilize concentration, match the *shapes* of the curves instead of balancing inflow against outflow.

## Pitfalls and misconceptions

- **"If we stop the inflow, the problem is over."**
  Stopping the inflow freezes the stock at its current level; only an outflow reduces it. Backlogs, debts, and pollutant concentrations all persist after their causes stop.

- **"Stocks respond to effort."**
  Stocks respond only to net flow, integrated over time. Effort changes flows; the stock's size and time constant decide how long the effort takes to show.

- **"The distinction is only for physical quantities."**
  Intangibles accumulate the same way. Trust, reputation, morale, and skill are stocks — slow to fill, quick to drain through a large outflow event, and incapable of instant recovery.

## Adjacent topics

_No outgoing typed links; this is the vault's foundational card. Incoming links are visible in `_index.json` adjacency._

## Sources

1. Donella Meadows, *Thinking in Systems* (2008) — Chapter 1 establishes stocks and flows as the primitive vocabulary and the source of system memory.
2. Jay Forrester, *Industrial Dynamics* (1961) — The original formalization: levels and rates as the two variable types sufficient to model dynamic systems.
