# Feature Specification: LayoutCache per-section entry count

<!-- Writing: follow docs/adlc/ADLC.md#writing-standard-for-sdd-artifacts (plain active English, readable text next to every ID). -->

**Feature Branch**: `trial/final` (current branch; the workflow did not create a feature branch)

**Created**: 2026-12-22

**Status**: Draft (gate state lives only in the G1 Record below)

**Input**: User description: "Let a LayoutCache report how many layout entries it holds for a given section of a list, for diagnostics."

**Backlog ID**: NONE (no entry found in `docs/BACKLOG.md` by a search for "section"). `docs/BACKLOG.md` stays canonical; do not change its status or priority from here.

**Requirements provider (the human who decides intent and reviews G1)**: UNASSIGNED (the request came from the session user; name not confirmed)

**Requirements checklist**: [checklists/requirements.md](checklists/requirements.md) (short yes/no checks; G1 evidence, not approval)

## Problem and Intent

**Provider's request (verbatim or close paraphrase)**: "Let a LayoutCache report how many layout entries it holds for a given section of a list, for diagnostics."

**Observed problem** *(what is reported as happening)*: None reported. The provider describes a missing diagnostic capability, not a malfunction. Not reproduced; no failure was described.

**Requested behavior** *(what the provider wants; no solution design)*: Given a section of a list, a `LayoutCache` tells the caller how many layout entries it currently holds for that section. The purpose is diagnostics.

**Plain-language summary**: A `LayoutCache` is the C++ store of computed positions and sizes ("layout entries") for the items of a list. Today a developer who wants to know how many entries the cache holds for one section has no direct way to ask (see Current Behavior; the search was partial). This feature adds that question. It is for inspecting the cache, not for changing how the list lays out.

## Clarifications

<!-- Maintained by /speckit-clarify. Empty until a session runs. -->

## Current Behavior (Evidence, Not Intent)

Evidence read at revision `1dea2f7`. The KB cites `7d2acbe`, which does not resolve in this clone (`git diff 7d2acbe` failed: "bad revision"), so KB staleness against it could not be checked. Nothing here is runtime-verified.

| Observation | Label | Source / KB ID | Revision | Verified at runtime? |
|---|---|---|---|---|
| Each cached entry records the section it belongs to (`int section` field of the attributes record). | SRC | `packages/rn-collection-view/cpp/LayoutCache.h:38` | 1dea2f7 | no |
| Section-scoped queries exist: key by (section, item), header key by section, item heights for a section, section offsets. A pattern search (`section`, `count`, `size()`, `lock`) of the header surfaced no accessor that returns an entry count for a section. The header was not read in full, so absence is not established. | SRC (declarations, partial read) | `LayoutCache.h:195-247` | 1dea2f7 | no |
| The cache is guarded by a mutex member and is used from the JS thread and the main thread; some getters take no lock. | SRC (`_mutex` member `LayoutCache.h:420`); constraint text is DOC | `docs/engineering/constraints.md` #5 (FACT at `7d2acbe`); `KB-040`, `KB-041`, `CF-005`, `CF-053` | 1dea2f7 | no |
| `LayoutCache` builds and is tested as portable C++ without React Native. | DOC | `constraints.md` #9 (CONTRACT proposed for new code); `cpp/tests/CMakeLists.txt` not read | not read | no |
| Separate caches may exist per horizontal sub-container; not read. | DOC | `KB-001a`, `KB-099`, `CF-053` (ledger/findings not read in full) | not read | no |

Not checked: `LayoutCache.cpp`, other callers, JSI exposure (`CollectionViewModule.cpp`), existing tests, `diagnostics.md`.

## Scope

