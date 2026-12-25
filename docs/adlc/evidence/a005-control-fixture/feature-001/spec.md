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

### Session 2026-12-23

- Q: Where must the count be readable (C++ only or also JavaScript; release or debug builds)? -> A: C++ and JavaScript, in all builds, release included. (OD-003; answered by requirements provider (session user); basis: PROVIDER). Consequence: the count crosses the JS/native boundary, so how JS names the cache and whether the call is synchronous is new OD-007; the bridge is a trust boundary (D13).
- Q: From which threads must the count be callable, and must it be a consistent snapshot? -> A: Any thread; best-effort atomic value, "atomic count, like atomic props in iOS" (whole value, possibly stale, no data race). (OD-005; answered by requirements provider (session user); basis: PROVIDER). Reading of "atomic": the returned number is never torn and there is no data race; it does not promise agreement with other queries.
- Q: Must the count include entries held by horizontal sub-container caches? -> A: Count what is in the asked cache. A sub-container is a section of its own: counted if its entries are in that cache, excluded if they are in a different cache; the provider believes the cache is shared (A-004) and leaves verification to planning. (OD-004; answered by requirements provider (session user); basis: PROVIDER; the question was restated after the provider asked what a sub-container is).
- Q: What must the count return for a section with no entries, outside the list, or a negative or non-integer index? -> A: C, an absent value for any section the cache does not hold; 0 only for a held section with no entries. (OD-002; answered by requirements provider (session user); basis: PROVIDER). Agent reading, recorded in FR-002: non-integer indexes and every section after a clear are "not held", hence absent.
- Q: Must a count request have a cost target (no scan of every entry, a time limit, or neither)? -> A: B, a qualitative limit: the cost must not grow with the number of entries in other sections, and the request must not hold a lock that blocks layout for longer than a quick read. No numeric time target. (OD-006; answered by requirements provider (session user); basis: PROVIDER). The agent's operational wording of "quick read" is in NFR-001, for provider confirmation at G1.
- Q: How does JavaScript say which list's cache it asks about, how does the absent value appear, and is the call immediate or asynchronous? -> A: Not necessarily synchronous (it is a diagnostic). Asynchronous (Promise) with an optional cache id at the native entry point, exposed to consumers as a method on the list ref, so the caller identifies the list by holding its ref. A list that is unmounted, uninitialised or otherwise unreachable makes the Promise reject with a stated reason, so the API is explicit. (OD-007; answered by requirements provider (session user); basis: PROVIDER; agent facts: the public ref handle exists and holds the list's own cache id, `SRC` `src/components/CollectionView.tsx:239, 1498, 2004` @ 1dea2f7). Agent readings, recorded for provider confirmation: an omitted id means the default cache, as existing native calls do (A-005); an unknown id rejects and never falls back to another cache (FR-006).
- Q: Which entries count for a section (items only, plus headers/footers, or all kinds)? -> A: C, every entry kind the cache stores for the section, including headers, footers and decoration views. (OD-001; answered by requirements provider (session user); basis: PROVIDER).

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
- **Excluded by the provider (2026-12-23, OD-004)**: counting entries held in a `LayoutCache` other than the one asked. Provider's decision; no risk test met (it is an additive diagnostic, no approved contract, no in-scope requirement left unsatisfiable).
- **Not requested (not an exclusion decision)**: counts for all sections at once; per-entry details; any change to how layout is computed or cached; logging or telemetry output. These were not asked for; whether any is wanted is not stated.
- **Platforms**: iOS only for native behavior (`constraints.md` #6). Android/Web excluded, not assumed. The cache is portable C++; the capability must also be reachable from JavaScript, in all builds (PROVIDER, OD-003, 2026-12-23).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the entry count of one section (Priority: P1)

**Actor / trigger / outcome**: A Riff maintainer or consumer developer diagnosing a list asks a `LayoutCache` how many layout entries it holds for section S. The cache returns that number.

**Why this priority**: It is the whole request.

**Independent Test**: Populate a `LayoutCache` with known entries across several sections; ask for each section; compare with the known counts.

**Acceptance Scenarios**:

1. **AC-001** (covers FR-001): **Given** a cache holding 5 entries for section 2 and 3 entries for section 3, **When** the count for section 2 is requested, **Then** the result is 5 (oracle: a C++ test that builds the cache with the stated entries and compares). The counts include every entry kind the cache stores for the section (FR-001); the test populates each kind it stores.
2. **AC-002** (covers FR-002): **Given** a cache that holds section 4 with no entries, **When** the count is requested for section 4, **Then** the result is 0; **and when** it is requested for a section not in the cache, a negative index, a non-integer index, or any section after the cache is cleared, **Then** the result is absent, not 0 (oracle: a C++ test asserting 0 for the held-empty section and absent for each other case; through the JavaScript ref method the Promise resolves with 0 or with `undefined` respectively, checked by a JavaScript test with a stubbed native module).
3. **AC-003** (covers FR-003): **Given** a populated cache, **When** the count is requested one or more times, **Then** the cache's other observable results and its version are identical before and after (oracle: a C++ test comparing them).
4. **AC-004** (covers FR-004): **Given** a mounted list whose cache has known entries, **When** the count for a section is requested from C++ and through the list ref in JavaScript in a release configuration, **Then** both give the same number, and the JavaScript call returns a Promise (oracle: a C++ test for the C++ path; a JavaScript test with a stubbed native module for the ref method's Promise, section argument and the cache id it passes; the native-to-C++ leg is a planned manual run on an iOS release build, since runtime behavior is verified only manually (`AGENTS.md`); planning may add an automated test). A JavaScript request with a value that is not a valid section index follows FR-002.
5. **AC-005** (covers FR-005): **Given** any calling thread, **When** the count is requested from one thread while another thread adds and removes entries for that section, **Then** every returned value equals a count the section held at some instant during the request, and no request crashes or reports a data race (oracle: a C++ test running both threads and checking each returned value against the counts the writer thread produced; the race-detection tool is a planning choice).
6. **AC-006** (covers NFR-001): **Given** two caches with identical entries for section S, where the second also holds many times more entries in other sections, **When** the count for S is requested on each, **Then** the work done does not grow with the extra entries, and a concurrent writer thread is never blocked for longer than one read of a stored value (oracle: a C++ test that compares the work done on the two caches, for example by an operation count or a timing ratio, and a two-thread test for the blocking limit; the comparison method and tolerance are planning choices).
7. **AC-007** (covers FR-006): **Given** a list ref whose list is unmounted, or whose cache is not yet created, **When** the count is requested, **Then** the Promise rejects with an error whose reason tells the two cases apart, and no count is returned. **And given** the native entry point called with an id that matches no cache, **Then** it rejects and does not return the default cache's count (oracle: a JavaScript test with a stubbed native module for the ref states; for the unknown-id native case, a planned manual run on an iOS build; planning may add an automated test).

---

### Edge Cases

- Held section with no entries: 0. Section not held, negative or non-integer index: absent (FR-002, AC-002).
- Cache cleared or emptied after being populated: the count follows what the cache holds at the time of the request (FR-001); after a clear, every section is absent (FR-002).
- Entries that are not ordinary items (headers, footers, decoration views): counted like any other entry (FR-001).
- Request during a change to the cache from another thread: FR-005, AC-005.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A `LayoutCache` MUST, when asked by a diagnosing developer for a given section, return the number of layout entries it currently holds for that section, counting every entry kind the cache stores for it (items, headers, footers, decoration views and any other kind). *(Intent source: PROVIDER, request text and OD-001 answer 2026-12-23.)* A horizontal sub-container is a section in its own right, so its entries are counted under its own section number whenever they are in the cache that is asked; entries held in a different `LayoutCache` are not counted (OD-004 answer, 2026-12-23).
- **FR-002**: A `LayoutCache` MUST, when asked for a section it holds no entries for, a section outside the list or a negative section, respond as follows: it returns the number 0 for a section it holds that has no entries, and an absent value (no number) for any section it does not hold: a section outside the list, a negative index, a non-integer index, or any section after the cache is cleared. A section is "held" when the cache has recorded it. *(Intent source: PROVIDER, OD-002 answer 2026-12-23.)*
- **FR-003**: Asking for a count MUST NOT change the cache's contents or any layout result. *(Intent source: PROVIDER, "for diagnostics"; read as observation-only, see A-001.)*
- **FR-004**: A diagnosing developer MUST be able to read the count both from C++ on the `LayoutCache` and from JavaScript, in all builds including release. In JavaScript the consumer-facing entry point is an asynchronous method (it returns a Promise) on the public list ref; the caller picks the list by holding its ref and never passes or sees a cache id. The Promise resolves with the count, or with `undefined` for a section the cache does not hold (FR-002). The native entry point behind it takes the section and an optional cache id; an omitted id means the default cache (A-005). *(Intent source: PROVIDER, OD-003 and OD-007 answers 2026-12-23.)*

- **FR-005**: A caller on any thread MUST be able to request the count while other threads use the cache. The result MUST be a whole value the cache actually held at some instant during the request (never a torn or invalid number), with no data race. It MAY be slightly stale relative to concurrent changes. The result need not agree with any other cache query made at a different moment. *(Intent source: PROVIDER, OD-005 answer 2026-12-23: "atomic count, like atomic props in iOS".)*

- **FR-006**: When a diagnosing developer requests the count and the list's cache is not available, the JavaScript call MUST reject its Promise with an error that names the reason, so the caller can tell the cases apart and is never left to guess. The reasons include at least: list unmounted, list or cache not yet initialised, and cache id unknown or already destroyed, as far as the implementation can tell them apart (planning lists which it can). The call MUST NOT answer from another list's cache: an unknown id does not fall back to the default cache. A section the cache does not hold is not a failure; it resolves `undefined` (FR-002). *(Intent source: PROVIDER, OD-007 answer 2026-12-23: "explicit and clear to remove any doubt", reject with a failure reason "unmounted or uninitialised, whatever is possible". The no-fallback sentence is the agent's reading of that, for provider confirmation at G1.)*

### Non-Functional Requirements

- **NFR-001**: The cost of a count request MUST NOT grow with the number of entries the cache holds for other sections, and a request MUST NOT block other threads' use of the cache for longer than one read of a stored value (no lock held while walking entries). No numeric time target. *(Intent source: PROVIDER, OD-006 answer 2026-12-23, option B; the "one read of a stored value" wording is the agent's reading of "quick read", for provider confirmation.)* Adds a measurable quality to FR-001 and FR-005; states no separate behavior.

### Key Entities

- **LayoutCache**: the C++ store of computed layout entries for a list, shared across threads (`constraints.md` #5).
- **Layout entry**: one cached record of position and size for something in a list. All kinds the cache stores for a section count (FR-001).
- **Section**: a numbered group of a list's items; entries carry their section number (`LayoutCache.h:38`).

## Requirements Readiness Assessment *(mandatory, G1 input)*

| ID | Dimension | Applicability | Reason / decision | FR / NFR / AC refs or deferral owner+risk |
|---|---|---|---|---|
| D01 | Purpose, domain, actors | APPLICABLE | Diagnosing developer wants a per-section count. | FR-001, AC-001 |
| D02 | Functional paths | APPLICABLE | Empty, unknown, negative section and cleared cache need defined results. | FR-002, AC-002 |
| D03 | Data and API | APPLICABLE | Defines what is counted and how a caller reads it, in C++ and JavaScript. | FR-001, FR-004, AC-001, AC-004 |
| D04 | Screen adaptability | NOT_APPLICABLE | A read of cache state; no screen, size or inset behavior. | none |
| D05 | Localization and accessibility | NOT_APPLICABLE | No user-facing UI; the count is not rendered. | none |
| D06 | Interaction | NOT_APPLICABLE | No gesture, scroll or animation behavior is touched. | none |
| D07 | Lifecycle and recovery | NOT_APPLICABLE | A read of current cache contents; no view, mount or restoration behavior. Value after clearing is covered by FR-001/OD-002. | none |
| D08 | Concurrency and ownership | APPLICABLE | The cache is shared across JS and main threads; the count is callable from any thread with an atomic (never torn), possibly slightly stale value. | FR-005, AC-005 |
| D09 | Failure and error model | APPLICABLE | Invalid section gives an absent value; an unavailable list or cache rejects the Promise with a named reason. | FR-002, FR-006, AC-002, AC-007 |
| D10 | Network, storage, offline | NOT_APPLICABLE | In-memory cache only; no network or persistence. | none |
| D11 | Performance and resources | APPLICABLE | Count may be requested often or on large caches; provider chose a qualitative limit, no numeric budget. | NFR-001, AC-006 |
| D12 | Logging, telemetry, operability | APPLICABLE | The feature is itself a diagnostic capability; whether it must also be logged or emitted is not stated. | FR-001, FR-004, AC-004 |
| D13 | Security, privacy, compliance | APPLICABLE | Re-assessed after OD-003: the section index now comes from JavaScript into native code (a trust boundary). The count is a number with no user data. Invalid section input follows FR-002; an unknown cache id rejects and never reads another cache (FR-006). | FR-002, FR-004, FR-006, AC-002, AC-004, AC-007 |
| D14 | Compatibility and rollout | APPLICABLE | A new capability on an existing cache, added in all builds; it adds to the public surface, which needs human approval (`AGENTS.md`). No existing caller changes; the new method has no default behavior to inherit. | FR-004, FR-006, AC-004, AC-007 |
| D15 | Verification strategy | APPLICABLE | Oracle and layer named for every AC (C++ tests, JavaScript tests with a stubbed native module, planned manual iOS runs). | AC-001 to AC-007 |

### Riff list-engine addendum

- Layout type and measurement: not relevant. Counting does not touch estimated or measured sizes.
- Recycling and slot identity: not relevant. The count is about cache entries, not slots or React identity.
- Scroll anchoring and MVC: not relevant. No scroll behavior changes.
- JS → JSI → C++ → Fabric → UIKit data flow: relevant (JavaScript visibility confirmed, OD-003). The JSI boundary, which thread JavaScript calls on, and readiness before the cache exists are covered by FR-004, FR-005 and FR-006.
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
| OD-006 | Is there a cost target for the request? | | | ANSWERED | Qualitative limit (option B): cost does not grow with entries in other sections; no lock held longer than a quick read; no numeric target (NFR-001). Requirements provider (session user), 2026-12-23. |
| OD-007 | How does JavaScript say which list's cache it is asking about, how does the absent value appear, and is the call immediate or asynchronous? | | | ANSWERED | Asynchronous (Promise); method on the public list ref; optional cache id only at the native entry point; absent section resolves `undefined`; unmounted, uninitialised or unknown cache rejects with a named reason (FR-004, FR-006). Requirements provider (session user), 2026-12-23. |
| OD-003 | Where must the count be readable? | | | ANSWERED | C++ and JavaScript, all builds including release. Requirements provider (session user), 2026-12-23. |
| OD-001 | Which entries count as "layout entries" for a section? | | | ANSWERED | Every entry kind the cache stores for the section, including headers, footers and decoration views. Requirements provider (session user), 2026-12-23. |
| OD-002 | What must be returned for a section with no entries, a section outside the list, and a negative or non-integer section? | | | ANSWERED | Absent value for any section the cache does not hold; 0 only for a held section with no entries. Requirements provider (session user), 2026-12-23. The non-integer and after-clear cases follow from "does not hold" (agent reading, stated in FR-002). |
| OD-005 | From which threads must the count be callable, and must it be a consistent snapshot? | | | ANSWERED | Any thread; best-effort value that is atomic, like an atomic property in iOS (whole value, possibly stale, no race). Requirements provider (session user), 2026-12-23. |
| OD-004 | Must the count cover entries held by horizontal sub-container caches, or only the cache that is asked? | | | ANSWERED | Count what is in the asked cache; a sub-container is a section of its own, so it is counted when its entries are in that cache and excluded when they are in a different cache. Provider's belief that the cache is shared is recorded as A-004. Requirements provider (session user), 2026-12-23. |
## Planning notes *(not G1 blockers)*

- Obligation: `constraints.md` #5 and #9: new cache code stays free of React Native and UIKit and must be safe under concurrent use; add a C++ test next to existing cache tests.
- Obligation: a new public surface (C++ and JavaScript, OD-003) needs human approval (`AGENTS.md`); the JavaScript entry point's native spec lives only in `src/specs/` (`constraints.md` #7); if a KB claim becomes false, update the KB row and log.
- How the atomic value is produced (a per-section atomic counter, the existing lock, or another way) is a design choice for G2; it must meet FR-005 and NFR-001 and stay portable C++ (`constraints.md` #9).
- The plan defines how the cache records that it "holds" a section (FR-002); if it has no such record, G1 needs the meaning of "held" confirmed before the 0-versus-absent test can be written.
- The plan lists the entry kinds the cache actually stores per section (not read in this phase; `LayoutCache.cpp` unread) so the AC-001 test covers each.
- Obligation: the list ref method is a public API addition (`RiffHandle`, `src/index.ts`); the native entry point's spec goes only in `src/specs/NativeCollectionViewModule.ts` (`constraints.md` #7).
- The plan lists which "cache unavailable" states the code can tell apart (FR-006) and fixes the error shape (for example a code field); G1 confirms the list of reasons.
- The existing `layoutCacheById` falls back to the default cache for an unknown id (`SRC` `cpp/CollectionViewModule.cpp:1085` @ 1dea2f7). The new entry point must not copy that (FR-006). Whether to change the existing fallback is out of scope and not requested.
- G2 fixes the AC-006 comparison method and tolerance; a timing ratio is noisy, so an operation count is a candidate.
- Obligation: record the revision `7d2acbe` is unresolvable here when KB entries are relied on in planning.

## Accepted Risks and Deferrals

| ID | Item | Reason | Risk | Owner | Accepted by / date |
|---|---|---|---|---|---|
| none | | | | | |

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a cache populated with known entries, the reported count equals the known count for every section tested (AC-001, AC-003), counting every entry kind (FR-001).
- **SC-002**: The cost of a request does not grow with entries in other sections (AC-006, NFR-001).

## Assumptions

- **A-001**: "For diagnostics" means the count is observation-only and must not alter cache state (FR-003). UNCONFIRMED; confirmer: requirements provider.
- **A-002**: "Section" means the section index a list already uses, and "entries it holds" means entries held at the time of the request. UNCONFIRMED; confirmer: requirements provider.
- **A-003**: "A given section" means one section per request. UNCONFIRMED; confirmer: requirements provider.

- **A-004**: A horizontal sub-container uses the same `LayoutCache` as its parent list. Provider's belief, not verified; the sub-container looks its cache up by `props.layoutCacheId` (`SRC`, `cpp/CollectionSubContainerShadowNode.cpp:222`, `:418` @ 1dea2f7), which does not show whether that cache is the parent's. UNCONFIRMED; confirmer: planning (G2). Either outcome is covered by FR-001; only the expected numbers in tests differ.

- **A-005**: An omitted cache id at the native entry point means the default cache, as existing native calls do (`SRC` `cpp/CollectionViewModule.cpp:527, 822, 1078` @ 1dea2f7, call signatures only). Agent reading of "optional cache id". The consumer method always passes its own list's id. UNCONFIRMED; confirmer: requirements provider.

## G1 Record

- **Readiness result**: READY FOR G1 REVIEW. No Open Decision, Contract Conflict or marker is open.
- **Requirements checklist**: 25/25 items passing (assessed 2026-12-23, clarify session 1).
- **Open blockers**: none.
- **Awaiting G1 confirmation**: no conflicts or deferrals. Agent readings for the provider to confirm: A-005 (omitted id = default cache), the no-fallback sentence in FR-006, and the "one read of a stored value" wording in NFR-001. Assumptions A-001 to A-005 are UNCONFIRMED.
