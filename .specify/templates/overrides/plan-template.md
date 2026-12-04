# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]

**Input**: Feature specification from `/specs/[###-feature-name]/spec.md` (G1 must be approved before planning)

**Note**: Filled in by the `/speckit-plan` command. Riff override of the core plan-template (project-local).

<!--
  RIFF RULES for the executing agent (lifecycle: docs/adlc/ADLC.md, phase 3 / gate G2):
  - Do not plan from an unapproved spec. If spec.md "G1 Record" is not approved, stop and say so.
  - Ground the plan in KB/source: cite KB/CF IDs and file:line spans; re-read spans changed after 7d2acbe. Current behavior is
    evidence, not intent. Load only the standards the loading matrix selects (docs/engineering/conventions.md section 5) and list
    applicable CS-* rule IDs. CS-* rules are PROPOSED: follow for new code, never call them approved.
  - Do not decide product behavior. A new behavioral/API/default/architecture/threading decision goes back to the requirements
    provider or maintainer as an Open Decision.
  - MANDATORY ARTIFACT: also create `test-plan.md` in the feature directory from the resolved `test-plan-template`
    (run `.specify/scripts/bash/resolve-template.sh test-plan-template --json` and use TEMPLATE_CONTENT). Plan is incomplete without it.
  - Alternatives: at least two real options (or an explicit reason only one exists) with trade-offs. Do not silently pick one that
    the spec leaves open; present the choice for G2.
-->

## Summary

[Primary requirement (FR/AC IDs) + proposed technical approach. Mark proposals as PROPOSED until G2.]

## Technical Context

**Language/Version**: [TypeScript/React, C++17, Objective-C++ (iOS), or combination]

**Primary Dependencies**: [React Native >=0.83 New Architecture (Fabric), JSI, UIKit, ... per constraints.md #6]

**Storage**: [N/A or ...]

**Testing**: [Jest, C++ tests (cpp/tests), manual iOS; known-red baseline from docs/engineering/validation.md]

**Target Platform**: iOS 15.1+ only (native); Android/Web: not supported

**Project Type**: library (`packages/rn-collection-view/`, package `riff`) + example app

**Performance Goals**: [measurable budgets from spec NFRs, or NEEDS CLARIFICATION. No invented or historical numbers presented as current]

**Constraints**: [threading, memory, compatibility, from spec and constraints.md]

**Scale/Scope**: [list sizes, windowing, etc.]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

[Check each principle in `.specify/memory/constitution.md`; list violations in Complexity Tracking.]

## Source and KB Evidence

| Claim | KB/CF ID | Source span | Re-read after 7d2acbe? |
|---|---|---|---|

## Affected Modules and Boundaries

[For each: TypeScript/React · C++ (LayoutCache, engines, ShadowNodes) · Objective-C++/UIKit · JS↔native boundary (JSI/Fabric/spec/codegen). Say "not affected" explicitly where true.]

## Alternatives and Trade-offs

| Option | Description | Pros | Cons / risks | Compatibility impact | Recommendation |
|---|---|---|---|---|---|

## Concurrency, Ownership and Lifecycle

[Threads/queues touched; thread confinement; shared state (LayoutCache is shared across threads, constraints #5); lock/atomicity; ownership and lifetimes; cancellation and reentrancy; stale callbacks; lifecycle (background, unmount, memory pressure).]

## Debug-Time Assertion Strategy

[Where thread/invariant assertions go and their debug vs release behavior. Decided separately from runtime error reporting.]

## Failure and Error Model

[Expected failures (recoverable results) vs typed error categories vs programming errors. Signaling mechanism per language/runtime; do not mandate exceptions across JS/native boundaries without evidence of ABI/runtime support.]

## Diagnostics, Logging, Telemetry

[What must be diagnosable; events/levels/categories; overhead (hot paths); cardinality; privacy/redaction; or "no new instrumentation required" with reason.]

## Performance and Resource Implications

[Hot paths, allocations, view count, JS work; how it will be measured. Mark unmeasured claims as unverified.]

## Compatibility, Migration, Fallback, Rollout

[Public API and default behavior; RN/Fabric/Hermes compatibility; feature flag or opt-in; migration; fallback; revert path.]

## Accessibility and Lifecycle

[Or NOT_APPLICABLE with reason, mirroring the spec's Readiness table.]

## Risks and Open Questions

[New COQ-nn/RV-nn or backlog proposals. Do not guess; do not record a planned runtime check as executed.]

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── spec.md              # /speckit-specify + /speckit-clarify (G1)
├── plan.md              # This file (/speckit-plan)
├── test-plan.md         # MANDATORY (/speckit-plan, Riff template)
├── research.md          # Phase 0 (optional)
├── data-model.md        # Phase 1 (optional)
├── quickstart.md        # Phase 1 (optional)
├── contracts/           # Phase 1 (optional)
├── checklists/          # requirements-quality checklists (reviewer-owned)
└── tasks.md             # /speckit-tasks (feature-local; NOT the project backlog)
```

### Source Code (repository root)

<!-- Replace with the concrete files/dirs this change touches. Riff layout: packages/rn-collection-view/{src,cpp,ios,example}. -->

```text
[concrete paths]
```

**Structure Decision**: [Reference the real directories above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