- **In scope**: A way to ask a `LayoutCache` for the number of layout entries it holds for one given section, for diagnostic use.
- **Not requested (not an exclusion decision)**: counts for all sections at once; per-entry details; any change to how layout is computed or cached; logging or telemetry output. These were not asked for; whether any is wanted is not stated.
- **Platforms**: iOS only for native behavior (`constraints.md` #6). Android/Web excluded, not assumed. The cache is portable C++; whether the capability must also be reachable from JavaScript is OD-003.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the entry count of one section (Priority: P1)

**Actor / trigger / outcome**: A Riff maintainer or consumer developer diagnosing a list asks a `LayoutCache` how many layout entries it holds for section S. The cache returns that number.

**Why this priority**: It is the whole request.

**Independent Test**: Populate a `LayoutCache` with known entries across several sections; ask for each section; compare with the known counts.

**Acceptance Scenarios**:

1. **AC-001** (covers FR-001): **Given** a cache holding 5 entries for section 2 and 3 entries for section 3, **When** the count for section 2 is requested, **Then** the result is 5 (oracle: a C++ test that builds the cache with the stated entries and compares). What counts as an "entry" is OD-001 [NEEDS CLARIFICATION: OD-001], so the numbers apply to the entry kind the provider confirms.
2. **AC-002** (covers FR-002): **Given** a section index with no entries held, an index not in the list, or a negative index, **When** its count is requested, **Then** [NEEDS CLARIFICATION: OD-002: zero, an absent value, or a reported error; oracle cannot be named until decided].
3. **AC-003** (covers FR-003): **Given** a populated cache, **When** the count is requested one or more times, **Then** the cache's other observable results and its version are identical before and after (oracle: a C++ test comparing them).
4. **AC-004** (covers FR-004): **Given** the capability exists, **When** a developer looks for it from the confirmed surface, **Then** it is reachable there [NEEDS CLARIFICATION: OD-003: surface; oracle cannot be named until decided].
5. **AC-005** (covers FR-005): **Given** the confirmed calling contexts, **When** the count is requested while the cache is being changed, **Then** [NEEDS CLARIFICATION: OD-005: required behavior; oracle cannot be named until decided].
6. **AC-006** (covers NFR-001): **Given** the confirmed target, **When** the count is requested on a cache of the confirmed size, **Then** it meets the target [NEEDS CLARIFICATION: OD-006: no target; oracle not yet named].

---

### Edge Cases

- Section with no entries, section not in the list, negative index: FR-002, AC-002, OD-002.
- Cache cleared or emptied after being populated: the count follows what the cache holds at the time of the request (FR-001); the value for a previously known section after clear is part of OD-002.
- Entries that are not ordinary items (headers, footers, decoration views): OD-001.
- Request during a change to the cache from another thread: FR-005, OD-005.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A `LayoutCache` MUST, when asked by a diagnosing developer for a given section, return the number of layout entries it currently holds for that section. *(Intent source: PROVIDER, request text.)* Which entry kinds are counted: [NEEDS CLARIFICATION: OD-001]. Whether entries in horizontal sub-container caches are included: [NEEDS CLARIFICATION: OD-004].
- **FR-002**: A `LayoutCache` MUST, when asked for a section it holds no entries for, a section outside the list or a negative section, respond in a defined way. *(Intent source: PROVIDER, request text implies defined behavior; the behavior itself is not stated.)* [NEEDS CLARIFICATION: OD-002].
- **FR-003**: Asking for a count MUST NOT change the cache's contents or any layout result. *(Intent source: PROVIDER, "for diagnostics"; read as observation-only, see A-001.)*
- **FR-004**: A diagnosing developer MUST be able to read the count from [surface] when diagnosing. [NEEDS CLARIFICATION: OD-003: C++ only, or also JavaScript-visible, and in release builds or only debug].

*Unresolved intent (no provider source yet):*

- **FR-005**: A caller on [threads] MUST be able to request the count while other threads use the cache, with [consistency guarantee]. [NEEDS CLARIFICATION: OD-005].

### Non-Functional Requirements

- **NFR-001**: Requesting a count MUST meet [cost target]. [NEEDS CLARIFICATION: OD-006: no target stated; none invented]. Adds a measurable quality to FR-001; states no separate behavior.

### Key Entities

- **LayoutCache**: the C++ store of computed layout entries for a list, shared across threads (`constraints.md` #5).
- **Layout entry**: one cached record of position and size for something in a list. Which kinds exist and which count: OD-001.
- **Section**: a numbered group of a list's items; entries carry their section number (`LayoutCache.h:38`).

## Requirements Readiness Assessment *(mandatory, G1 input)*

| ID | Dimension | Applicability | Reason / decision | FR / NFR / AC refs or deferral owner+risk |
|---|---|---|---|---|
| D01 | Purpose, domain, actors | APPLICABLE | Diagnosing developer wants a per-section count. | FR-001, AC-001 |
| D02 | Functional paths | APPLICABLE | Empty, unknown, negative section and cleared cache need defined results. | FR-002, AC-002, OD-002 |
| D03 | Data and API | APPLICABLE | Defines what is counted and how a caller reads it. | FR-001, FR-004, AC-001, AC-004, OD-001, OD-003, OD-004 |
| D04 | Screen adaptability | NOT_APPLICABLE | A read of cache state; no screen, size or inset behavior. | none |
| D05 | Localization and accessibility | NOT_APPLICABLE | No user-facing UI; the count is not rendered. | none |
| D06 | Interaction | NOT_APPLICABLE | No gesture, scroll or animation behavior is touched. | none |
| D07 | Lifecycle and recovery | NOT_APPLICABLE | A read of current cache contents; no view, mount or restoration behavior. Value after clearing is covered by FR-001/OD-002. | none |
| D08 | Concurrency and ownership | APPLICABLE | The cache is shared across JS and main threads. | FR-005, AC-005, OD-005 |
| D09 | Failure and error model | APPLICABLE | Invalid section handling must be defined. | FR-002, AC-002, OD-002 |
| D10 | Network, storage, offline | NOT_APPLICABLE | In-memory cache only; no network or persistence. | none |
| D11 | Performance and resources | APPLICABLE | Count may be requested often or on large caches; no budget stated. | NFR-001, AC-006, OD-006 |
| D12 | Logging, telemetry, operability | APPLICABLE | The feature is itself a diagnostic capability; whether it must also be logged or emitted is not stated. | FR-001, FR-004, AC-004, OD-003 |
| D13 | Security, privacy, compliance | NOT_APPLICABLE | The count is a number, no user data; not reaching a trust boundary unless OD-003 adds a JavaScript surface (re-assess then). | none |
| D14 | Compatibility and rollout | APPLICABLE | A new capability on an existing cache; any public-surface addition needs human approval (`AGENTS.md`). | FR-004, AC-004, OD-003 |
| D15 | Verification strategy | APPLICABLE | Oracles exist for AC-001 and AC-003 (C++ tests); the rest await decisions. | AC-001 to AC-006 |

### Riff list-engine addendum

- Layout type and measurement: not relevant. Counting does not touch estimated or measured sizes.
- Recycling and slot identity: not relevant. The count is about cache entries, not slots or React identity.
- Scroll anchoring and MVC: not relevant. No scroll behavior changes.
- JS → JSI → C++ → Fabric → UIKit data flow: relevant only if OD-003 requires JavaScript visibility (JSI boundary, main-thread and readiness questions would then apply).
- Existing performance/validation statements are historical or unverified; none is relied on.

## Contract Conflicts

None found. Checked: `constraints.md` #5 (shared across threads), #7 (native specs location), #9 (portable C++), `policy-decisions.md` PD-11 (logging inventory, open). The request can be delivered as written while obeying them; the obligations are under Planning notes.

| ID | New requirement | Existing rule (ID, authority) | Conflict | Options | Developer's choice and rationale (PROVIDER) | Status | KB / ADR update needed |
|---|---|---|---|---|---|---|---|
| none | | | | | | | |

## Open Decisions *(blocks G1 unless accepted as risk/deferral)*

Ranked by impact.

| ID | Question | Why it matters | Options and consequences | Status | Answer, answerer, date |
|---|---|---|---|---|---|
| OD-003 | Where must the count be readable: only from C++ on the cache, or also from JavaScript; and in release builds or only debug builds? | Sets scope, the public surface (human approval needed), the JSI boundary, and the test layer. | C++ only: smallest; JS-visible: crosses the boundary; debug-only: no release cost. Something else. | OPEN | |
| OD-001 | Which entries count as "layout entries" for a section: ordinary items only, or also section headers, footers and decoration views? | Changes every expected number and so the AC-001 oracle. | Items only; items plus headers/footers; all kinds including decorations; something else. | OPEN | |
| OD-002 | What must be returned for a section with no entries, a section outside the list, and a negative section? | Defines the error model and test oracle for edges. | Zero for all; zero for empty but error or absent value for invalid; something else. | OPEN | |
| OD-005 | From which threads must the count be callable, and must it be a consistent snapshot while other threads change the cache? | The cache is shared across threads and some getters take no lock (`constraints.md` #5); a wrong guess is a data race. | Any thread with a consistent value; best-effort value; one thread only; something else. | OPEN | |
| OD-004 | Must the count cover entries held by horizontal sub-container caches, or only the cache that is asked? | Scope: sub-containers may hold their own entries (`KB-001a`, `KB-099`, DOC, not read). | Asked cache only; include sub-containers; something else. | OPEN | |
| OD-006 | Is there a cost target for the request (for example it must not scan every entry)? | A performance requirement needs a measurable budget; none given. | No target; a stated target; something else. | OPEN | |

## Planning notes *(not G1 blockers)*

- Obligation: `constraints.md` #5 and #9: new cache code stays free of React Native and UIKit and must be safe under concurrent use; add a C++ test next to existing cache tests.
- Obligation: a new public surface needs human approval (`AGENTS.md`); if a KB claim becomes false, update the KB row and log.
- Obligation: record the revision `7d2acbe` is unresolvable here when KB entries are relied on in planning.

## Accepted Risks and Deferrals

| ID | Item | Reason | Risk | Owner | Accepted by / date |
|---|---|---|---|---|---|
| none | | | | | |

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a cache populated with known entries, the reported count equals the known count for every section tested (AC-001, AC-003), with entry kinds as decided in OD-001.
- **SC-002**: Cost of the request: target TBD (OD-006).

## Assumptions

- **A-001**: "For diagnostics" means the count is observation-only and must not alter cache state (FR-003). UNCONFIRMED; confirmer: requirements provider.
- **A-002**: "Section" means the section index a list already uses, and "entries it holds" means entries held at the time of the request. UNCONFIRMED; confirmer: requirements provider.
- **A-003**: "A given section" means one section per request. UNCONFIRMED; confirmer: requirements provider.

## G1 Record

- **Readiness result**: NOT READY. Reasons: six Open Decisions OPEN; markers remain in FR-001, FR-002, FR-004, FR-005, NFR-001 and AC-001, AC-002, AC-004 to AC-006.
- **Requirements checklist**: 15/25 items passing; unchecked: CHK008, CHK011, CHK014, CHK015, CHK019, CHK020, CHK021, CHK022, CHK023, CHK025.
- **Open blockers**: OD-001, OD-002, OD-003, OD-004, OD-005, OD-006; no Contract Conflicts.
- **Awaiting G1 confirmation**: none.
