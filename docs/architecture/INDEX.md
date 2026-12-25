# Architecture knowledge index

Map of Riff's evidence-labelled architecture knowledge in `kb/`. It makes no claims: open the section it points to (`doc §section · lines`) and read the entries there. IDs in parentheses are the entries in that section that belong to the subsystem.

- **Status:** successor S1.1 of the A0-003 v4 snapshot.
  - A0 was conditionally accepted.
  - The S1 corrections (`KB-086`, `KB-062`, `KB-062a`, `KB-092`, `CF-014`, `CF-030`, `CF-047`, `COQ-18`, `RV-10`, `RV-15`, `D-08`) were reviewed on 2026-11-20.
  - The S1.1 corrections (2026-11-23: `KB-003`, `KB-053b`, `KB-098`, `KB-099`, `CF-001`, `CF-009`, `CF-011`, `CF-047`, `CF-053`, `D-08`, `D-09`, HLD §6.3, `RV-03`, `RV-15`, and the self-containment edits) are **drafts pending review**.
  - S1.1 closure (2026-11-23) made these drafts too:
    - `RV-03` split into the independently addressable `RV-03a` and `RV-03b`, with `RV-03` kept as a historical umbrella;
    - `KB-053` restated as FACT / CONTRACT / GAP / VALIDATION;
    - the file headers reworded (local dependencies vs provenance).
  - **S1.1 final maintainer decisions (2026-11-24)** — recommended for acceptance as an operational KB baseline (pending independent sign-off):
    - **State, option A** (`constraints.md` #2, `RV-03a`). No continuity guarantee; C2/C3 are characterization only.
    - **MVC** (`KB-053`, `COQ-10`, B1.15). Default/omitted = `false` (both off); `true` = both on. Implementation not at `7d2acbe`.
    - **README** pool/recycle wording corrected (`CF-054`, `DD-23`).
  - Documents B–G end with their S1 and/or S1.1 change logs; D's is in §13.
- **Source revision:** entries were written against `rn-collection-view` `7d2acbe389b7773e42ba60c0c5747fb9978acd2f` (React 19.2.0, RN 0.83.4). Their evidence strength varies and is given per entry: the ledger's kind (M/I/T/D/U) and freshness, and the finding status. "Written against `7d2acbe`" does not mean "verified": `R2` and `X` entries were not re-read in A0-003, and inferred (I) claims are not demonstrated. Nothing has been revalidated against a later revision. Nothing is runtime-verified. *(S1 wording, superseded: "every entry is verified at … and nowhere else".)*
- **Scope:** mechanism depth for the iOS vertical list; component depth for everything else.
- **Evidence paths:** citations without a prefix are relative to `packages/rn-collection-view/`.

## Evidence and provenance

The KB can be **read and used** from this repository alone. Not every entry is **independently reproducible** from it; those are different properties. *(S1.1 wording, superseded: "The KB is usable from this repository alone … Where an entry depended on them, S1.1 added the local source span or a local reproduction step.")*
- **Local evidence:**
  - the source span cited in each row (at `926d3d0`);
  - the local commands in `docs/engineering/validation.md`: `yarn test:cpp`, `yarn typecheck`, and the example typecheck.
- **Historical provenance only:** these point to the private lab repository (`riff-list-ai-sdlc-lab`). They are not copied here and are not needed to read an entry.
  - paths starting with `runs/` or `baseline/`;
  - the `V` and `T1` freshness codes;
  - `NC-nn`;
  - "A §n" citations;
  - historical IDs (`INB-`, `FND-`, `CLM-`, `L-`).
- **Where S1.1 added local evidence:** local spans or reproduction for `KB-001c`, `KB-027a`, `KB-053b`, `KB-054`, `KB-080`–`KB-083` and `KB-086`.
- **Still historical only:** six rows have no local source span and are tagged "Historical (S1.1) … re-verify locally": `KB-037`, `KB-039`, `KB-055a`, `KB-055d`, `KB-056`, `KB-059`. `R2` / `X` rows generally were not re-read in A0-003 either.
- **Weighing evidence:** keep evidence type, freshness and reproducibility separate. A deterministic lab unit result (`V`, `SC-nn`) is not inherently weaker than a static source inference. It is weaker *here* only because it cannot be re-run from this repository. *(S1.1 wording, superseded: "so they rank below the cited source span".)*

## When the code moves past `926d3d0`

`7d2acbe`, named above and in the KB headers, rows and logs, is not in this repository. Use `926d3d0`: on 2026-12-25 its `packages/` differed from `HEAD` in three Markdown files only, and a sample of KB line references matched it.

An entry is only as fresh as its source revision. Before relying on an entry for code that changed after `926d3d0` (`git diff --stat 926d3d0 -- <cited files>`), re-read its cited span. When you revalidate or correct an entry, record the new revision in its row (for example `R3 @<sha>`) and add a line to that document's change log; do not edit history sections.

## Labels

- **Ledger kind:** M source-established mechanism; I inferred from source; T test result; D documented intent; U unresolved.
- **Ledger freshness:** `R3` re-read in A0-003 (or S1, see the change logs); `R2` read only in an earlier pass; `X` extraction only; `T1` historical out-of-tree test run; `T9` the repo's C++ tests re-run at the pin; `V` A0-003 unit harness, unit level only; `TS` typecheck; `G` git or tree listing. Full legend: E "How to use" · 14–48.
- **Finding status:** CONFIRMED (the mechanism is source-observed; its effect is runtime-unverified unless stated), INFERRED, UNRESOLVED, RETRACTED. Severities are proposals. Legend: F "How to read" · 8–23.
- **Depth:** KD-2 = mechanism-level, source-read end to end; KD-1 = component-level, partial reading (B §4 · 87–116).

## Documents

| Key | File | Holds |
|---|---|---|
| E | `kb/ledger.md` | Atomic claims `KB-nnn`: kind, evidence, freshness, re-verify trigger |
| F | `kb/findings.md` | Defect, risk and drift candidates `CF-nnn` with status |
| D | `kb/lld-vertical-list.md` | Mechanism walkthrough, vertical list only |
| C | `kb/hld.md` | Component-level view of all subsystems; design decisions `D-nn` |
| G | `kb/open-questions.md` | Open questions `COQ-nn`, planned runtime checks `RV-nn`, static checks `SC-nn` |
| B | `kb/coverage.md` | Depth per subsystem, read coverage per file |

Lab-only provenance (not in this repository, not needed): historical claims and retractions ("A"), unit validation results, the negative-claim audit (`NC-nn`), and the A0 acceptance conditions.

## Subsystems

| Subsystem | Depth | Claims | Walkthrough | Findings and questions |
|---|---|---|---|---|
| Item identity, keys, cache keys | KD-2 | E §1 · 84–97 | D §2 · 37–64 | F §1.1 · 27–47 (CF-001, CF-012); G §2 · 54–184 (RV-03a) |
| Prepare, layout cache, cache versions, height stash; measurement write-back pipeline | KD-2 | E §2 · 99–126 (KB-098, KB-099) | D §3 · 66–100; C §6.3 · 200–212 | F §1.1 · 27–47 (CF-004, CF-013, CF-032) |
| Visible, render and measure ranges | KD-2 | E §3 · 128–144; E §2 · 99–126 (KB-010c, KB-012) | D §4 · 102–133 | F §1.1 · 27–47 (CF-017, CF-027, CF-029) |
| SlotManager: slots, pool, recycling | KD-2 | E §4 · 146–164; E §1 · 84–97 (KB-003); E §2 · 99–126 (KB-071) | D §5 · 135–174; D §7 · 200–292 | F §1.1 · 27–47 (CF-001, CF-002, CF-003, CF-023, CF-025); G §1 · 21–52 (COQ-17); G §2 · 54–184 (RV-03a, RV-18) |
| Activity, native views, sticky headers; measure-range (`measureAhead`) cells | KD-2 | E §5 · 166–190 (KB-030, KB-032, KB-100) | D §6 · 176–198 | F §1.1 · 27–47 (CF-018, CF-019, CF-022); F §1.3 · 62–72 (CF-008) |
| Threading, concurrency, cache lifetime | KD-2 (vertical-list path) | E §6 · 192–215 | D §8 · 294–309; C §6 · 159–212 | F §1.2 · 49–60 (CF-005, CF-006, CF-009, CF-010, CF-021, CF-040, CF-053) |
| Maintain visible content position | KD-2 | E §7 · 217–238 (KB-053, KB-053b, KB-054) | D §9 · 311–322 | F §1.2 · 49–60 (CF-011); G §1 · 21–52 (COQ-03, COQ-10, COQ-15); G §2 · 54–184 (RV-03b) |
| Horizontal sections (sub-containers) | KD-1 | E §7 · 217–238 (KB-055c, KB-057, KB-062, KB-062a); E §2 · 99–126 (KB-099); E §5 · 166–190 (KB-037, KB-063); E §4 · 146–164 (KB-026, KB-029); E §1 · 84–97 (KB-001a) | C §4 · 102–123; C §7 · 214–227; D §7 · 200–292 (case 7 only) | F §1.1 · 27–47 (CF-007); F §1.2 · 49–60 (CF-053); F §1.3 · 62–72 (CF-016, CF-033); F §1.6 · 95–111 (CF-047); G §1 · 21–52 (COQ-18, COQ-19); G §2 · 54–184 (RV-15) |
| Other layout families, visual attributes | KD-1 | E §7 · 217–238 (KB-055, KB-056, KB-057, KB-058); E §2 · 99–126 (KB-067); E §8 · 240–251 (KB-086) | C §4 · 102–123; C §7 · 214–227 | F §1.3 · 62–72 (CF-014, CF-015, CF-016, CF-038, CF-039); F §1.6 · 95–111 (CF-041, CF-042, CF-048) |
| API, instrumentation, documentation | KD-1 | E §9 · 253–261; E §7 · 217–238 (KB-064, KB-064a, KB-065); E §3 · 128–144 (KB-020) | C §5 · 125–157 | F §1.4 · 74–84 (CF-054) |
| Build, tests, packaging | n/a | E §8 · 240–251 | `docs/engineering/validation.md` (local commands and known-red baseline) | F §1.5 · 86–93 |

Cross-cutting: system and containers C §2 · 36–56, C §3 · 58–100; design decisions C §8 · 229–244 (`D-nn`); layout-family capability matrix C §7 · 214–227; failure paths and edge cases D §10 · 324–343; known gaps C §10 · 258–264; per-file read coverage B §5 · 118–199; unresolved findings F §1.6 · 95–111; open questions G §1 · 21–52; planned runtime checks G §2 · 54–184; static checks G §3 · 186–219.

A subsystem or file that is not listed, or is KD-1, has little or no mechanism-level coverage: investigate the source.

## Retired: never state as valid

- E §10 · 263–280 (`KB-R01`..`KB-R10`); F §2 · 113–138 (lab A §7 is provenance only).
- `KB-093` REFUTED (replaced by `KB-097`); `CF-052` RETRACTED; the SC-04 stale-stash probe (it omitted `clearStash()`, `list.ts:244`); the v3 CTest command/output pairing (`KB-081`, `CF-035`).
- Live entries with a refuted premise inside them: `KB-048b`, `CF-009`. Read the entry's v4 note.

## Finding an entry

Search for `| KB-nnn |` in E, `| CF-nnn |` in F, `| COQ-nn |`, `| RV-nn |` (or a letter-suffixed `| RV-nna |`, such as `RV-03a`) or `| SC-nn |` in G. Historical IDs (`INB-`, `FND-`, `CLM-`, `L-`) map to `CF-nnn` in F §3 · 140–229. `NC-nn` and A §4 are lab provenance only.
