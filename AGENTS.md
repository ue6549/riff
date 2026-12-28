# AGENTS.md: Riff

Vendor-neutral instructions for any coding agent. Tool adapters (`CLAUDE.md`, `.cursor/rules/riff.mdc`) only point here.
This file points to the documents that hold the facts; do not copy their content into it.

## What Riff is

A list/collection view library for React Native New Architecture (Fabric). TypeScript/React API and windowing; C++
`LayoutCache`, layout engines and Fabric ShadowNodes; Objective-C++/UIKit views. Native implementation is **iOS only**.
Library: `packages/rn-collection-view/` (package name `riff`, component export `Riff`). Example app:
`packages/rn-collection-view/example/`. Overview and install: [`README.md`](README.md).

## Where things live (authoritative first)

| Need | Go to |
|---|---|
| Architecture facts, with evidence labels and source spans | [`docs/architecture/INDEX.md`](docs/architecture/INDEX.md) (KB: `hld.md`, `lld-vertical-list.md`, `ledger.md` `KB-nnn`, `findings.md` `CF-nnn`, `open-questions.md` `COQ-nn`/`RV-nn`). Entries are not runtime-verified. Their source revision is `926d3d0` ([index](docs/architecture/INDEX.md#when-the-code-moves-past-926d3d0)). |
| Engineering constraints | [`docs/engineering/constraints.md`](docs/engineering/constraints.md) |
| Coding standards: index, loading matrix, rule IDs (**PROPOSED, pending maintainer review**) | [`docs/engineering/conventions.md`](docs/engineering/conventions.md) → `docs/engineering/standards/`; open decisions in [`policy-decisions.md`](docs/engineering/policy-decisions.md) |
| Test/lint/typecheck commands, known-red baseline | [`docs/engineering/validation.md`](docs/engineering/validation.md) |
| Known stale comments and doc inaccuracies | [`docs/engineering/doc-debt.md`](docs/engineering/doc-debt.md) (`DD-nn`) |
| Tasks, priorities, statuses (system of record) | [`docs/BACKLOG.md`](docs/BACKLOG.md); old IDs resolve via [`docs/BACKLOG-ID-MAPPING.csv`](docs/BACKLOG-ID-MAPPING.csv) |
| Decisions | [`docs/adr/README.md`](docs/adr/README.md) |
| Change lifecycle (Spec Kit, gates G1-G5, requirements rubric; **PROPOSED, pending maintainer review**) | [`docs/adlc/ADLC.md`](docs/adlc/ADLC.md), [`requirements-readiness.md`](docs/adlc/requirements-readiness.md); constitution `.specify/memory/constitution.md`; per-change artifacts in `specs/<feature>/` (not the backlog); who owns what: [`adoption-notes.md`](docs/adlc/adoption-notes.md#document-responsibilities-and-authority) |
| Not authoritative | `docs/wip/` (lead only, verify in source) and `docs/archive/` (historical; never cite as current) |

Precedence when documents disagree: source code and tests say what the system **does now**; approved maintainer decisions and contracts say what it is **meant to do**;
then `constraints.md` (proposed until SDD-S4a), approved standards, proposed standards, then the KB (evidence, not rules). Drift between the two is recorded, not
silently resolved: state current behaviour as current and the decision as intended, and change code only under the task that owns the drift (example B1.15:
size-change MVC is always on at `926d3d0`; the approved contract is off for an omitted prop). Detail: [index §1](docs/engineering/conventions.md#1-purpose-and-authority).

## Workflow: load what the task needs, not everything

Do **not** read every architecture and engineering document before a change. Progressive disclosure:

1. Read this file.
2. Identify the task and the subsystem(s) it touches (TS/React, C++, Objective-C++/UIKit, or a boundary between them).
3. Load the relevant KB entries (INDEX subsystem table) and the standards the loading matrix selects (below). If investigation
   reveals another subsystem, load its standard too.
4. Read the cited lines in today's code, whether or not the file changed after `926d3d0`, and
   [`constraints.md`](docs/engineering/constraints.md). A KB entry says where to look; it is not proof of what the code does.
   If the target has no KB coverage, read the source.
5. Find the backlog task ID. Protected tasks (B1.15, B1.16, B3.6, B3.7, B4.22) keep their ID and intent. Plan first for any
   non-trivial change and get explicit maintainer sign-off before writing code.
6. Execute within scope. List the applicable `CS-*` rule IDs before editing.
7. Validate and report evidence (below).

Always-applicable invariants (consumer sizes are estimates, #1; slot identity is not item identity, #2; `LayoutCache` shared
across threads, #5; portable C++ stays UIKit/React-free, #9; native specs only in `src/specs/`, #7; no new mutable global
state) are listed in the [index §4](docs/engineering/conventions.md#4-always-applicable-invariants). Reading a standard is not complying with it.

## Which standards to load

Full matrix: [`conventions.md` §5](docs/engineering/conventions.md#5-which-standards-to-load). Shorthand:

| Task | Load (all start with `core.md`) |
|---|---|
| TypeScript / React | `typescript-react.md` |
| C++ layout / cache | `cpp.md` |
| Objective-C++ / UIKit | `ios-objcxx.md` |
| JS-to-native, JSI, Fabric boundary | every affected language file, plus the API and threading rules |
| Logging, tracing, errors | `diagnostics.md` + the language file |
| Tests, performance work | `quality.md` + the language file |
| Documentation only | this file + `quality.md` § Comments and documentation; no language standard |
| Independent review | the standards for every changed file and boundary |

## Working rules

- Git (maintainer-decided, PD-13): work on the assigned branch. Stage, commit, stash, merge, push, rebase, reset, clean, checkout and
  branch deletion need **task-specific authorisation**; a task may explicitly authorise staging or commits, otherwise do none. Never
  merge, push, reset, clean, rebase or delete branches automatically. Never commit to `main`.
- Gate approvals (G1, G2, G3) are human decisions made at native workflow gates (`specify workflow run riff-sdd` for the whole pipeline; `riff-g1 | riff-g2 | riff-g3` for one stage) and recorded only as local git approval tags. An agent never approves, never records an approval, and never creates tags or commits for governed stages; a runtime guard enforces this in workflow-launched sessions. Rules: [`docs/adlc/ADLC.md`](docs/adlc/ADLC.md#gate-state-and-approval-records).
- Do not edit generated output (`packages/rn-collection-view/lib/`, codegen output) by hand.
- After adding a `.cpp` file: `pod install`, then a clean Xcode build. Metro must run on port **8082**.
- Debug flags stay off in commits. Standards are **proposed** until the maintainer approves them: follow them for new code, do not
  present them as approved, and do not reformat or rename legacy code to match.
- Do not state performance numbers as current facts: historical benchmarks are not reproduced here.
- Public API, defaults, architecture and thread-model changes need human approval. Never change a backlog status or priority without it.
- Stage reviews are compact review packets, which may live outside the repo. Put lasting knowledge in the KB, ADRs, `docs/engineering/`
  or the backlog. Do not create chronological handoff files; `docs/ContextExchange/` is deprecated.

## Evidence required after a change

Report, per check: the command, source SHA, result, and whether it was **run or not run**. At minimum list the relevant checks in
[`validation.md`](docs/engineering/validation.md) (for example `yarn typecheck`, the C++ tests with the known red named).
Distinguish known-red failures from new regressions. For a bug fix, give the failing result before the fix where feasible. State
what you could not verify (runtime/device behaviour is verified only manually, if at all). Never claim a check passed that you did not
execute. AI review is not proof that a semantic or runtime requirement holds. Name every `CS-*` exception you rely on.

## KB updates, open questions, approvals

- A change that makes a KB claim false: correct the entry's row, add a line to that document's change log, keep IDs stable, run
  `python3 scripts/validation/check_kb_index.py docs/architecture/INDEX.md docs/architecture`.
- A new unresolved question: record it as a `COQ-nn`/`RV-nn` entry or a backlog item proposal. Do not guess, and do not record a
  planned runtime check as executed.
- A stale comment or doc inaccuracy you find: add a `DD-nn` row proposal; fix it in a reviewed source change.
- Ask the maintainer when a decision changes behaviour, API or architecture. Record a proposed exception to a standard with the
  record in [`standards/quality.md`](docs/engineering/standards/quality.md#exceptions-and-legacy-policy).

## Entry points per tool

Agents differ in how they load instructions; none is assumed here.

- **Claude Code:** `CLAUDE.md` imports this file with `@AGENTS.md`.
- **Cursor:** `.cursor/rules/riff.mdc` (always applied) tells the agent to read this file.
- **Codex and other agents:** read root `AGENTS.md` if the tool does it natively; otherwise start the session with:
  "Read AGENTS.md in the repository root and follow it before doing anything else."
