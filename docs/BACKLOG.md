# Riff — Canonical Engineering and SDD Backlog

> **APPROVED — CANONICAL SYSTEM OF RECORD.** Approved by the maintainer on 2026-11-25 after independent review (Stage 1 Run 2B). This file exclusively owns current Riff engineering task IDs, priorities and statuses. `docs/wip/BACKLOG.md` and the lab `BACKLOG.md` are frozen historical snapshots; edit this file, not them. Historical IDs resolve through [`BACKLOG-ID-MAPPING.csv`](BACKLOG-ID-MAPPING.csv).
>
> **Scope of approval:** inventory and planning baseline only. It does **not** approve unresolved design alternatives, select the first SDD change, or authorize production implementation. Open decisions are listed in the Run 2B packet (`review-packets/Run2-PassB-closure/CLOSURE-NOTE.md`). Nothing here has been validated beyond the evidence cited; historical performance numbers are **not** current facts.

## How to read this file

- **IDs** are unique, single tokens. Legacy `B<n>.<m>` IDs are kept; collisions use suffixes (`B1.3-rename`, `B1.3-hmvc`, `B1.3-masonry`, `B1.3-flow`). New work uses `SDD-*`, `ADLC-*` (Spec Kit adoption and ADLC), `V-*`, `Q-*`, `DOCDEBT-*`; unresolved legacy references use `UR-*`. Immutable historical old-to-new mapping (one row per old inventory row and new ID): [`BACKLOG-ID-MAPPING.csv`](BACKLOG-ID-MAPPING.csv). It is a migration record, not an operational backlog; do not edit it. Its status/priority columns are the revision-2 snapshot; current values live only in this file.
- **Priority:** P0 = minimum to reach a working, independently verifiable SDD loop; P1 = near-term product engineering and verification; P2 = optional, deferred, exploratory or parked.
- **Status:** `proposed`, `ready`, `in-progress`, `blocked`, `done`, `parked`, `superseded`, `historical`. `cancelled` needs a rationale. Status is separate from **Evidence**: `verified`, `reviewed`, `source-present` (code mentions or contains it; behaviour unverified), `historical-unverified`, `contested`, `partial`, `unverified provenance`, `lab-reported` (recorded in the lab repo; not revalidated in this migration), `n/a`. Run 2 revalidated against source only the spans cited in task rows; it did not inspect A0/A1 lab artifacts.
- **Dependencies:** `needs` is a demonstrated technical or process dependency. `interacts` is an overlap to coordinate, not a blocker.
- Architectural authority: [`architecture/INDEX.md`](architecture/INDEX.md), [`engineering/constraints.md`](engineering/constraints.md), [`engineering/validation.md`](engineering/validation.md), [`engineering/doc-debt.md`](engineering/doc-debt.md). KB IDs resolve through INDEX.

## Protected requirements

