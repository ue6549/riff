# Research: [FEATURE]

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Source revision examined**: [sha] | **Date**: [DATE]

<!--
  RIFF TEMPLATE (project-local; no core equivalent). Persona: technical investigator recording source-grounded evidence, findings and alternatives.
  Written by /speckit-plan only when the investigation is more than a few lines. plan.md cites rows here by ID and does not repeat them.
  Writing: docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts. Labels: docs/adlc/requirements-readiness.md section 3
  (SRC only for executable code, with `file:lines @ sha`; DOC, TEST, PROVIDER, APPROVED, EXT-DOC, REC, ASSUMED, OPEN).
  Facts, assumptions and recommendations stay visibly separate. State what you did not read. Replace every [bracketed placeholder].
-->

## Questions investigated

[The questions the design depends on, one line each, with an ID (Q-01...).]

## Evidence

| ID | Claim | Label | Source (`file:lines @ sha`, KB/CF ID or doc) | Re-read after 926d3d0? |
|---|---|---|---|---|
| E-01 | | | | |

## Findings

[Per question: what the evidence shows, in plain sentences, citing E-nn. Disagreements between KB and source are recorded here (propose a DD-nn/COQ-nn row), not silently resolved.]

## Execution paths traced

[For each path the design depends on: entry point, callers, control and data flow, state changes, consumers, with evidence IDs. Instance or resource creation, selection, registration, population and destruction; threading, cancellation, reentrancy; build conditions and flags; existing tests and verification infrastructure. A declaration, class, comment or registry entry is not evidence of use: show the callers, or label the claim DOC/ASSUMED.]

## Legacy, unused or duplicated paths (only those that matter to this design)

[Mechanism, why it looks legacy or unused, what you checked (indirect callers, generated bindings, dynamic dispatch, conditional compilation), and the conclusion with its label. No unrelated dead-code cleanup.]

## Knowledge discrepancies and proposed corrections

[Where KB, comments or earlier research disagree with source: what each says, the evidence, a proposed correction (DD-nn/COQ-nn row proposal). Do not edit shared knowledge from here.]

## Alternatives and trade-offs

*Only real alternatives the spec or evidence leaves open. If the spec or an approved contract forces one approach, say so and cite it. Mark a favored option `REC`; it is not a decision.*

| Option | Description | Pros | Cons / risks | Compatibility impact | Recommendation |
|---|---|---|---|---|---|

## Not read or not verified

[What you did not read, and claims that stay `DOC` or `ASSUMED`.]