B1.15, B1.16, B3.6, B3.7 and B4.22 keep their IDs and intent; full text is reproduced verbatim in [Protected entries](#protected-entries-verbatim-from-docswipbacklogmd) below.

## Spec Kit Adoption and ADLC

**Source of truth for pending ADLC and harness work.** Findings, rationale, evidence and lessons stay in [`adlc/adoption-notes.md`](adlc/adoption-notes.md) (sections C5, C6, D, E, F); each item below links to them. Milestone planning must read this section first and respect priorities and dependencies. Order of work (revised 2026-12-23): the G1/G2 baseline is accepted with documented limits (ADLC-01); the skills (ADLC-02), Tasks, Analyze and G3 (ADLC-04, G3 part of ADLC-06), the loops (ADLC-07), and the regression suite (ADLC-30) are done; engineering-quality evaluation (ADLC-03) stays pending and does not block the next steps. **Next, in this order (revised 2026-12-28):** test Plan on a real feature; the Tasks and Analyze skills; the constitution and notes; the A-005 replay (ADLC-03); the status record (ADLC-32), headless runs (ADLC-36) and the local demo (ADLC-20); Implement, Review and G4 (ADLC-05); the cloud demo (ADLC-37). Review, implementation, G4 and G5 (ADLC-05, rest of ADLC-06) are not started. Added 2026-12-23 at the maintainer's request; statuses below are the maintainer-directed initial state.

**Existing items that interact** (do not duplicate): SDD-S2b (protective hook; the Riff hook covers governed sessions only), SDD-S4a/S4b (constitution subset; a real change through spec, plan, tasks), SDD-S6a/S6b (independent review; reviewer skill), SDD-S7 to S10 (automation, LangChain/LangGraph, end-to-end demonstration).

| ID | Objective | Pri | Status | Evidence | Dependencies | Findings, scope and acceptance | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **ADLC-01** | Complete the G1/G2 baseline human tests and fix demonstrated workflow defects only. | P0 | done | partial | - | Done: H1, pause test, H2 (approval rejected), H3 denial; defects fixed (placeholder rejection, dead-end clarification). Pending: H2 reject-at-checkpoint and approve, H4 RF loop, H5 revise/re-entry, H6 interruption, composed `riff-sdd`. Pass = documented expectations met, no unrecorded failure. **Accepted 2026-12-23 with documented limits:** `revise=true` gate completion, G2-only re-entry, SIGKILL of the workflow and Ctrl-C inside the agent are maintainer-reported with no run record; they are covered by automated tests only and are not marked independently verified. | adoption-notes C6; `review-packets/M2-REVIEW-H1-H3/` |
| **ADLC-02** | Strengthen Specify, Clarify, the requirements rubric, Plan and test planning. First evaluation case: the A-005 control fixture. | P0 | done | partial | - | **Completed 2026-12-23 (instructions, rubric, templates, regenerated skills inspected; engineering quality NOT evaluated, see ADLC-03):** requirements gap sweep (identity, selection, optional/omitted/default/invalid inputs, empty and duplicate states, lifecycle, concurrency, existing behavior, failure behavior), source-evidence rules, behavior-affecting assumptions are not parked, Clarify as independent critical reviewer, findings persisted in artifacts, G1 gate shows unconfirmed assumptions, planning execution-path tracing, assumption challenge and finding classification, execution-ready design, verification that challenges the design, re-entry rules. The A-005 account was corrected (default cache is used; see `review-packets/M3-G3-MILESTONE/ERRATUM-A005.md`). **Remaining:** none in this item; quality is judged later through real features. | C6 addendum IB-1; fixture `../a005-control-fixture/` |
| **ADLC-03** | Validate the improved skills: replay the A-005 fixture; promote the M1 scenarios (conflict, rationale, exclusion, duplicate) to regression cases; run the deferred interactive regression of final `specify` and `clarify` on a real requirement (Claude Code first). | P0 | ready | n/a | ADLC-02 (done) | **Pending; not a prerequisite for ADLC-04 or ADLC-05 (maintainer decision 2026-12-23).** Evaluate improved skills on independently discovered gaps (not by telling the agent what to challenge): replay the A-005 fixture with corrected pass criterion (trace the active paths of an omitted or default value and put the consequential question to the provider), M1 regression cases, interactive regression in Claude Code, and later real-feature outputs. Scripted workflow tests do not establish reasoning quality. Known limits: LLM variance, one model. **Noted 2026-12-28 (first real run), for later:** watch whether deep code reading in Clarify helps or slows us down. | adoption-notes D, E, F |
| **ADLC-04** | Tasks, Analyze and G3 in the governed pipeline. | P0 | done | partial | **needs:** ADLC-03 | **Implemented 2026-12-23:** riff-delivery preset (Tasks and Analyze wrappers), task and analysis templates (the `quickstart.md` line of the core template is not in the Riff override and the skill suppresses it), stages `tasks` and `analyze` with write scopes, TF/AF feedback records, script-owned stage records and stale-analysis protection, `riff-g3`, approval chain through G3. Verified by deterministic tests, workflow integration tests with a simulated agent, mutation checks and a short real-Claude headless guard check for both stages. **Remaining:** interactive real-Claude runs of Tasks and Analyze (runtime checks R1 to R4 in `docs/adlc/workflows.md`); engineering quality of tasks and analyses (ADLC-03). | adoption-notes F (next milestones), M2 and later |
| **ADLC-05** | Review, implementation and verification stages: implement in small batches, `converge`, verification evidence, independent review (G4), delivery (G5). | P0 | proposed | n/a | **needs:** ADLC-04; *interacts:* SDD-S5, SDD-S6a, V-02 | A real change delivered through all gates with run records. **Noted 2026-12-28 (first real run), for later:** Implement and Review must check a plan's key claims in the code, not only trust the plan. **Added 2026-12-29 (Plan test):** before Implement starts, a script checks that the tools the test plan needs are installed and can start. In the test, the library's packages were not installed, Yarn 4.11.0 ran instead of 1.22.22, and `cmake` was not found. **Added 2026-12-29 (test report):** build the form for `test-report.md` (test ID, date, code version, result, evidence), decide who fills it in, and show it at G4. `test-plan.md` says what will be checked and nobody writes in it after G2; the report says what happened, linked by test ID. The tasks already tell the implementer to record results there. | ADLC.md workflow table; adoption-notes F |
| **ADLC-06** | Governed gates beyond G2: workflow definitions and deterministic entry checks for G3 to G5; close the gap that skills typed in a plain session are ungoverned (no sandbox, write allowlist, gates). | P1 | in-progress | n/a | **needs:** ADLC-05 (G4, G5 only); *interacts:* SDD-S2b | **G3 governance done (2026-12-23):** policy, workflow, deterministic entry checks, approval and supersession chain. **Remaining:** G4 and G5 workflows; the gap that skills typed in a plain session are ungoverned (no sandbox, write allowlist or gates). | adoption-notes E |
| **ADLC-07** | Uncapped clarification and improved continuation. | P1 | in-progress | n/a | *interacts:* ADLC-08 | **Done 2026-12-23:** automatic stage continuation and feedback loops in `riff-sdd` (earliest affected stage, confirmation gate before a backward hop, continue or pause when work remains, no-progress stop, existing feature preserved). **Done 2026-12-28:** the five-question limit is gone; after every five questions Clarify says how many important points are left and asks whether to continue. **Remaining (deferred by decision):** show progress. Not yet tried in a real session. | C6 (continue/pause); H1 observation |
| **ADLC-08** | Automatic session exit and recovery improvements. | P1 | in-progress | n/a | - | **Done 2026-12-23:** feature id, workflow run id and session id are printed at session start and end; killed or closed runs are recovered by running the composed workflow again (dispatcher derives the next stage; tested for SIGTERM and SIGKILL). **Remaining:** automatic agent exit (no documented mechanism; deferred); Spec Kit still refuses `resume` of a run left `running`. | C5 s11; C6 (killed workflow); H-test findings |
| **ADLC-09** | Feature id shorthand: `--input feature=` accepts the bare name or the number, resolved against `specs/`, error on ambiguity. | P1 | proposed | n/a | - | Records keep the full id. Maintainer request after H1. | C5 roadmap 6 (IB-2) |
| **ADLC-10** | Duplicate feature detection: strict same-name guard; advisory near-duplicate detection (same intent, different words) in the workflow-management layer, possibly LLM-assisted, never blocking. | P2 | proposed | n/a | *interacts:* ADLC-09 | Observed: the same new-feature command created `003` and `004` `cache-clear-count`. | C5 roadmap 8 (IB-3) |
| **ADLC-11** | Independent engineering reviews: reusable reviewer in fresh context for G4, with a seeded-defect check. | P1 | proposed | n/a | **needs:** ADLC-05; *interacts:* SDD-S6a, SDD-S6b | Review report with severity and evidence; unresolved findings block G4. | ADLC.md step 7 |
| **ADLC-12** | Skill evaluations and executor handoff experiments: regression suites, model comparison, versioned skills with a changelog, and tests that a second agent can execute a plan or task list. | P1 | proposed | n/a | **needs:** ADLC-03; *interacts:* SDD-S4b | No evaluation infrastructure exists in the repo; decide whether it belongs here. | adoption-notes E, F |
| **ADLC-13** | Knowledge promotion and post-delivery retrospectives: a separate, reviewed process that proposes updates to the KB, ADRs, standards, rubrics, skills and the backlog from feature records. | P2 | proposed | n/a | **needs:** ADLC-05 | Individual feature feedback never edits global rubrics automatically. | C4/C5 future improvement loop |
| **ADLC-14** | Evidence label for agent readings: decide whether the rubric names "agent reading" or `REC` is enforced in review (REC is nowhere in the artifacts). | P2 | done | partial | *interacts:* ADLC-02 | **Done 2026-12-23:** the rubric states that only its labels are used (your own reading offered for confirmation is `REC`, a working assumption is `ASSUMED` listed as UNCONFIRMED); Specify, Clarify, Plan wrappers and the G1 gate display apply it. Compliance by agents is checked in real-feature reviews (ADLC-03). | C5 roadmap 7 (IB-4) |
| **ADLC-15** | Observability, telemetry and evaluation infrastructure: workflow run records, session evidence and transcripts as queryable data; cost and quality measures. | P2 | proposed | n/a | *interacts:* ADLC-12, ADLC-13, ADLC-35 | Today: run state, `.git/riff/sessions`, Claude transcripts, correlated by feature id and run id. Added 2026-12-28 (maintainer): for each knowledge entry a spec or plan depended on, record the entry ID and the stage that used it, the code lines the agent opened to check it, and the result (right, wrong, or could not be checked). Use it to correct or remove entries that are often wrong, to find entries nobody uses (ADLC-35), to see whether the KB helps an agent find the right code faster or only adds reading, and to see where the check was skipped. A good record never removes the need to check the code. Start from what exists (run records, session records, transcripts, the evidence and "Knowledge discrepancies" sections of `research.md`); add no new place that stores progress. Planned work: the maintainer decides when it starts; propose first. | C5 s10 |
| **ADLC-16** | Harness configuration file and configuration documentation (timeouts, policy path, stage tables, input names, skill paths, tool paths in one documented place). | P1 | proposed | n/a | - | Today spread over `policy.json`, workflow YAML, environment variables (`RIFF_SESSION_TIMEOUT`) and code constants. **No change of the configuration architecture until this item is planned.** | C5 s5 |
| **ADLC-17** | Harness modularity, extensibility and cross-repository reuse: package `riffsdd`, publish the presets, per-repository policy, stage plug-ins, Linux and Windows. | P2 | proposed | n/a | **needs:** ADLC-16 | Pilot is macOS and Claude Code only. | C5 s14 |
| **ADLC-18** | Study: Spec Kit versus custom skills and scripts (what the native workflow, presets and extensions cover versus Riff's launcher, hook, approval and validation). | P2 | proposed | n/a | - | Input: native baseline findings (headless `command` steps, no per-step settings, exit 0 on no work). | C5 s2 to s3 |
| **ADLC-19** | Decide whether to replace Spec Kit's workflow engine, and move if so. Compare LangGraph with at least one alternative (Temporal or a plain job queue). Start when several people approve through the portal, many features run at once, or runs must survive a server restart. Needs first: stages that run without typing, answers and approvals given by command, and progress another machine can read. Rebuild only the running order. | P2 | proposed | n/a | *interacts:* SDD-S8, SDD-S9 | One feature gives the same stages, questions and gates on both engines, a restart during an approval wait repeats nothing, and the old workflow files are removed. | adoption-notes F |
| **ADLC-20** | **Local demo, step 1 of the end-vision demo:** on one Mac, one user. A person creates a ticket, answers questions and approves on a web page, agents work with nobody at a terminal, and the result is a pull request. | P0 | ready, subject to ADLC-32 | n/a | **needs:** ADLC-32, ADLC-36; ADLC-04 (the G3 pipeline is complete; ADLC-06 covers G4 and G5 only) | Scope: (1) a small web page creates a ticket, a JSON file that stands in for Jira; (2) the page starts the pipeline and the agent runs with no terminal; (3) the agent's questions appear as a form (not a terminal in the browser), and the run continues from the saved files, not from an old chat; (4) the developer reads Part 1 of the document on the page, then approves or rejects; (5) the documents are on a Git branch, a pull request is opened and the ticket shows the new status. Make G1 work first, then use the same screens for G2 and G3. The page and the ticket file only call our commands and hold no rules, so the terminal way keeps working. Use the practice project in its own GitHub repository; no Riff or company code. The agent sits behind the adapter. Not part of it: real Jira, sign-in and roles, many users at once. Propose first; show it working before step 2 (ADLC-37). What this no longer covers is in ADLC-31. | C5 roadmap 2 to 5 |
| **ADLC-21** | Enterprise approval governance: authenticated identities and roles, separate identities for agent and approval service, central audit, protected branches and tags, a service that binds an approval to an exact revision. | P2 | proposed | n/a | - | Local tags are weak records; the approver name is self-asserted. **Noted 2026-12-28 (first real run), for later:** decide who may answer a question, and whether an answer such as "Riff Team" is a valid person or role. Added 2026-12-28: check that the person may do this step before an agent starts. | C5 s12 |
| **ADLC-22** | Stronger execution isolation: whole-agent container or VM with per-stage mounts, credentials and network; command allowlists. | P2 | proposed | n/a | *interacts:* ADLC-21 | The sandbox covers shell commands only; a shell command can create a new file in an allowed directory (caught after the session). | C5 s4, s12 |
| **ADLC-23** | Jira and program-level orchestration: one small adapter between the pipeline and the ticket system; a Jira key as an input and in the approval record; business workflow status. | P2 | proposed | n/a | *interacts:* ADLC-20, ADLC-21 | The local JSON ticket of ADLC-20 is the adapter's first version; real Jira comes later. The adapter reads the ticket, checks its status, posts questions and results as comments, attaches files and moves the status. Start runs from a Jira Automation rule, not from every ticket edit; check Jira's current limits and prices first. Scripts talk to Jira; agents never do. The Git tag stays the approval; Jira only shows the status. Feature id stays Spec Kit's `NNN-name`, with the Jira key next to it. | C5 s9 |
| **ADLC-24** | Cursor parity, other platforms and versions: interactive regression in Cursor, Linux and Windows sandboxes, other Claude Code versions and models. | P2 | proposed | n/a | *interacts:* ADLC-17 | Cursor skills are regenerated by the CLI but untested. Added 2026-12-28: also consider Google Antigravity as a second agent and as a place to review documents. | adoption-notes D, E |
| **ADLC-25** | Harness verification gaps: re-run the mutation check and the live-Claude guard check after the validation changes; interactive permission prompts; settings-file deny rules in interactive mode; how `denyWrite` merges with managed settings. | P1 | in-progress | n/a | **needs:** ADLC-01 | **Done 2026-12-23:** fast workflow and guardrail regression suite (one command), mutation check refreshed (19 mutations), live headless guard check for plan, tasks and analyze with real Claude. **Remaining:** the interactive runtime checks R1 to R4 (`docs/adlc/workflows.md`); interactive permission prompts; settings-file deny rules in interactive mode; how `denyWrite` merges with managed settings. Unverified runtime behavior stays listed in C5 s16 and C7. | C5 s16 |
| **ADLC-26** | Commit the Spec Kit adoption work for review in stages. | P1 | in-progress | n/a | - | **2026-12-25:** M1, M2 and M3 work committed and pushed to `chore/speckit-adoption` as a development checkpoint (maintainer-authorized; not an acceptance of the architecture or of any proposed policy). Remaining: maintainer review of the slices listed in `adlc/adoption-notes.md` C8; update the Spec Kit and ADLC status labels after review. No approval tags were pushed. | adoption-notes C8 |
| **ADLC-27** | Cross-feature awareness and dependencies. Today an agent finds sibling features only by reading `specs/`; nothing records or enforces the dependency. | P1 | proposed | n/a | *interacts:* ADLC-02, ADLC-21 | Observed (H-tests): the spec for `005-cache-has-section` cites sibling `001-layoutcache-section-count` and the provider decided that the two must agree. If 001 is re-entered and changes, 005's approval is not invalidated. Options: record sibling features and their approved revisions in the spec and approval record; warn when a sibling's approval is superseded; plans that span several backlog items. Spec Kit shares no context between features. **Decision needed (maintainer, 2026-12-23): either block cross-feature reading (agents must not use sibling specs as input) or fix the gap (record sibling revisions and invalidate or warn when a sibling's approval is superseded); likely resolved together with the branching work.** | C6 addendum; H-test findings |
| **ADLC-28** | Workflow input validation: an unknown input name is silently ignored (`--input revision=true` ran the workflow without revising anything; the input is `revise`). | P1 | proposed | n/a | *interacts:* ADLC-16 | Reproduced in H5. Check names and values (for example `revise` is `true` or `false`) in preflight or a wrapper, and print the accepted inputs. Spec Kit 1.4.5 itself does not warn. | H5 observation |
| **ADLC-29** | Workflow-aware closing messages in skills: the Specify skill ends with "Run /speckit-clarify next", wrong inside the governed workflow, where `/exit` starts Clarify automatically. | P1 | done | partial | **needs:** ADLC-01; *interacts:* ADLC-02 | **Done 2026-12-23:** closing messages of Specify, Clarify, Plan, Tasks and Analyze say to type `/exit` and what happens next; no instruction to run another skill or type a workflow command inside the governed pipeline. Plain-session use keeps its own guidance. | H-test findings |
| **ADLC-30** | Deterministic and simulated workflow regression testing (not engineering-quality evaluation: that is ADLC-03). | P0 | done | verified | - | **Done 2026-12-23, to be kept current with every workflow change:** one command (`python3 .specify/riff/tests/run_all.py`), deterministic checks, workflow integration tests with the real workflow engine, launcher, hook, validators, approval scripts and git against a simulated agent and scripted human input, a Spec Kit routing capability test, and mutation checks (`mutation_check.py`). **Remaining:** re-run after any Spec Kit upgrade; extend with each new stage. | `.specify/riff/tests/`; C7 |
| **ADLC-31** | What the local demo (ADLC-20) does not cover: a browser terminal; a future structured chat interface; a fuller feature list (including choosing an existing feature) and status; viewing whole documents; visual views of specs, plans, tasks and traceability. | P2 | proposed | n/a | **needs:** ADLC-20 | Chat interface uses Claude's structured CLI input and output, not the model API. Split from ADLC-20 on 2026-12-23, narrowed 2026-12-28. In forms, show the agent's suggestion but do not pre-select it (this also applies to the forms of ADLC-20). Clarify keeps no fixed limit on turns. | C5 roadmap 2 to 5 |
| **ADLC-32** | **Decision: structured artifact contracts versus Markdown validation.** Today the harness validates Markdown (headings, tables, status columns, checkboxes, marker lines) with regular expressions; every skill or template wording change can break a validator (seen three times: placeholder rejection in H1, `WITHDRAWN` rejected in the 2026-12-24 runtime check, which looped the Clarify session; and on 2026-12-28 the date-who-what check added that day could not read the real answers Clarify had written with the name after the answer, so Clarify and the spec form now give the order). Options to evaluate: keep Markdown with a documented, versioned grammar and one shared parser; add a machine-readable sidecar or front matter (the agent writes it, scripts read only it); generate Markdown from structured data. | P0 | proposed | n/a | *interacts:* ADLC-16, ADLC-20, ADLC-12 | **Agreed direction (maintainer, 2026-12-28; nothing implemented): one small JSON record per feature, used by every stage, with the full text in the documents.** Each entry has the question, where it was found, what it belongs to, its status, one short line on the outcome and where it was settled; found-in, belongs-to and status take fixed values. The agent updates the documents and the record, and a point stays open until it is settled. The script checks that the record is readable, nothing disappeared, nothing blocking is open, and that every ID in the record exists in the document and the other way round. The developer approves from one readable page. Start after the A-005 replay, together with ADLC-20; first look at what went wrong in real runs; propose first. Gate for ADLC-20: the web interface needs to read status, feedback and gate state reliably. Acceptance: a written comparison with migration cost, the effect on the 201-test suite and the mutation check, and a maintainer decision. | adoption-notes C8 |
| **ADLC-33** | Defects and gaps found in the interactive runtime check (2026-12-24, maintainer-reported, scratch repo): (1) `WITHDRAWN` open-decision status rejected, looping Clarify (fixed in the checkpoint, regression test added, not mutation-checked); (2) a retry session was not told why the script called the previous one incomplete (fixed: the reasons are now in the prompt; no dedicated test); (3) after the fix, the G1 re-approval, supersession of the g1 to g3 approval tags and the rerun of Plan, Tasks and Analyze have **not** been observed with real Claude; (4) the closing line "The next stage starts automatically" is wrong when a stage ends blocked; (5) the runtime-check fixture is too thin for a happy path (no product source, so agents correctly report blocked). | P1 | in-progress | partial | **needs:** ADLC-25 | Finish R1 to R4 on a fixture with real source files and a test command; add a test that a retry prompt carries the reasons; make the closing message outcome-aware. | adoption-notes C8 |
| **ADLC-34** | Open network access in governed sessions: decide what shell commands may reach and read. | P2 | proposed | verified | *interacts:* ADLC-22 | Observed 2026-12-27 (Claude Code 2.1.358): in auto mode a sandboxed `curl https://example.com` ran with no prompt (manual mode asked). Riff's sandbox limits writes only, with no network or read limits. | - |
| **ADLC-35** | Trim the knowledge base so that it keeps what the code cannot show: what was decided and why, what has gone wrong before, and where to look. | P2 | proposed | n/a | **needs:** ADLC-05; *interacts:* ADLC-13, ADLC-15 | Problem: `docs/architecture/kb/` is about 36,000 words (`wc -w`, 2026-12-28) and most ledger claims describe how the code works (maintainer's count: 115 of 132). Those go stale, and an agent can often read them in the code. Start only after the pipeline works from request to reviewed code. Propose first; change nothing until the maintainer agrees. Steps: (1) sort every active entry into rule or decision (keep, with who approved it), hard-won finding that is hard to see in the code (keep, say how to check it) or plain code fact (remove, or point to the file), and show counts with examples; (2) propose one short page per subsystem with the same layout (rules and decisions, traps, where to look, how to test), one current statement per entry, old wording and history outside the agent's reading path, entry IDs stable; (3) propose how a script marks an entry "check again" when a cited file changes; (4) for the few facts that matter most, propose a test that fails when the fact stops being true; (5) pilot on one subsystem, the layout cache: run the replay test (ADLC-03) with the old and new versions, at least twice each, and compare the questions raised and the files opened; (6) convert the rest only if the pilot is as good or better. Checking the code stays necessary after trimming. | - |
| **ADLC-36** | Headless runs: every stage can run with no terminal. | P0 | proposed | n/a | *interacts:* ADLC-07, ADLC-32 | Questions go out through files. Answers and approvals come in through a command. The terminal way keeps working. For format mistakes only, the script may start the agent again by itself, at most twice; it never retries to get a missing answer, name or decision. Known today: Spec Kit 1.5.1 can take an approval without a terminal (a gate with `verdict_input`; tried in a small sample; our gates do not use it); `launch.py` stops when there is no terminal and the "fix now or pause" question reads from it; do not use Claude Code's `--bare`, which skips hooks, and the write guard is a hook. | - |
| **ADLC-37** | The cloud demo, then the demo with code: steps 2 and 3 of the end-vision demo. | P1 | proposed | n/a | **needs:** ADLC-05, ADLC-20, ADLC-36 | Step 2: the same page starts the same stage commands on a GitHub Actions machine; document checks, tests and a scan for secrets run on the pull request. Step 3: the same route goes on through Implement, tests, Review and G4, and the pull request then contains code. Use the practice project in its own repository, no Riff or company code. Prefer running our own commands on a cloud machine over a vendor's cloud agent, because that keeps our checks and write limits. Not part of it: real Jira, sign-in and roles, many users at once. To solve: `.git/riff/` and the run state exist on one machine only and a cloud machine is thrown away after each run; on Linux the sandbox needs `bwrap`, not tested. Propose first; each step works and is shown before the next. | - |
| **ADLC-38** | Different routes by type of change (feature, bug fix, UI change). | P2 | proposed | n/a | **needs:** ADLC-05 | A route may skip stages, but a person always approves at least the final change. A UI change adds a UI check. Routes are files in Git, reviewed like code; they cannot be changed through an API. | - |
| **ADLC-39** | One branch and one Git worktree (a separate working folder) for each feature, and a lock so one feature cannot run twice at the same time. | P2 | proposed | partial | *interacts:* ADLC-22, ADLC-27 | Do not use `git worktree add -B`: it can reset an existing branch and drop its commits. First check the write guard, the sandbox and the `.git/riff` records: some code expects `.git` to be a folder, and in a worktree it is a file. Read in code 2026-12-28: `policy.py` adds Git's folder to the sandbox block list only when `.git` is a folder, and `hook.py` then writes no hook log and says nothing. | - |

## SDD workflow (Stages 1-10)

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **SDD-S1** | Stage 1: repo-native agent entry points, `docs/engineering/`, pinned successor KB. | P0 | done | reviewed | - | Both harnesses cite the same KB claim through thin adapters (children S1.2-S1.5 done). **Closed 2026-11-26** after the independent Run 4 PASS (SDD-S1.5). Closure does not approve the proposed `CS-*` rules: policy adoption and enforcement stay open under Q-01 and ASDL-004. | S1.1 KB accepted; lab ROADMAP Stage 1; aliases: ASDL-011; review-packets/Stage1-closure/ |
| **SDD-S1.2** | Run 2A read-only backlog reconciliation. | P0 | done | reviewed | - | Inventory baseline accepted by independent review. | review-packets/Run2-PassA/ |
| **SDD-S1.3** | Run 2B canonical backlog consolidation (this document). | P0 | done | reviewed; maintainer-approved 2026-11-25 | **needs:** SDD-S1.2 | Independent review accepted mapping completeness, dependencies, aliases and protected entries; maintainer approved promotion on 2026-11-25; historical backlogs frozen. | review-packets/Run2-PassB-closure/ |
| **SDD-S1.4** | Run 3 (sole owner of the Stage 1 README refresh: elevator, install, hello world, navigation), shared agent instructions, thin Claude/Cursor adapters; fix stale root `CLAUDE.md` pointers; create or retire the `AGENTS.md` reference in `conventions.md`. | P0 | done | reviewed | **needs:** SDD-S1.3 | README refresh done here and only here (former B5.2 README part); same architecture question answered with a cited KB claim in Claude Code and Cursor; no copied KB content in adapters. **Closed 2026-11-26:** Run 3 documentation (root `AGENTS.md`, thin `CLAUDE.md` and Cursor adapters, refreshed README, progressive-disclosure `conventions.md` index, six `docs/engineering/standards/` documents, `policy-decisions.md`) independently reviewed and accepted. The standards are **drafted, not approved**: every `CS-*` rule stays `PROPOSED` unless it records an existing decision, bundle approval (PD-01) and automation/enforcement (V-06, V-07) are outstanding, and Cursor/Codex loading is unverified. Tracked on in Q-01 and ASDL-004. | conventions.md (cites missing `AGENTS.md`); root `CLAUDE.md` cites moved files; DOCDEBT-03; B5.2 README part; review-packets/Run3-closure/ |
| **SDD-S1.5** | Run 4: independent Stage 1 closure review. | P0 | done | reviewed | **needs:** SDD-S1.4 | Closure report; SDD-S1 may be marked done. **Done 2026-11-26:** independent review by a fresh model in Cursor, verdict **PASS, no blockers to Stage 2**, accepted by the maintainer. Its non-blocking findings were handled in the Stage 1 closure commit (README mechanism/runtime wording qualified, CS-THR-03 and CS-API-02 clarified); known test baseline unchanged (typecheck passes, C++ 111/112 with one known red, lint and example checks fail). | review-packets/Stage1-closure/ |
| **SDD-S2a** | Portable read-only `riff-investigate` skill plus usage recipe (assess issue -> expected behaviour -> evidence -> proposed tests -> human decision). | P0 | proposed | n/a | **needs:** SDD-S1.5 | Skill invoked in both harnesses; evidence/uncertainty template output; platform differences documented. | ROADMAP Stage 2.1, 2.3 |
| **SDD-S2b** | Protective hook that denies writes to frozen/protected paths. | P0 | proposed | n/a | **needs:** SDD-S1.5; *interacts:* SDD-S2a | Deliberate forbidden edit in a disposable workspace is denied and logged. | ROADMAP Stage 2.2; lab `.cursor/hooks.json` (untracked) is existing infrastructure |
| **SDD-S2c** | Optional `riff-regression-test` skill once test commands are trustworthy. | P1 | proposed | n/a | **needs:** V-02 | Skill produces a test plus recorded red/green log. | ROADMAP Stage 2.4 |
| **SDD-S3b** | Minimum test-case definition and oracle for the first SDD change (case IDs, expected behaviour, layer, command, status). Subset of B3.7 scoped to the selected change only. | P0 | proposed | n/a | *interacts:* SDD-S4b, B3.7 | Cases and oracles for the selected change reviewed with the spec; no full catalogue required. | ROADMAP Stage 3.3; B3.7 is the full catalogue (P1) |
| **SDD-S3c** | One targeted regression/characterization test for the selected change, with pre-fix result recorded. | P0 | proposed | n/a | **needs:** V-02, SDD-S3b | Failing result recorded against pre-fix source where demonstrable; expected result named. Conditional on slice choice. | ROADMAP Stage 3.4; ASDL-007 (minimum part) |
| **SDD-S4a** | Approve a minimal constitution/engineering-contract subset from `docs/engineering/constraints.md` (currently 'proposed, pending maintainer approval'). | P0 | proposed | n/a | **needs:** SDD-S1.5 | Signed list of approved constraints referenced by the first spec; rejected/open items recorded. | constraints.md; ROADMAP Stage 4.1; aliases: ASDL-005 |
| **SDD-S4b** | Spec, plan and test-first task list for one real change; human approval of intended behaviour and acceptance tests before code. | P0 | proposed | n/a | **needs:** SDD-S4a, SDD-S2a | A second agent can work from spec/plan/tasks without chat history. | ROADMAP Stage 4 |
| **SDD-S5** | First bounded spec-driven Riff change (test first, smallest fix). Candidate not selected (B1.15 is a leading candidate); the selected item is promoted to P0 execution priority while keeping its own ID. | P0 | proposed | n/a | **needs:** SDD-S4b, SDD-S3c, V-02 | Acceptance tests and relevant regression suite pass; limitations recorded; selection decided by maintainer. | ROADMAP Stage 5 |
| **SDD-S6a** | Independent review of the first real change against spec, source, tests and comments; KB/doc updates for it. | P0 | proposed | n/a | **needs:** SDD-S5 | Review report with severity/evidence; no unresolved critical findings; tests confirmed not weakened; KB/DD updates handled. | ROADMAP Stage 6 (review of the change) |
| **SDD-S6b** | Reusable read-only reviewer skill/agent; seeded stale-comment/unverified-test-claim check; formalize KB change states `proposed -> validated -> accepted -> published`. | P1 | proposed | n/a | **needs:** SDD-S6a | Reviewer catches a seeded stale comment with evidence-backed finding. | ROADMAP Stage 6 (reusable tooling) |
| **SDD-S7** | Automation across systems: issue -> branch -> test run -> review -> PR via MCP, least privilege. | P2 | proposed | n/a | **needs:** SDD-S6a, V-07 | One request traceable without private chat context. | ROADMAP Stage 7 |
| **SDD-S8** | Read-only LangChain Riff Impact and Test Planner. | P2 | proposed | n/a | **needs:** SDD-S7 | Valid structured output; references resolve to real records; no writes. | ROADMAP Stage 8 |
| **SDD-S9** | Four-node LangGraph workflow with checkpoint, interrupt/resume. | P2 | proposed | n/a | **needs:** SDD-S8 | Stop after approval, restart, resume without re-running actions; rejected plan cannot reach implementation. | ROADMAP Stage 9 |
| **SDD-S10** | End-to-end AI-native PDLC/ADLC demonstration across repos, CI, tracker, review and feedback. | P2 | proposed | n/a | **needs:** SDD-S9 | Bounded change from intent to verified release candidate with KB/doc/test updates. | ROADMAP Stage 10 |
| **SDD-S0** | Stage 0: freeze A0/A1 knowledge (historical). | - | historical | lab-reported | - | Lab-reported done. Run 2 did not inspect A0/A1 artifacts; frozen-evidence integrity not revalidated here. | lab runs/A1/A1-CLOSURE.md |
| **ASDL-001** | Create private local lab Git repo (historical). | - | historical | lab-reported | - | Lab-reported: commit 22a6b0b (not revalidated in Run 2). | lab BACKLOG |
| **ASDL-002** | Pin RN source snapshot; inventory dirty state (historical). | - | historical | lab-reported | - | Lab-reported: baseline/manifest.json, b36f33b (not revalidated in Run 2). | lab BACKLOG |
| **ASDL-003** | Read-only RN architecture map and source trace (historical). | - | historical | lab-reported | - | Lab-reported: b36f33b (not revalidated in Run 2). Operational use superseded by the maintainer-accepted S1.1 KB. | lab BACKLOG |
| **ASDL-006** | Compare fresh vs curated-context agents (historical). | - | historical | lab-reported | - | Lab-reported: A1 closure, n=1 observations only (not revalidated in Run 2). | lab runs/A1/A1-CLOSURE.md |
| **ASDL-004** | Remaining policy audit: error handling, logging, security, architecture policy (lint/style/build/concurrency inventory already done in S1.1). | P1 | proposed | partial | *interacts:* V-06, Q-01 | Evidence audit and candidate rules for the uncovered areas. STATUS TRANSITION (pending approval): lab records ASDL-004 as P0/in-progress; this proposal records the remainder as P1/proposed and Q-01 as P2/proposed. The lab item is not formally closed. | conventions.md, constraints.md, validation.md |
| **ASDL-009** | Adjacent: canonical DLS/component-contract and design-inference POC. Not a prerequisite for the first Riff SDD change. | P2 | proposed | n/a | - | Approved component contract plus question log. | lab BACKLOG |
| **ASDL-010** | Adjacent: provider-neutral incident evidence fixture and historical RCA benchmark. Not a prerequisite. | P2 | proposed | n/a | - | Normalized fixture plus baseline result. | lab BACKLOG |

## Verification and quality

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **V-01** | Diagnose or explicitly label the known-red `GridLayout.HorizontalComputeSections_UsesStashedMeasuredSizes` (286 vs 324): product defect or test defect. | P0 | proposed | historical-unverified | - | Root cause recorded (or recorded as unresolved with reproduction); baseline marks it known-red so it is not counted as a new regression. | validation.md; CF-014; KB-086; `cpp/tests/GridLayoutTest.cpp:66` |
| **V-02** | Reproducible deterministic baseline commands for the selected change: command, source SHA, toolchain, exit code, per-test outcomes, known reds. Sized to the selected change, not to full CI. | P0 | proposed | partial | *interacts:* V-11 | Another engineer reproduces the baseline from the recorded commands without guessing setup. | validation.md; ROADMAP Stage 3.1-3.2 |
| **V-05** | Test evidence report template (command, SHA, environment, per-test outcomes, limitations). | P0 | proposed | n/a | *interacts:* V-02 | Template used for the first change's baseline and result. | ROADMAP Stage 3.5 |
| **V-12** | SlotManager test harness: owns the minimum SlotManager unit/characterization harness (fix the missing `../SlotManager` import path and the Jest transform needed to run that test file). Test-infrastructure prerequisite for B1.16. Does not require the other example repairs. | P1 (execution-P0 when the selected SDD change requires it) | proposed | historical-unverified | *interacts:* V-03 | A SlotManager unit test runs and reports results; characterization cases for B1.16 can be added. | validation.md; CF-036 |
| **V-03** | Remaining example validation repairs: unrelated example TypeScript errors (FlashList v2 props, `performance` undeclared, other stale imports) and the `App.test.tsx` Jest transform. SlotManager harness work is owned by V-12. Not promoted merely because SlotManager work is selected; may become necessary for another change whose validation depends on it. | P1 | proposed | historical-unverified | *interacts:* V-12 | `npx tsc --noEmit` and the example Jest suites other than SlotManager's run in `example/` with recorded results or a recorded known-failure baseline. Does not require the SlotManager harness. | validation.md; CF-036 |
| **V-04** | Characterization tests for the RN list engine with seeded defects (mutation cases that must fail). | P1 | proposed | n/a | **needs:** V-02; *interacts:* SDD-S6b | Reproducible failing mutation cases for chosen behaviours; original ASDL-007 intent preserved. | lab ASDL-007; ROADMAP Stage 3/6; aliases: ASDL-007 |
| **V-06** | Minimal deterministic lint enforcement: add ESLint config (or scoped check) covering `src/`, apply to changed code first. Independent of the later coding-standards document. | P1 | proposed | historical-unverified | *interacts:* Q-01 | `yarn lint` exits 0 or reports a recorded legacy baseline on `src/`. | validation.md (`yarn lint` broken, exit 2); aliases: V-LINT |
| **V-07** | Minimal CI gate (library typecheck + C++ gtest with known-red recorded). Also scan for secrets, block direct pushes to main and check the feature records. Local Git hooks may give early warnings, but they can be skipped, so CI repeats the checks. | P1 | proposed | n/a | **needs:** V-01, V-02; *interacts:* V-03 | A CI run executes the gate and fails on regression; no CI exists today. | validation.md ('none configured'); aliases: V-CI |
| **V-08** | Runtime/device validation capability for planned `RV-nn` checks (simulator/device procedure, log capture). Consider Maestro for the example app: on iOS it runs only on the simulator, so real-device checks stay manual; save screenshots as test evidence. Playwright is only for web projects, not for Riff. | P1 | proposed | n/a | **needs:** V-02; *interacts:* B3.7 | At least one RV run reproducible from a recorded procedure; planned RVs never recorded as executed until run. | open-questions.md RV list; VLIST_MANUAL_TESTS.md; aliases: V-RT |
| **V-09** | Validate or archive `docs/wip/native-sanity-checklist.md` (refers to removed wrappers). | P1 | proposed | n/a | - | Checklist re-run or archived with note. | DD-17; aliases: V-NATIVE-DOC |
| **V-10** | KB index checker as a documentation gate. | P2 | proposed | n/a | *interacts:* V-07 | `scripts/validation/check_kb_index.py` runs in the gate. | validation.md; aliases: V-KBCHK |
| **V-11** | C++ test hygiene: CTest registers 0 tests; C++17 tests vs C++20 pod; tracked `cpp/tests/rncv_tests` binary. | P1 | proposed | historical-unverified | *interacts:* V-02 | CTest-registered tests run; binary decision recorded. | CF-035; DD-11 |
| **B3.7** | PROTECTED. Comprehensive test-case catalogue per list type, vertical list first. The minimum case definition for the first change is SDD-S3b (P0). | P1 | proposed | n/a | *interacts:* SDD-S3b, V-08, B1.15, B1.16 | See protected entry below. | TEST_CATALOG.md; LIST_LAYOUT_SPEC.md; validation.md |
| **B8.1** | C++ coverage expansion beyond baseline repair (Masonry, Flow, Compositional, DiffEngine, WindowController, ShadowNodes have no tests). | P2 | proposed | historical-unverified | *interacts:* V-01, V-11 | New suites registered and green; coverage gaps from CF-034 addressed or recorded. | CF-034; validation.md |
| **B8.2** | TS layout wrapper tests (Jest) for list/grid/masonry/flow. | P2 | proposed | n/a | **needs:** V-03 | Jest tests for stable-key rule, `prepare()` params, `attributesForItem` fallbacks. | BACKLOG T1.2 |
| **Q-01** | Coding standards and engineering policy (TS/RN, C++, ObjC++ conventions, lint/format rules, deterministic vs AI-assisted vs human gates). Non-P0; standards drafted as **PROPOSED** in SDD-S1.4 (`conventions.md` index plus `standards/`); bundle approval, remaining decisions (`policy-decisions.md`) and tooling/enforcement stay open. | P2 | proposed | n/a | *interacts:* ASDL-004, V-06 | Approved standards document; enforceable parts delegated to V-06 and later stages. | conventions.md; maintainer request (Run 2A) |

## Correctness and contracts

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **B1.15** | PROTECTED. Honour `maintainVisibleContentPosition` consistently (default and omitted = false disables mutation and size-change MVC). | P1 | proposed | source-present (current behaviour documented) | *interacts:* B1.3-masonry, B1.3-flow, B7.6, B7.7, V-08 | See protected entry below. Contract approved; leading candidate for the first change, not selected. If selected as the first SDD change, its execution priority is promoted to P0 (as SDD-S5); the P1 proposal stands until selection. | KB-053, KB-053b, CF-011, COQ-10, DD-24, RV-03b |
| **B1.16** | PROTECTED. Slot retention by item key, not by index. | P1 | proposed | source-present (mechanism) | **needs:** V-12; *interacts:* B3.6, B1.12, B4.15, B4.16 | See protected entry below. Approach not approved; no state-continuity guarantee. | CF-001, CF-002, CF-036, D-09, KB-023, RV-03a |
| **B3.6** | PROTECTED. Opt-in recycling-aware item state utility (e.g. `useRecyclingState`); Option A remains default. | P2 | proposed | n/a | *interacts:* B1.16, B1.12 | See protected entry below. Spec and tests required before implementation (in entry); no dependency on slot-retention work. | constraints.md #2; KB-003; CF-001; RV-03a |
| **B4.22** | PROTECTED. Verify H-section stability and identify what provides it. | P1 | proposed | n/a | *interacts:* V-08, DOCDEBT-01 | See protected entry below. | CF-047, COQ-18, RV-15, KB-062a, KB-099 |
| **B1.17** | `scrollToItem` finds the developer's own key in lists without sections (one `data` array). Today those lists store positions under numbered names, so the call does nothing. | P1 | proposed | source-present | *interacts:* B7.8, B1.3-rename | P1 accepted by the maintainer (2026-12-29): a public method does not work at all in a common kind of list, and the warning planned by the scroll-feedback feature will promise a fix. Proposed by that feature's plan (branch `feature/scroll-to-item-feedback`, not merged). Read from source, not run; grid, masonry and flow not checked. | CF-012 |
| **B1.18** | Old item positions are cleared when the keys change in a compositional layout, and when a list has no sections. | P2 | proposed | source-present | *interacts:* B1.17, B1.16 | P2 accepted by the maintainer (2026-12-29): it needs a reused layout object with swapped items and an unchanged count, or an emptied list; the workaround is to scroll by section and item number. The planning session saw the compositional case in a temporary Node script that was not committed; not reproduced on a device. When fixed, remove the extra hint for compositional layouts from the scroll warning. Proposed by the plan of `feature/scroll-to-item-feedback`. | `src/layouts/compositional.ts:540-555 @ 254fd94` |
| **B3.5** | `invalidateItem` API truthfulness: rename/document to match behaviour (option 1) or implement targeted invalidation (option 2). | P1 | proposed | historical-unverified | *interacts:* B1.10, B4.12 | Maintainer picks option; API and README/JSDoc match behaviour; contradiction with B1.10 removed. | constraints.md #3; CF-031; BACKLOG B3.5 (`CollectionView.tsx:2148-2157` per backlog) |
| **B1.3-rename** | Residual rename of unqualified size APIs to the `estimated` prefix (public types largely done). | P1 | proposed | source-present (partial) | *interacts:* SDD-S1.4 | Grep shows no unqualified public size names (`itemSize` in radial/spiral/carousel3D, `itemHeight` at `compositional.ts:214`, `headerHeight`/`heightForHeader`, JSDoc DD-04) or each exception is recorded; breaking change approved. | protocol.ts:279,285,291; constraints.md #1; CF-028; DD-04; aliases: B1.3 (pending rename, L33) |
| **B4.7** | Targeted threading validation: confirm on which thread `invokeScrollHandler` reaches `setContentOffset:animated:` (must be main), and audit other JSI call sites that touch UIKit. KB text is not proof of runtime thread safety. | P1 | proposed | n/a | *interacts:* V-08 | Per-call-site thread evidence (e.g. Main Thread Checker/log with thread IDs) captured on simulator or device; violations fixed or filed. | BACKLOG B4.7; KB-040/041/048/050/051; CF-005, CF-006, CF-021, CF-053 |
| **B4.11** | `scrollTo` exact offset with unmeasured items (post-scroll correction, pre-render, or documented limitation). | P2 | proposed | n/a | *interacts:* B1.15 | Maintainer chooses approach; behaviour verified for far-off variable-height targets. | BACKLOG B4.11 |
| **B1.9** | Precise `Activity=hidden` detection via a forwarded `isHidden` prop. | P2 | proposed | source-present (not implemented) | - | Re-derive premise against DD-22 first; if still wanted, spec change + C++ read of prop. | DD-22; BACKLOG B1.9 |
| **B7.0a** | Do not shrink render range or evict cells during overscroll bounce. | P2 | proposed | n/a | *interacts:* B4.22 | Range only expands during bounce; verified for H and V. | BACKLOG B7.0a |
| **B7.0b** | H free-width cells wrap at vpWidth: document limitation or add `maxMeasureWidth`. | P2 | proposed | n/a | - | Decision recorded and implemented or documented. | BACKLOG post-POC table |
| **B7.6** | Keep anchor on container resize (orientation/split view). | P2 | proposed | contested | **needs:** B1.15 | Redefine after B1.15: BACKLOG text says MVC only runs on mutations, source runs size-change MVC always at the pin. | KB-053 |
| **B7.7** | Separator toggle scroll-position shift. | P2 | proposed | n/a | **needs:** B1.15 | No scroll jump on separator toggle with MVC enabled. | BACKLOG B7.7 |
| **B7.8** | `apply()` `removeAttributes` key-format mismatch (raw ids vs prefixed cache keys). | P2 | proposed | n/a | - | Confirm no-op claim; fix or record harmless. | `src/LayoutCache.ts:21,48`; BACKLOG B7.8 |
| **B7.9** | Duplicate item at s[0][0] after insert/delete (seen once). | P2 | proposed | n/a | *interacts:* B1.16 | Reproduce or close; check against CF-002 / SC-03. | BACKLOG B7.9; CF-002 |
| **B1.3-masonry** | MVC semantics for H-masonry, including per-cell width-change trigger for `setLayoutCacheVersion` guard. | P2 | proposed | n/a | **needs:** B1.15; *interacts:* B1.3-flow | Semantics defined after B1.15; masonry insert does not scramble anchors. | BACKLOG post-POC table |
| **B1.3-flow** | MVC semantics for H-flow, with the same width-change guard sub-task. | P2 | proposed | n/a | **needs:** B1.15; *interacts:* B1.3-masonry | Semantics defined after B1.15. | BACKLOG post-POC table |
| **U1** | Unconfirmed: masonry `+top` shifts the main list. | P2 | parked | n/a | *interacts:* B1.15 | Reopen only if reproduced with `RNCV_MVC_TRACE` capture. | BACKLOG U1 |

## Architecture and extension

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **B1.12** | Parked architectural alternative: `mountedWindowSize` as a hard mount ceiling; pool becomes internal, `recyclePoolSize` deprecated. No item-state continuity is guaranteed. | P2 | parked | n/a | *interacts:* B1.16, B3.6, B4.13, B4.16, B1.11 | Maintainer decision before any work; competing with current pool model. | BACKLOG B1.12; constraints.md #2(e); `CollectionView.tsx:768-786` |
| **B1.5** | Sub-container-owned LayoutCache slice (attempted, reverted). | P2 | parked | historical-unverified | *interacts:* B1.15, B4.19 | Re-attempt only after motivation re-established against `_hMvcVersion`/`_vVersion`. Branch recorded in text differs from `feat/b1-5-sub-container-cache-isolation`. | BACKLOG B1.5; `cpp/LayoutCache.h:350-416` |
| **B1.5a** | Stable section identity for sub-cache (prerequisite of B1.5). | P2 | parked | n/a | **needs:** B1.5 | Only if B1.5 resumes. | BACKLOG post-POC table |
| **B2.7** | JS layouts re-attempt (reverted 2026-06-01): `js` layoutType, correction path for JS layouts. | P2 | parked | historical-unverified | *interacts:* B3.3, B3.4 | Root-cause notes retained; claims (dead `layoutTree()` code) re-verified before work. | BACKLOG B2.7 |
| **B3.3** | Sub-container as a public extension point. | P2 | proposed | source-present (component exists) | *interacts:* B2.7, B3.4 | Documented and exported; reference layout. One of three competing extension paths. | `src/components/CollectionSubContainer.tsx` |
| **B3.4** | Public packaging API for native C++ layout engines. | P2 | proposed | source-present (internal registration) | *interacts:* B2.7, B3.3 | Public `RiffLayoutEnginePlugin`/registry and example. | `cpp/CollectionViewModule.cpp:70` |
| **B1.14** | Unify Fabric frame-override logic behind one adapter (`RNFabricLayoutInterceptor`). | P2 | proposed | contested | **needs:** V-02; *interacts:* B1.13 | Number of independent override sites determined first: 4 `.mm` files define `updateLayoutMetrics:` (SubContainer, ScrollCoordinated, OrthogonalSection, MeasuredCell); ContainerView only mentions it; whether each is an independent origin-override is not established. Refactor must preserve behaviour. | `ios/*.mm` grep; DD-03 |
| **B4.10** | `scrollTo` for JS-layout tabs. | P2 | parked | n/a | **needs:** B2.7 | Premise requires JS layouts; decision first. | BACKLOG B4.10 |

## Features and layout polish

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **B2.1** | C++ diff engine: verify, complete and test (source exists). | P2 | proposed | source-present (untested) | - | `diff(old,new)` tests for insert/delete/move. | `cpp/DiffEngine.h/.cpp`; CF-034; aliases: F1.1 |
| **B2.2** | Complete the snapshot API (`apply()` with diff + animation). | P2 | proposed | source-present (partial) | **needs:** B2.1 | `appendItems/deleteItems/moveItem/reloadItems/apply` complete and tested. | `src/components/CollectionSnapshot.ts`; aliases: F1.2 |
| **B2.3** | Enter/exit cell animations. | P2 | proposed | n/a | **needs:** B2.2; *interacts:* B1.16 | Fade/collapse on delete, expand on insert. | BACKLOG B2.3; aliases: F1.2b |
| **B2.4** | UICollectionView-parity coordinated batch animations. | P2 | proposed | n/a | **needs:** B2.3 | Simultaneous insert/delete/move animation. | BACKLOG B2.4; aliases: F1.2c |
| **B2.6** | Snap behaviours (paging, groupPaging) on H sections. | P2 | proposed | n/a | *interacts:* B4.22 | Paging modes working. | BACKLOG B2.6; aliases: H-6 |
| **B3.2** | Cross-section sticky headers (design first). | P2 | proposed | n/a | - | Approved design then implementation. | BACKLOG B3.2 |
| **B3.1-residual** | Public API residual: ScrollView callback surface, deprecated prop cleanup, missing `renderSectionHeader` prop. | P2 | proposed | n/a | - | Each residual either done or explicitly dropped. | BACKLOG B3.1 (completed section) |
| **B6.1** | Layout cache serialization (JSON). | P2 | proposed | n/a | - | Serialize/restore round-trip. | BACKLOG B6.1; aliases: F4.1 |
| **B6.2** | Scroll position persistence (native iOS). | P2 | proposed | n/a | - | Offset restored on appear. | BACKLOG B6.2; aliases: F4.2 |
| **B6.3** | Full restoration sequence. | P2 | proposed | n/a | **needs:** B6.1, B6.2 | Validated restore with data diff. | BACKLOG B6.3; aliases: F4.3 |
| **B6.4** | FlatBuffers serialization (replaces JSON). | P2 | proposed | n/a | **needs:** B6.1 | Targets stated in source text (serialize < 3 ms for 10k items) are goals, not measurements. | BACKLOG B6.4; aliases: F4.4 |
| **B7.1** | Flow justification. | P2 | proposed | n/a | - | Leading/center/trailing/spaceBetween/spaceEvenly. | BACKLOG B7.1 |
| **B7.2** | Flow item weight/stretching. | P2 | proposed | n/a | **needs:** B7.1 | Weights honoured. | BACKLOG B7.2 |
| **B7.3** | Grid `rowAlignment`. | P2 | proposed | n/a | *interacts:* B1.3-rename | Top/center/bottom for uneven rows. | BACKLOG B7.3 |
| **B7.4** | H-masonry shows all items at the same size. | P2 | proposed | n/a | *interacts:* B1.3-masonry | Cause found and fixed. | BACKLOG B7.4 |
| **B7.5** | Demo updates (H list/grid resize) and supplementary-model deliberation. | P2 | proposed | n/a | - | Demo added; deliberation outcome recorded. | BACKLOG B7.5; aliases: L-5; L-6 |

## Performance

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **B4.14** | H sub-container commit fan-out metric. | P2 | proposed | n/a | *interacts:* B4.16 | Counters and a bench run produce hit-rate numbers (new measurement). | BACKLOG B4.14 |
| **B4.16** | Per-H-section private slot pools (alternative to the global pool). | P2 | parked | n/a | *interacts:* B4.14, B1.12, B1.16, B4.15 | Decision first; premise (cross-section churn) not reproduced. | BACKLOG B4.16 |
| **B4.15** | Deferred Phase-2 pool unmount. | P2 | parked | n/a | *interacts:* B1.16, B1.12, B4.16 | Line refs stale; verify unmount side effects. | BACKLOG B4.15 |
| **B4.13** | Memory-aware pool sizing. | P2 | parked | n/a | *interacts:* B1.12 | Reframed by B1.12 if adopted. | BACKLOG B4.13 |
| **B4.18** | Confirm V-container threshold handling (apparently satisfied: V container uses 0.5 pt like the sub-container). | P2 | proposed | source-present | - | Evidence confirmed (threshold read in code and, if wanted, a counter showing sub-threshold drift does not write); then mark done. | `CollectionViewContainerShadowNode.cpp:494,510,544,561`; `CollectionSubContainerShadowNode.cpp:631` |
| **B4.19** | Conditional: coalesce cache writes per Fabric commit, only if a new bench shows remaining commit-level version bumps. | P2 | parked | source-present (partial: `endVBatch`) | *interacts:* B1.5 | Trigger and bench evidence recorded before work. | `cpp/LayoutCache.cpp:100` |
| **B4.20** | Defer non-critical measurements. | P2 | parked | n/a | *interacts:* B4.21 | Decision first; interacts with measure-range semantics (CF-017, DD-22). | BACKLOG B4.20 |
| **B4.21** | Defer V correction during high-velocity scroll. | P2 | parked | n/a | *interacts:* B4.20, B1.15 | Pursue only on product need; MVC interaction. | BACKLOG B4.21 |
| **B4.5** | Transform/position-only cell positioning instead of `setFrame:`. | P2 | proposed | n/a | *interacts:* B1.14 | Estimated gains (30-50% iOS, 2-3x Android) are unverified claims; needs bench. | BACKLOG B4.5 |
| **B4.6** | Flat arrays from spatial queries. | P2 | proposed | n/a | - | Only if a custom spatial layout bottlenecks. | BACKLOG B4.6 |
| **B4.12** | Replace double-RAF version poll with a native callback. | P2 | proposed | n/a | *interacts:* B3.5 | Polling removed; latency measured. | BACKLOG B4.12 |

## Platforms and compatibility

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **B9.1** | Android port (no Android implementation in this repository; provenance of earlier Android claims unverified). | P2 | parked | unverified provenance | *interacts:* B4.5, B1.14 | Maintainer states where any prior work lives; otherwise plan stays a proposal. | `packages/rn-collection-view` has no `android/`; constraints.md #6; DD-10; aliases: F5.1 |
| **B9.2** | Web port (React Native Web). | P2 | parked | n/a | - | Out of current support envelope. | BACKLOG B9.2; aliases: F5.2 |
| **B1.11** | Parked historical compatibility work for RN < 0.83: clamp `measureAhead` when `Activity` is absent. | P2 | parked | contested | *interacts:* B1.12 | Outside declared support (RN >= 0.83); premise questioned by DD-22. | `package.json` peer deps; DD-22; aliases: B-pre83-measureahead |
| **B1.13** | Umbrella: defend against Meta/Fabric API drift (five-layer strategy). | P2 | proposed | n/a | *interacts:* B1.14 | Children B1.13a-d each tracked separately. | BACKLOG B1.13; aliases: B-api-drift-defense |
| **B1.13a** | RN version matrix in CI (newest minors, nightly, LTS). | P2 | proposed | n/a | **needs:** V-07 | Matrix job runs bench/correctness subset; versions limited by support envelope. | BACKLOG B1.13 tier 1 |
| **B1.13b** | Conformance harness mirroring core RN use of each Fabric hook Riff uses. | P2 | proposed | n/a | **needs:** V-02 | One test per hook. | BACKLOG B1.13 tier 2 |
| **B1.13c** | `RIFF_FALLBACK_MODE` absolute-position fallback. | P2 | proposed | n/a | - | Correct (slower) fallback exists; never default. | BACKLOG B1.13 tier 2 |
| **B1.13d** | UICollectionView/RecyclerView delegation spike (formerly referenced as `B-uicollectionview-spike`). | P2 | proposed | n/a | *interacts:* B1.14 | Spike report; competes with current positioning design. | BACKLOG B1.13 tier 3; aliases: B-uicollectionview-spike |

## Documentation

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **DOCDEBT-01** | Stale code comments: DD-01..DD-08, DD-22, DD-24 (includes old B5.4 `top:-9999` comments; do not use B5.4's replacement wording). | P1 | proposed | source-present | *interacts:* B1.15, B4.22 | Each comment fixed in a reviewed source change; DD-24 with B1.15, DD-01/02 with B4.22. | doc-debt.md; aliases: B5.4 |
| **DOCDEBT-02** | Package/repository metadata: DD-09..DD-14 (TODO URLs, `files: android`, tracked `lib/`, `RNCV_DEBUG_CALLBACKS = true`). | P2 | proposed | source-present | - | DD-14 (debug HUD in published build) first; others as decided. | doc-debt.md; CF-020 |
| **DOCDEBT-03** | Documents needing validation: DD-15..DD-21. | P2 | proposed | source-present | *interacts:* SDD-S1.4 | Each validated, moved or archived. | doc-debt.md |
| **B5.1** | Residual LLDs (H sections, compositional, ShadowNode); HLD and vertical-list LLD are covered by the accepted KB and are not rebuilt. | P2 | proposed | n/a | - | New LLDs only where KB depth is KD-1. | `docs/architecture/kb/`; coverage.md |
| **B5.2b** | Benchmarks doc and FlashList comparison (historical figures labelled unreproduced; benchmarks doc is archived). | P2 | proposed | historical-unverified | *interacts:* B5.5 | Methodology and environment recorded; numbers re-measured or labelled historical. | `docs/archive/BENCHMARKS.md` |
| **B5.2c** | Glossary (cacheKey, slotKey, dataKey, flatIndex, fingerprint, MVC). | P2 | proposed | n/a | - | Glossary published; consider KB INDEX instead. | BACKLOG B5.2 |
| **B5.3** | Contributor docs and optimizations reference. | P2 | proposed | n/a | *interacts:* B3.3, B3.4 | Docs written. | BACKLOG B5.3 |
| **B5.5** | Record perf-bench environment versions (RN, Hermes, iOS, Xcode, FlashList, device). | P2 | proposed | n/a | - | Placeholders replaced by values from whoever ran the bench. | BACKLOG B5.5 |
| **B5.6** | Document `crossSectionRecycling` and per-section pool model. | P2 | parked | n/a | *interacts:* B1.12, B4.16 | Wait for bench validation; references external deck files not in repo. | BACKLOG B5.6 |

## Historical, superseded and unresolved references

| ID | Task / expected outcome | Pri | Status | Evidence | Dependencies | Acceptance / completion evidence | Refs; aliases |
|---|---|---|---|---|---|---|---|
| **B0.1** | S1 List H section height fix | - | historical | historical-unverified | - | Commit 2729016 (per text). | BACKLOG completed section |
| **B0.2** | Resize/Update buttons fix (renderGen, Yoga hash) | - | historical | historical-unverified | - | Commit 2729016 (per text). | BACKLOG completed section |
| **B0.2b** | Compose/Lab broken after C++ layout tab navigation | - | historical | historical-unverified | - | Removed unmount cleanup. | BACKLOG completed section |
| **B0.3** | S4 masonry all-same-height demo fix | - | historical | historical-unverified | - | Demo-only. | BACKLOG completed section |
| **B0.4** | S3 Grid H four fixes (includes B0.4.4 bounce) | - | historical | historical-unverified | - | Four sub-fixes in one entry. | BACKLOG completed section; aliases: B0.4.4 |
| **B0.5** | S6 Control label | - | historical | historical-unverified | - | Label change. | BACKLOG completed section |
| **B1.1** | Yoga dimension injection (reverted in 44f3014; ceil/hysteresis/gesture-guard removals not reverted). Never cite as current behaviour. | - | historical | contested | - | KB-062a; CF-047; COQ-18; DD-01/02. | BACKLOG completed section; aliases: L-7 |
| **B1.2** | Layout-intent fixes L-1/L-2/L-3 | - | historical | historical-unverified | - | Partly relied on B1.1 context. | BACKLOG completed section; aliases: L-1; L-2; L-3 |
| **B1.3-hmvc** | MVC semantics for H sections (completed) | - | historical | historical-unverified | - | Interacts with B1.15. | BACKLOG completed section; aliases: B1.3 (completed, L1077) |
| **B1.4** | Decouple measureAhead from isVariableHeight | - | historical | source-present | - | Spot-check consistent (`CollectionView.tsx:1910`). | BACKLOG completed section |
| **B1.5b** | H-MVC version isolation (`_hMvcVersion`) | - | historical | source-present | - | `cpp/LayoutCache.h:415`. | BACKLOG completed section |
| **B1.6** | H-list content size after Width delta cascade | - | historical | historical-unverified | - | Historical record. | BACKLOG completed section |
| **B1.7** | Size-change MVC always on (intentionally reversed by B1.15) | - | superseded | source-present | - | Superseded by B1.15; keep as history only. | BACKLOG completed section |
| **B1.8** | computeSection preserves Measured heights | - | historical | historical-unverified | - | Masonry/Flow only; vLCV figures unreproduced. | BACKLOG completed section |
| **B1.10** | In-place resize via `invalidateItem` (claimed resolved; contradicted by B3.5, constraints #3, CF-031) | - | historical | contested | - | Do not treat as a guarantee. | BACKLOG completed section |
| **B2.5** | Interludes `splitInterludes` | - | historical | source-present | - | `src/layouts/interludes.ts`. | BACKLOG completed section; aliases: F3.6 |
| **B3.1** | API review rename pass (residual: B3.1-residual) | - | historical | historical-unverified | - | Historical record. | BACKLOG completed section |
| **B4.1** | Main container short-circuit (`shouldSkipCorrection`) | - | historical | source-present | - | `CollectionViewContainerShadowNode.cpp:152-156`. | BACKLOG completed section |
| **B4.2** | Spurious Yoga deltas resolved by B1.8 | - | historical | historical-unverified | - | Measured vLCV not reproduced. | BACKLOG completed section |
| **B4.3** | H-cell LCV memo removal | - | historical | historical-unverified | - | Historical record. | BACKLOG completed section |
| **B4.4** | Guard unconditional setContentHeight | - | historical | historical-unverified | - | Historical record. | BACKLOG completed section |
| **B4.8** | Clear-before-compute enforced at JSI site | - | historical | historical-unverified | - | Historical record. | BACKLOG completed section |
| **B4.9** | Per-instance LayoutCache | - | historical | historical-unverified | - | Threading concerns remain (CF-005/053). | BACKLOG completed section |
| **B4.17** | Historical optimization: V-container version split is source-present (`_vVersion`, `endVBatch`); old bench figures (e.g. 66% fail.ver) are unverified. | - | historical | source-present | - | `cpp/LayoutCache.h:350-416`. | BACKLOG completed section |
| **P6.2** | Device measurement session (figures historical, document archived) | - | historical | historical-unverified | - | `docs/archive/BENCHMARKS.md`. | BACKLOG completed section |
| **UR-01** | Unresolved reference `B-pre83-pool` (maxPoolSize=0 clamp for pre-0.83). Never defined; B1.11 argues against clamping the pool. Preserved, no commitment. | - | parked | n/a | *interacts:* B1.11, B1.12 | Maintainer: define, fold into B1.11/B1.12, or drop. | BACKLOG B1.11/B1.12 text; aliases: B-pre83-pool |
| **UR-02** | Unresolved reference `B-cascade-investigation` (named as prerequisite of B4.16). Never defined; possibly B4.14/B4.17. | - | parked | n/a | *interacts:* B4.14, B4.16 | Maintainer: define, alias to B4.14, or drop. | BACKLOG B4.16 text; aliases: B-cascade-investigation |

## Protected entries (verbatim from `docs/wip/BACKLOG.md`)

Copied unchanged (links adjusted). Run 2B planning notes for B1.15 and B3.6 follow the copies; they do not alter intent.

### B1.15 Honour `maintainVisibleContentPosition` consistently (B-mvc-flag)

**Surfaced during:** Stage 1 KB correction S1.1 (2026-11-23). See `KB-053`, `KB-053b`, `CF-011` and `COQ-10`.

**State at `7d2acbe`:**
- The prop is honoured for **mutation** MVC: JS calls `snapshotAnchor()` only when it is true (`CollectionView.tsx:1742`).
- **Size-change** MVC is always on. B1.7 deliberately removed the `!_mvcEnabled` guard.
- The C++ `_mvcEnabled` is set but never read, except in a trace.
- The test `MVCDisabled_SnapshotAnchorIfNeeded_IsNoOp` asserts the pre-B1.7 behaviour and passes vacuously, because its anchor item never moves.

**Maintainer decision (final, 2026-11-24; `COQ-10`, `KB-053` CONTRACT):**
- JS default and **omitted prop** = `false` → mutation MVC **off**, size-change MVC **off**.
- `maintainVisibleContentPosition={true}` → both **on**.
- This intentionally changes current behaviour (size-change MVC is always on at `7d2acbe`). Approved; implementation remains future work.

**Acceptance requirements (implementation + verification; do not implement in S1.1):**
1. **Prop semantics:** correct behaviour when the prop is omitted, `false`, or `true`; document in JSDoc and README that `false`/omitted allows visible content to shift when measured heights settle.
2. **Runtime prop changes:** toggling the prop on a mounted `CollectionView` updates MVC behaviour without stale anchors from the previous setting.
3. **Default reconciliation:** align codegen spec default (`RNCollectionViewContainerNativeComponent.ts:75`, `true`) with the JS contract (`false`). Decide whether the native default is documentation-only, changed to `false`, or bridged at the JS boundary — record the choice in the implementation PR.
4. **`_mvcEnabled` lifecycle:** verify initial `LayoutCache` state and that `setMVCEnabled` (`CollectionView.tsx:1723-1725`, currently in `useEffect`) cannot leave a window where `snapshotAnchorIfNeeded` runs with a stale flag (first layout after mount, rapid prop toggle). Consider sync before first `prepare` or a layout-time read if `useEffect` is too late.
5. **Size-change gate:** restore `!_mvcEnabled` (or equivalent) in `snapshotAnchorIfNeeded()` (`LayoutCache.cpp:824-839`; callers `CollectionViewContainerShadowNode.cpp:583`, `CollectionSubContainerShadowNode.cpp:696`). H anchors stay JS-gated (`CollectionView.tsx:1742-1752`).
6. **Scope of "disabled":** with MVC off, no anchor snapshot and no scroll **correction** from `computeCorrection` / `updateState:` — but measurement, Yoga deltas, cache updates, `applyMeasurements` and layout positioning continue unchanged. Tests must not conflate "no MVC jump" with "no layout".
7. **Unit tests:** rewrite `MVCCorrectionTest.cpp:201-215` so the anchor item moves; flag-off must fail if ignored; add flag-on counterpart (`KB-053b`).
8. **Runtime regression:** `RV-03b` scenario 5 (size settle with prop off).
9. **Comments:** fix stale MVC comments (`DD-24`) as part of the same change.

> **Run 2B planning note (not a change of intent).** If B1.15 is selected as the first SDD change, C++ unit-test success alone does not prove the JS-to-native contract. The plan must also cover JS prop synchronization (`useEffect` timing of `setMVCEnabled`), codegen default alignment (spec default `true` vs JS `false`), and the native/runtime checks (`RV-03b` scenario 5, prop toggling on a mounted view). Not selected yet. If selected, its execution priority is promoted to P0 consistently with SDD-S5; until then it stays P1.

### B1.16 Slot retention by item key, not by index (B-slot-retention-by-key)

**Surfaced during:** Stage 1 KB correction S1.1 (2026-11-23). See `CF-001`, `D-09` and `KB-023`.

**Problem:** SlotManager Phase 2 keeps a slot only if its `dataKey` is still at the **same index** (`SlotManager.ts:210-213`). An insert or delete above the window shifts every index, so every visible slot is released, its `dataKey → slot` mapping is deleted, and it is rebound to some other item. That is rebind churn on every visible cell:
- every row re-renders with new props;
- per-slot work is repeated.

It is also a correctness risk under the option-A reuse contract (constraints #2). After an unnecessary rebind, a reused consumer subtree can show local state retained from a different item. Whether it does depends on React identity: element type and key. Item-keyed or externalised state is unaffected. *(S1.1 closure; was "it also hands every unkeyed row another item's state", which stated the outcome as inevitable.)*

**Candidate approach (not decided):**
- Retain when the slot's `dataKey` is still needed **at any index**, and update `dataIndex` in place.
- Case A (`dataKeyToSlot`) then routes each surviving item back to its own slot.
- Only genuinely entering items take pooled slots.

**Future spec / tests must cover (not implementation in S1.1):**
- Stable, unique logical keys (`keyExtractor`) vs positional fallback when absent.
- Reorder, insert and delete above/inside the window; item **type** changes; section moves; `crossSectionRecycling` on/off and pool-key semantics (`KB-028`).
- Sticky headers/footers and supplementary cells that participate in or are excluded from slot sync.
- **Invariants:** no duplicate live slots per `dataKey` (cf. `SC-03`, `CF-002`); correct behaviour when Phase 4 trims the pool; `dataKeyToSlot` consistency after overflow.
- **Performance:** measure rebind count and render work before/after on a representative feed (storefront-style); benefit is empirical, not assumed.
- Characterization tests first; repair the example `SlotManager` unit harness (`CF-036`).
- **Non-goals:** this item reduces unnecessary rebinds; it does **not** approve a continuity guarantee for item-local state (maintainer decision, 2026-11-24). `RV-03a` C2/C3 stay characterization only.

### B3.6 Recycling-aware item state hook (B-recycling-state-hook)

**Surfaced during:** Stage 1 KB correction S1.1 (2026-11-23).

**Decision (maintainer, 2026-11-23):**
- Option A: Riff preserves slot-owned React identity across rebinds and does not reset consumer state, like FlashList v2. Whether a consumer subtree is reused follows React type and key reconciliation.
- Item-scoped state is the consumer's responsibility. Riff does **not** provide item-state isolation today.
- See `docs/engineering/constraints.md` #2, `KB-003`, `CF-001` and `RV-03a`.

**Problem:** consumers have no Riff-provided way to reset item state on rebind. `CF-001` makes this broader than in FlashList: an insert or delete above the window rebinds every shifted slot (`D-09`).

**Scope:**
- **Opt-in only.** Riff's default recycling behaviour stays option A (no automatic consumer resets).
- **API shape is a proposal, not approved:** e.g. `useRecyclingState(initial, deps, onReset?)`. Prior art: FlashList v2, Legend List. Final naming and signature need a spec review.
- A **rebind signal** derived from slot `dataKey` / item identity (exact mechanism TBD in spec).
- Item-keyed roots inside `renderItem` remain a supported alternative with no hook.

**Future spec must define:**
- Reset **trigger** (rebind vs item-id change vs both); **deps** semantics; when reset state is visible (no post-paint flash — align with constraints #2 pattern 2).
- Rapid successive rebinds; interaction with item-keyed roots (hook should no-op or compose cleanly).
- **Acceptance:** with the hook used as documented, item-specific state must not appear for the wrong item (`RV-03a` I3).

**Needs:** spec + tests before implementation. Stage 2 or later.

**Also:** move consumer guidance from `docs/engineering/constraints.md` into the README how-to when Run 3/README work allows. Root README pool/recycle wording corrected in S1.1 final (`CF-054`, `DD-23` addressed in docs).

> **Run 2B planning note.** B3.6 has no hard dependency on B1.16; it supports the current slot-reuse behavior. They interact (B1.16 changes how often rebinds occur) and should be coordinated, not sequenced.

### B3.7 Comprehensive test cases per list type (B-test-matrix)

**Surfaced during:** Stage 1 (maintainer request, 2026-11-23).

**Goal:** a written, reviewable test-case catalogue per list type. **Do not duplicate** `cpp/tests/TEST_CATALOG.md` / `LIST_LAYOUT_SPEC.md` wholesale — cross-reference them and add only missing Riff-specific oracles. Use [`docs/engineering/validation.md`](engineering/validation.md) and Stage 3 validation-roadmap material as the known-red baseline input.

**Each catalogue entry (vertical list first) should include:**
- Stable **case ID** and links to KB evidence (`KB-`, `CF-`, `RV-`, `SC-`, backlog item).
- **Expected behaviour** and **oracle** (assertion or log pattern).
- **Test layer:** C++ unit, JS unit, React integration, Fabric/native simulator, device, performance — as applicable.
- **Setup** and **command/procedure** (e.g. `yarn test:cpp --gtest_filter=…`, example screen, temporary debug flags — noting "no committed source change" for RVs).
- **Status:** existing/passing, known-red, missing, stale, or **not run** (planned `RV`/`SC` are inputs, never recorded as executed).
- **Evidence slot:** path to log capture or "none" until run.

**Order:**
1. **Vertical list first** (current focus). Seed it from:
   - the KB's runtime and static checks (`RV-01`–`RV-04`, `RV-18`, `SC-nn`);
   - the `RV-03a` state-reuse cases; `RV-03b` MVC ordering;
   - B1.15 (MVC flag) and B1.16 (retention by key);
   - `CF-017` / `RV-02` (measure-ahead);
   - `cpp/tests/LIST_LAYOUT_SPEC.md` and `TEST_CATALOG.md`.
2. Then, as each is picked up: H sub-container sections, grid, masonry, flow, compositional, and the JS layouts. These stay in the background until reached.

**Notes:**
- Mark each case as existing, missing or stale.
- Record the known-red baseline (`docs/engineering/validation.md`), and keep the existing test evidence.
- Planned `RV`/`SC` items are inputs, not results. None has been run as runtime verification.

### B4.22 Verify H-section stability and identify what provides it (B-hsection-stability-verify)

**Surfaced during:** Stage 1 KB correction S1.1 (2026-11-23). See `CF-047`, `COQ-18`, `RV-15`, `KB-062a` and `KB-099`.

**Context:**
- B1.1 (`ba9869b`, 2026-05-21) removed `ceil` and the 2 pt hysteresis, plus the iOS gesture busy-guard, because its Yoga injection made them redundant.
- `44f3014` (2026-06-01) reverted the injection but not those removals.
- **Maintainer observation, not an automated runtime verification** (2026-11-23): H sections work without losing scroll gestures.
- Content-size and frame fixes from before B1.1 are still present: `5e847f3`, `a34d675`, `9606b06` (frame clamp) and `d87abc6` (scroll-axis-only `contentSize` writes).

**To do:**
1. **Observe (not verify by default):** on device with H-sub logs, run CompositionalLab and StorefrontDemo. Capture **gesture/scroll traces** (wrapper height, `contentSize`, pan state, deceleration) for: horizontal pan, bounce, deceleration, gesture interruption, repeated pans, and **cross-axis** V scroll while an H section is active.
2. **Automated checks:** UI or integration tests with explicit assertions on those traces (pan must not cancel spuriously; scroll offset must remain coherent). Maintainer observation alone does not close this item.
3. **Investigation (separate from "currently works"):** identify which guards/fixes provide stability — optionally disable one gate at a time in an **isolated disposable build** (not in the Stage 1 tree). Candidates: pre-B1.1 fixes (`5e847f3`, `a34d675`, `9606b06`, `d87abc6`); `KB-099` gates. Do **not** reinstate reverted B1.1 mechanisms without evidence.
4. Resolve `COQ-18` from evidence. Fix stale B1.1 comments (`DD-01`, `DD-02`) when the mechanism story is clear.

## Appendix: alias index

Bare `B1.3` is ambiguous (four tasks); use the occurrence-qualified aliases below or `BACKLOG-ID-MAPPING.csv`.

| Alias / old token | Canonical ID |
|---|---|
| ASDL-011 | SDD-S1 |
| ASDL-005 | SDD-S4a |
| ASDL-007 | V-04 |
| V-LINT | V-06 |
| V-CI | V-07 |
| V-RT | V-08 |
| V-NATIVE-DOC | V-09 |
| V-KBCHK | V-10 |
| B1.3 (pending rename, L33) | B1.3-rename |
| F1.1 | B2.1 |
| F1.2 | B2.2 |
| F1.2b | B2.3 |
| F1.2c | B2.4 |
| H-6 | B2.6 |
| F4.1 | B6.1 |
| F4.2 | B6.2 |
| F4.3 | B6.3 |
| F4.4 | B6.4 |
| L-5 | B7.5 |
| L-6 | B7.5 |
| F5.1 | B9.1 |
| F5.2 | B9.2 |
| B-pre83-measureahead | B1.11 |
| B-api-drift-defense | B1.13 |
| B-uicollectionview-spike | B1.13d |
| B5.4 | DOCDEBT-01 |
| B0.4.4 | B0.4 |
| L-7 | B1.1 |
| L-1 | B1.2 |
| L-2 | B1.2 |
| L-3 | B1.2 |
| B1.3 (completed, L1077) | B1.3-hmvc |
| F3.6 | B2.5 |
| B-pre83-pool | UR-01 |
| B-cascade-investigation | UR-02 |
| V-EVID | V-05 |
| DOCDEBT-comments | DOCDEBT-01 |
| DOCDEBT-meta | DOCDEBT-02 |
| DOCDEBT-docs | DOCDEBT-03 |
| Roadmap S3a (V-02 part) | V-02 |
| Roadmap S3a (evidence-template part) | V-05 |
| B-mvc-flag | B1.15 |
| B-slot-retention-by-key | B1.16 |
| B-recycling-state-hook | B3.6 |
| B-test-matrix | B3.7 |
| B-hsection-stability-verify | B4.22 |
| B5.2 (README part) | SDD-S1.4 |
| B5.2 (benchmarks/FlashList part) | B5.2b |
| B5.2 (glossary part) | B5.2c |
| B1.3 (decision-section/exec-order mentions) | B1.3-rename |
