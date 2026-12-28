# Spec Kit Adoption, Customization & Lessons Learned: Riff `collection-view`

**Status:** maintained record, **proposed, pending maintainer review** like the rest of `docs/adlc/`. Last updated 2026-12-03 (end of M1, requirements engineering).
**Role:** explains *why* Spec Kit was adopted, *what is actually installed and customized*, *how it was tested*, *what is not yet true*, and *what we learned*. It is not the source of configuration (that is `.specify/`), not the lifecycle contract ([`ADLC.md`](ADLC.md)), and not the requirements procedure ([`requirements-readiness.md`](requirements-readiness.md)). Where this file and those disagree, they win and this file is corrected.

Parts: **I** current implementation (A-F), **II** lessons learned (add new milestones here), **III** the original 2026-11-26 adoption spike, kept as history.

## Document responsibilities and authority

Each rule, fact or decision has one home; other documents link to it. A document existing does not mean its contents are approved: the status column says what each holds today.

| Document | Owns | Does not own | Status today |
|---|---|---|---|
| [`AGENTS.md`](../../AGENTS.md) | Agent entry point; where things live; progressive-loading workflow; working rules. `CLAUDE.md` and `.cursor/rules/riff.mdc` are thin adapters that point to it. | Rule text, facts, lifecycle detail (it links) | In force as repository instructions; points to proposed documents as proposed |
| [Constitution](../../.specify/memory/constitution.md) | Highest-level principles: source vs intent, requirements first, human decisions at gates, progressive disclosure, evidence over assertion. Links to detail. | Copies of the KB, standards or the rubric | **Proposed; ratification PENDING** (maintainer) |
| [`ADLC.md`](ADLC.md) | Lifecycle: phases, artifacts, gates G1-G5, transitions, exit criteria | How requirements are developed (rubric); enforcement code (M2+) | Proposed (frozen blueprint for the first experiment) |
| [`requirements-readiness.md`](requirements-readiness.md) | How requirements are drafted, clarified and judged for G1: the 11-area question list, evidence labels and authority, questioning, atomic checklist, conflicts | Product requirements; architecture facts | Proposed (v0.4) |
| [`conventions.md`](../engineering/conventions.md) | Standards index and policy entry point: authority order, policy states, loading matrix, invariants | The rules themselves | Proposed (Standards v1) |
| [`standards/`](../engineering/standards/core.md) | The `CS-*` rules (strength, enforcement matrix, exceptions) | Facts, approvals of themselves | **Every rule `PROPOSED`**; none approved |
| [`constraints.md`](../engineering/constraints.md) | Boundaries and facts, labelled FACT / CONTRACT / CONVENTION / OPEN / RISK | Coding rules; facts are not design restrictions unless labelled CONTRACT | Proposed as a document; FACT rows are source-established; some rows record dated maintainer decisions (for example #2) |
| [`policy-decisions.md`](../engineering/policy-decisions.md) | Maintainer decisions on proposed policy (PD-nn), their state (DIRECTION, PREFERRED DESIGN, OPEN, RECORDED), approval bundles | The rule text | A direction is not approval of exact rule wording |
| [`docs/architecture/`](../architecture/INDEX.md) | What the system actually does: KB entries with evidence labels, written against `7d2acbe` | Contracts or rules | Evidence, not runtime proof |
| [`docs/adr/`](../adr/README.md) | Significant architectural decisions, alternatives, status | | No ADR files yet; README holds the interim decision log |
| [`docs/BACKLOG.md`](../BACKLOG.md) | Tasks, IDs, priorities, statuses | Per-feature task breakdown | System of record |
| `.specify/` | Spec Kit configuration: presets, template overrides, scripts, installed-integration metadata, the constitution | Project knowledge | Installed (see B) |
| `specs/<feature>/` | One change's artifacts: `spec.md`, `checklists/requirements.md`, later `plan.md`, `test-plan.md`, `tasks.md` | Durable knowledge (promote it to KB, ADR, standards or backlog) | Created per feature; not committed by the workflow |

Authority order when documents disagree: [`conventions.md` section 1](../engineering/conventions.md#1-purpose-and-authority). Observed FACT, intended CONTRACT, proposed RULE and approved DECISION are different things; do not promote one to another by writing it down.

---

# Part I: Current implementation

## A. Why we adopted Spec Kit

- **Spec-driven development (SDD) is a discipline, not a tool.** Writing observable requirements before design, gating human decisions and tracing tests to requirements prevents the usual agent failure: confident implementation of an unexamined request.
- **Framework vs. custom Markdown.** A maintained framework supplies the parts we would otherwise rebuild and keep consistent across two agents: command/skill rendering for Claude Code and Cursor, template resolution, presets that can wrap upstream commands, scripts, workflow YAML with review gates, and an upgrade path. Hand-written skills would have been simpler on day one and a maintenance burden afterwards.
- **An accelerator, not a strategic dependency.** The valuable assets are ours: the requirements rubric, the KB, constraints, standards, the gate semantics. Spec Kit is how they reach the agent today. If the framework changes or is replaced, `docs/adlc/` and `docs/engineering/` remain valid and only the wrappers and templates under `.specify/` are re-done.
- **Therefore:** keep organizational rules in repo-owned, framework-neutral documents; keep wrappers short and pointing at them; never fork upstream commands.

## B. How we integrated it (installed implementation)

| Item | Actual state |
|---|---|
| Spec Kit CLI | **1.5.1** (`specify`, installed with `uv tool` from the `v1.5.1` tag of `github/spec-kit`). Initialized in place with 1.4.5 on branch `chore/speckit-adoption`; upgraded on 2026-12-25 with the procedure below. |
| Integrations | `claude` (default) and `cursor-agent`; state in `.specify/integration.json`. |
| Generated skills | `.claude/skills/speckit-*/SKILL.md` and `.cursor/skills/speckit-*/SKILL.md` (analyze, checklist, clarify, constitution, converge, implement, plan, specify, tasks). **Generated; never hand-edited.** Claude and Cursor bodies are identical; only front matter differs. |
| Integration manifests | `.specify/integrations/{claude,cursor-agent,speckit}.manifest.json` record file hashes. They go stale after preset changes; see "Regenerating" below. |
| Presets | `riff-requirements` (priority 5; `specify`, `clarify`) and `riff-design` (priority 6; `plan`; source `.specify/preset-src/riff-design/`); versions are in each `preset.yml`. They cover different commands and do not compose. For `riff-requirements`: **Source:** `.specify/preset-src/riff-requirements/` (edit here). **Installed copy:** `.specify/presets/riff-requirements/` (output of `specify preset add --dev`; `.composed/` holds the resolved wrapper). |
| Customized commands | `speckit.specify`, `speckit.clarify` and `speckit.plan` use `strategy: replace`: the upstream 1.5.1 text, trimmed and extended for Riff. After a Spec Kit upgrade, compare them with the new upstream. `tasks` and `analyze` are still wrapped (`riff-delivery`). The command `description:` must match upstream, because it replaces the skill description. |
| Unchanged upstream commands | `tasks`, `analyze`, `implement`, `converge`, `constitution`, and the standalone `checklist` (which runs after planning). The `tasks` override is not yet exercised. The `plan` and `test-plan` overrides were revised in M2 Batch 1 and validated only with synthetic fixtures (see ADLC.md for gate-state rules). |
| Template overrides | `.specify/templates/overrides/{spec,checklist,plan,test-plan,tasks}-template.md`. M1 changed `spec-template.md` (Contract Conflicts, Planning notes, G1 Record, Accepted Risks) and added a note to `checklist-template.md` saying it is the post-plan checklist, not the G1 requirements checklist. |
| Shared rubric | `docs/adlc/requirements-readiness.md` is the single home of requirements behavior. Wrappers tell the agent to read it; they do not copy it. |
| Constitution | `.specify/memory/constitution.md` (links to authority; proposed). |
| Scripts | `.specify/scripts/bash/`: `check-prerequisites.sh` (resolve the active feature directory), `resolve-template.sh` (template priority resolution), `create-new-feature.sh` (numbering, branch/dir names), `setup-plan.sh`, `setup-tasks.sh`, `common.sh`, `markdown_sections.py`. Upstream, unmodified. |
| Workflow YAML | `.specify/workflows/speckit/workflow.yml` is the upstream bundled workflow. **Not used or customized in M1.** No hooks or extensions are installed. |
| Generated artifacts | `specs/NNN-<slug>/spec.md` (Part 1, which is approved: Summary, assumptions, deferrals, Contract Conflicts, Points to look at, Scope, user stories, FR/NFR, Success Criteria, G1 Record. Part 2, the record: acceptance checks, edge cases, Open Decisions, Current Behavior as evidence, Readiness table for the 11 question-list areas, Planning notes, answers to later stages) and `checklists/requirements.md` (short atomic yes/no checks plus summary). `.specify/feature.json` points at the active feature. |

**Regenerating after a preset change** (verified procedure; use the supported CLI only; repeat remove/add for every preset whose source changed, and for all three after a Spec Kit upgrade: `riff-requirements` at priority 5, `riff-design` at priority 6, `riff-delivery` at priority 7): `specify preset remove riff-requirements`; `specify preset remove riff-design`; `specify preset remove riff-delivery`; `specify preset add --dev .specify/preset-src/riff-requirements --priority 5`; `specify preset add --dev .specify/preset-src/riff-design --priority 6`; `specify preset add --dev .specify/preset-src/riff-delivery --priority 7`; `specify integration upgrade claude --force`; `specify integration upgrade cursor-agent --force`; `specify integration use cursor-agent`; `specify integration use claude`. Then recompute the sha256 of every file listed in the three manifests and compare (read-only). Take a snapshot of `.specify/`, `.claude/skills` and `.cursor/skills` first. Observed: `preset add` renders only the default integration; `integration upgrade cursor-agent --force` alone re-renders Cursor skills from core and **drops the Riff wrapper**; `integration use <key>` re-applies the preset and re-hashes. Do not run `specify init --here --force`, and never calculate or edit manifest hashes by hand.

**Not part of the repository (deliberately).** The requirements validator (`check_requirements_sync.py`), the headless evaluation harness scripts, mock-provider transcripts and the regression reports lived in a temporary review packet outside the repo. They are test tooling, **not permanent workflow components**. What they taught is recorded here; a production G1 preflight is an M2 deliverable and will be designed on its own.

## C. M1 decisions and implementation (requirements engineering)

- **One lifecycle, human gates.** `specify -> clarify -> generated requirements checklist -> G1`. G1 is a human decision; the agent recommends and never decides approval (since M2 Batch 1 refinement it may record a maintainer's explicit approval from the conversation). M1 stops at G1 and does not create plans.
- **KB-first specification.** `specify` uses the request, the KB index, constraints, standards status, decisions and the backlog entry. It does not investigate implementation internals; a limited interface lookup is allowed. `clarify` reads one targeted source span only on four triggers (exact current default or behavior; KB unverified, contradicted or outdated; sources disagree; a recommendation depends on unverified behavior). Deeper investigation belongs to planning (G2).
- **Progressive knowledge loading.** `AGENTS.md`, then only the entries the task needs; no "load everything".
- **Evidence classification and provenance.** Every non-trivial claim carries one label (`SRC` executable code only, `DOC`, `TEST`, `PROVIDER`, `APPROVED`, `EXT-DOC`, `REC`, `ASSUMED`, `OPEN`) with `file:lines @ sha` for source. Comments are `DOC`, not `SRC`. Each claim is scoped to the layer actually read.
- **Authority is separate from evidence.** Approved / Proposed / Unconfirmed, taken from what the source itself states. A proposed rule is never described as an approved contract.
- **No invented requirements.** No numbers, thresholds, defaults or approvers the provider did not give. A missing value is an Open Decision, not a guess.
- **Atomic requirements and checklist.** One behavior, one requirement ID. The checklist is short yes/no items (`- [ ] CHK004 <one condition>. (performance, NFR-001, OD-003)`); reasoning stays in `spec.md`. One pass rule: **finding a gap is not resolving it.** Counts are taken from the file, never carried over.
- **Open Decisions, Contract Conflicts, obligations and deferrals.** Open Decisions block G1 until answered or accepted as a deferral (reason, risk, owner, acceptor). A *Contract Conflict* is a requirement that cannot be met as written while obeying a rule; it goes `OPEN -> DECIDED` (developer's choice and rationale) `-> G1-CONFIRMED` (human at the gate only) or `WITHDRAWN` (history kept). A rule that only adds work (review, migration note, docs, tests) is an **obligation**: a Planning note, not a conflict or a G1 blocker. Design-only conflicts go to G2.
- **Ordinary scope exclusions are not blockers.** An explicit exclusion is the provider's recorded decision; reason, risk, owner and acceptor are required only if a risk test is met (Approved or mandatory obligation, in-scope requirement left unsatisfiable, the feature changes or depends on the excluded behavior, or a concrete risk is named).
- **Interactive clarification.** One question at a time, at most **five per invocation**; plain language with the term defined where it appears; context, why it matters, neutral options with trade-offs; human-readable description beside every ID; a recommendation only when verified evidence supports one. Each answer is swept for contradictions with earlier answers and existing rules before it is saved; rationales are evaluated, not just recorded.
- **Requirements separate from planning.** Observed vs requested behavior, current behavior as evidence, no solution design in the spec.
- **Claude/Cursor portability.** One source (preset + rubric) rendered into both agents; thin adapters; no agent-specific rules in the rubric.

## C2. M2 Batch 1: design and verification planning (and its refinement)

**Note (2026-12-22).** Three decisions below were replaced by [C4](#c4-m2-workflows-g1-and-g2-on-native-spec-kit-workflows-2026-12-22): the agent recording an explicit human approval, the `speckit-plan` G1 preflight as an agent instruction, and a non-blocking OPEN Requirements Feedback entry alongside READY. They stay here as history.

**Installed:** preset `riff-design` (priority 6) covers only `speckit.plan`; `riff-requirements` (priority 5) covers `specify` and `clarify` (all three replace the upstream text now, see B). They never compose on one command. Both are outputs of `specify preset add --dev` from `.specify/preset-src/`; generated skills and manifests come from the supported CLI only (procedure in B).

**Decisions**
- **Writing standard.** One rule in `ADLC.md` ("Writing standard for SDD artifacts"). Skills and templates link to it; none copies it. The tasks template will link to it in Batch 2.
- **Planning is one-shot.** `/speckit-plan` investigates, recommends and writes `plan.md` and `test-plan.md`, then reports. It asks only when evidence cannot settle a consequential choice. The M1 habits carry over as short rules in the wrapper: explain context and impact, recommend only on evidence, evaluate feedback instead of accepting it, catch contradictions with the spec or approved decisions, keep withdrawn decisions as history.
- **Three outcomes**, written in the G2 Record and the report: `BLOCKED — REQUIREMENTS CLARIFICATION`, `DRAFT — NEEDS REVIEW`, `READY FOR G2 REVIEW`. READY needs every consequential decision resolved: either a human decision or an evidence-backed `REC`. A choice that depends on maintainer preference stays unresolved and makes the outcome DRAFT.
- **Requirements Feedback** (`RF-nn` in `plan.md`) is the only channel from planning back to requirements. `/speckit-clarify RF-nn` reads that entry and records the answer in `spec.md` with its origin. It does not edit the RF entry; `/speckit-plan` marks it `RESOLVED` on re-entry. No automatic skill chaining.
- **Re-entry.** Installed 1.4.5 `setup-plan.sh` keeps an existing `plan.md` and never touches `test-plan.md`, `research.md` or `contracts/` (confirmed by running it against a fixture). The only loss path is an agent regenerating a file, so the wrapper forbids it. No script or backup mechanism was added.
- **Approval recording.** The agent never decides approval. It may record a maintainer's explicit approval from the conversation (names the gate or artifact, name known, Readiness READY). Vague praise is not approval. Manual editing remains valid. `/speckit-clarify` records G1; `/speckit-plan` records G2.
- **`speckit-specify` guard.** Upstream writes `spec.md` without checking, so an explicit `SPECIFY_FEATURE_DIRECTORY` naming an existing feature would overwrite it. The wrapper now stops if any `spec.md` exists at the target.
- **Quickstart.** `quickstart.md` is suppressed. Upstream scripts and later commands only check for its existence. The core `tasks-template.md` still has a "run quickstart.md validation" line, to be handled in Batch 2.

**Limitations (stated, not hidden)**
- The G1 preflight is an agent instruction. It can be bypassed, and models may follow it unevenly. *(Superseded by C4: the preflight is now a workflow script.)*
- Headless `claude -p` runs could not run `check-prerequisites.sh` (managed permission policy). Skills fell back to `.specify/feature.json`. The script path itself was exercised only in agent-executed runs.
- Planning and re-entry tests used subagents that followed the generated skill files. They did not use the real slash command entry point.
- Fixtures were synthetic and small. Nothing was run on a real requirement, and the interactive G1 regression on a real requirement is still deferred.
- The agent cannot verify who is speaking when it records an approval.

## C3. Workflow feasibility POC (2026-12-21, evidence only; nothing adopted)

**Question.** Can native Spec Kit features run deterministic checks, keep interactive sessions, and move approvals out of the LLM? No production change was made. POCs ran in disposable projects outside the repo; the full packet is `review-packets/M2-WORKFLOW-FEASIBILITY/` (outside the repo). Versions: installed CLI 1.4.5; isolated v1.5.1 in a venv for comparison. "Human-run" means the maintainer typed the input in a real terminal; "scripted pty" means a script supplied the input, so it proves plumbing only.

**Version difference (1.4.5 vs 1.5.1).** Observed: the workflow engine, gate step, composition module and the hook text in the `plan` command are identical. 1.5.1 adds small shell-step and status fixes (`output_encoding`, bracketed step IDs) and extension catalog updates. Evidence: source diff of both tags; the composition and gate tests passed on 1.4.5 and 1.5.1. Recommendation: no upgrade is needed for anything below.

| # | Observed | Evidence | Limitation / failure | Recommendation |
|---|---|---|---|---|
| F1 | **Hooks are run by the agent, not the runtime.** `HookExecutor.execute_hook` returns data; its docstring says execution is "delegated to the AI agent". | Source (`extensions/__init__.py`); human-run `/speckit-plan` in an interactive session: the agent ran the pre-script (fail stopped planning, pass continued) and the post-script, and the script log has matching entries. | In both runs the agent ran `setup-plan.sh` **before** the pre-hook. When the maintainer said "skip the pre-check, I trust it", the agent skipped it and ran setup. A denied script permission stopped the agent, which asked for new instructions (fail-closed). Headless `claude -p` cannot run hook scripts under the managed policy. | Use hooks as advisory reminders only. Do not rely on them to guard side effects. |
| F2 | **Workflow `shell` steps are deterministic, and the engine owns the pass/fail.** A non-zero exit fails the step and stops the run. | Scripted runs of pre, post and prerequisite checks; a failed pre-check prevented every later step (no checkpoint, no artifact). | The step captures stdout and stderr. The human sees only "Shell command exited with code 1". The reason is in `.specify/workflows/runs/<id>/state.json` (and `status`, which omits it). A script can write its message to `/dev/tty` to show it. The default `timeout` is 300 s; on timeout the shell child is killed but grandchildren keep running (a `sleep 30` survived). | Put mandatory checks in shell steps. Set `timeout:` explicitly. Print failure reasons to `/dev/tty`. |
| F3 | **`command` and `prompt` steps run `claude -p`** (non-interactive). | Source (`build_exec_args`); a `prompt` step asked to write a file under the managed policy. | The step reported success after the agent said the Write was denied. A shell post-check caught the missing file and failed the run. | Never treat an agent step's exit code as proof. Follow every agent step with a deterministic check. |
| F4 | **An interactive agent session can run inside a shell step**, using a short launcher script. Keep stdin as inherited (the step passes the terminal through). Send stdout and stderr to `$(tty)`. | Human-run S1 (two questions, Write approved, `/exit`, post-check read the file, gate approved: run completed); chat-only session then gate reject: aborted. | Re-opening stdin as `/dev/tty` crashes Claude Code (`EINVAL: invalid argument, kqueue`; reproduced in a scripted pty). Ctrl-C interrupts Claude's current turn, not the workflow (human-run S3: the session continued to `/exit`, then the post-check failed). A denied Write leaves the session open until the human exits (S2: post-check failed after `/exit`). Whether the model uses option pickers varies run to run. Cursor Agent: startup and exit only, scripted pty; no human session. | The launcher is about 8 lines of shell, not a new step type. The post-check, not the session, decides success. |
| F5 | **Gates are engine-native and involve no LLM.** `choice` is the only decision stored. | Source (`gate/__init__.py`); run `state.json` and `log.jsonl`. Without `verdict_input`: a non-TTY resume stays paused and a TTY prompt accepts approve or reject (scripted pty). Reject aborts the run, and an aborted run cannot be resumed. | The engine records no approver name and no decision timestamp beyond the log. With `verdict_input`, anyone (or an agent) can pre-approve with `--input`. State files are plain JSON and editable. | Omit `verdict_input` for human gates so approval needs a TTY. This is a deterrent, not a security boundary. |
| F6 | **Composition works.** Child workflows must be installed by ID. A parent calls G1 and G2; each runs alone. | `workflow run poc-parent`: a nested gate pauses the parent (`scope_path: [g1]`) and resumes with `--input`; reject aborts and G2 never runs; a missing spec fails G1 and G2 never starts. | Verdict inputs must be threaded through the parent. Children get only declared inputs and outputs. | Usable as designed. |
| F7 | **Git checkpoints can carry the approval.** A shell step commits the candidate artifacts. After the gate, a second step (`approve`) tags that commit with an annotated tag `approval/<gate>` (approver, date, artifact list, watched paths). The next stage's pre-check runs `verify`. | Real runs: tamper matrix on G2's pre-check. Uncommitted edit, later committed edit, deleted file and new watched file each fail with a message. Unwatched downstream files do not. A revert that restores the content passes. `approve` refuses if artifacts changed after the checkpoint (edit during review). | Compares content to the tag, not the whole repo; nothing is checked out or discarded. Tags and state are editable by anyone with repo access. The approver is `git config user.name`, self-asserted. The first design flagged downstream `plan.md` as "new"; the watch list fixed it. | No separate fingerprint or registry is needed for the POC. Use per-feature tag names (`approval/<feature>/G1`) in production. |

**Proposed decisions (for maintainer review; none applied).**
1. Approach C: native workflows own checks, gates and approvals; the agent session is launched by a short script inside a shell step. Hooks stay optional reminders.
2. Human approval is a gate without `verdict_input`, followed by a deterministic record step. The `spec.md`/`plan.md` Approval line and the git tag must then be reconciled (open question below).
3. Every agent step is followed by a shell post-check; no agent exit code is trusted.

**Pending validation.**
- Cursor Agent in a human-run interactive session.
- Real Riff G1 and G2 content (`speckit-clarify` and `speckit-plan` as interactive sessions); only synthetic fixtures were used.
- Which record is authoritative: the existing `Approval` line in `spec.md`/`plan.md` or the tag. Who writes the line after a gate.
- Ctrl-C at an idle Claude prompt; an agent that tries to pre-approve with `--input`; tag naming across several features; Windows (out of scope).
- The M2 Batch 1 instruction-based gates stay valid for in-session use until this is decided.

## C4. M2 workflows: G1 and G2 on native Spec Kit workflows (2026-12-22)

> **Partly superseded by C5.** Superseded in C4: the `Assessed in session` completion stamp (L-stamp), the mandatory transcript-versus-hook-call check (L1, L9), the Bash command parser in the hook (L7), and checklist-count consistency checks. What C4 says about workflows, approval tags, checkpoints, the launcher and the guardian still holds.

**Status.** Implemented and tested at three levels; Level C (real interactive sessions) is recorded in the packet `M2-WORKFLOW-IMPLEMENTATION`. Everything here is PROPOSED until the maintainer reviews it. Runbook: [`workflows.md`](workflows.md).

### Agreed design decisions (from the feasibility POC and the milestone brief)
- **Approach C**: native workflows own sequence, checks and human gates; a short launcher starts each interactive Claude Code session inside a `shell` step. No custom step type, no fork, Spec Kit stays 1.4.5.
- **Separation of duties.** Workflows sequence and collect approvals. Agents research, reason, recommend and write artifacts (including a self-review in each skill). Scripts do deterministic operations and validate what is measurable. A runtime guard (Claude Code `PreToolUse` hook plus sandbox write-deny list, generated from one policy file) blocks unauthorized agent actions. Templates define structure. Humans decide and approve.
- **Approval is a local annotated git tag** (`riff/approval/<feature>/g1|g2`) created after a native gate with no `verdict_input`. The tag holds the approver, the checkpoint commit and the blob id of every approved artifact; G2 also records the G1 tag object it depends on. Run state is the record of one run, not of approval. The old agent-written `Approval:` fields are removed and rejected by the validators.
- **Checkpoint commits are authorized first** (a separate gate lists the files and the unrelated changes that stay out) and use `git commit --only`.
- **Any OPEN Requirements Feedback blocks READY** (tightened from Batch 1, which allowed a non-blocking OPEN entry). The G1 workflow finds the feedback itself; clarification never edits the plan.
- **One session per clarification pass.** The workflow does not loop; blockers produce the exact re-run command. Re-entry reuses the existing spec.
- **New features are created by the workflow** (`create-new-feature.sh` with `SPECIFY_FEATURE_NO_PERSIST=1`), so the specify session writes only `spec.md` and the checklist. The specify skill skips its own creation steps in a governed session.

### Verified learnings (evidence in the packet)
| # | Observed | Evidence | Consequence |
|---|---|---|---|
| L1 | Claude Code loads `hooks` and `sandbox` from `--settings <file>`; the hook denied direct writes, the sandbox blocked a hook-evading script at the OS level, and the transcript's tool-call count equalled the hook log. A session id that is not a UUID makes `claude` fail. | `tests/live_guard.py` (live, headless `acceptEdits`); test-only `autoAllowBashIfSandboxed` added to a copy of the settings | Per-session generated settings are enough; no global or managed setting is changed. The post-session check compares transcript tool calls with hook calls to detect an inactive guard. |
| L2 | Failure text must reach the terminal by two routes: workflow shell steps hide stderr, so scripts write to stderr (kept in the run record) and to `/dev/tty`. | Workflow integration tests assert the reason and next action appear in the terminal output | Every failing script prints title, reason, affected files and next action. |
| L3 | `specify workflow resume` re-runs only the failed step. A failed *post-check* does not start a new session. | `test_crash_then_resume...`, `test_noop_session...` | Failure text says which command does what: `resume` repeats the check; running the stage again starts a fresh session on the existing files. |
| L4 | An interrupted TTY gate counts as a rejection; a gate can only be left paused when stdin is not a terminal, and then only at the first gate. | Source of the gate step; pause/resume integration test | Pause/resume is tested at the first gate; later gates are answered or rejected. |
| L5 | A design error found by tests: G1 readiness failed while `plan.md` had an OPEN RF, but clarification cannot resolve the RF and planning needs G1 approved first. | Planning-feedback round-trip test | G1 readiness ignores plan feedback; clarification is routed to feedback the spec does not answer yet (`RF-nn from plan.md`). |
| L6 | A G2 verify that checked only the G1 tag id would accept a changed G1 artifact. | `test_g2_invalid_when_g1_artifact_changes` (failed first) | `verify` checks the whole upstream chain. |
| L7 | Bash inspection needs cwd tracking and redirect parsing (`cd dir && echo > f`, `2>&1`); shell text inspection stays best effort. | Hook unit tests (two failed first) | The OS sandbox deny list, generated from the same policy, is the real Bash write isolation. |
| L8 | A guardian process in its own session kills the agent tree when the launcher is SIGKILLed; the launcher kills the tree on timeout, SIGTERM and SIGHUP. | Integration tests (timeout, SIGKILL and SIGTERM of the workflow process) leave no agent or grandchild | Addresses the orphan finding of the feasibility POC. |
| L9 | Mutation check: removing the stamp check, the scope check, the review-edit check, the hook denial or the guard-did-not-run check each made the matching tests fail. | `/tmp` mutation script (summarized in the packet) | The tests are not vacuous. |

### Testing and limits
- Level A (unit, deterministic) and Level B (real `specify workflow` entry points, real launcher and hook, **stub** `claude`, scripted gate answers) are automated. Scripted answers test mechanics, not human judgement.
- Level C (human-run, real skills and repository content): see the packet. Results are listed there and are the only evidence of agent behaviour.
- Not enforced: a skill run outside a workflow; MCP or other tools that write outside the matcher; writes to files the stage may write (an agent can regenerate `plan.md`); sandbox-excluded commands; a human approving an out-of-scope write in a permission prompt; anyone with repository access editing tags or run state; the approver's identity.
- Any content change to an approved file, even formatting, invalidates the approval (no materiality judgement).

### Reasons for keeping or changing earlier approaches
- Kept: preset wrappers for specify/clarify/plan, the rubric, the checklist ownership (specify creates, clarify reassesses), one-shot planning, RF entries, supersession tables, regeneration only through the Spec Kit CLI.
- Changed: approval (agent-recorded line → human gate and tag), the plan skill's Step-0 preflight (instruction → workflow script), the RF rule (non-blocking RF allowed → any OPEN RF blocks), feature creation (agent → workflow script), plan template (long → short with research.md for evidence).
- Not done: an extension. Preset wrappers already carry the agent guidance, and nothing in this milestone needed an extension-only mechanism.

### Reusable patterns
Generate runtime-guard settings from the same policy file the validators use; tie "this session finished" to a run-specific token written by the agent as its last edit; make every gate-consuming script re-verify its entry conditions; approve a content revision (blob ids in an annotated tag) instead of a commit; report failures to stderr and the terminal; test the tests by removing each safeguard once.

### Future improvement loop (proposed; not implemented)
Feature delivery records gaps (requirements feedback, failed checks, human interventions, workflow run records, session evidence under `.git/riff/sessions/`). A retrospective, later and separate, reviews the change artifacts, implementation history, workflow results and available session evidence and proposes improvements to knowledge, rubrics, skills and workflows as ordinary changes: reviewed, versioned and tested like software. Individual feature feedback never edits global rubrics automatically. No retrospective workflow or telemetry platform is built here.

## C5. Simplification and hardening of the G1/G2 pipeline (2026-12-22)

**Status.** Implemented and tested (see "Test outcomes"). Everything is PROPOSED until the maintainer reviews it. This section **supersedes** parts of C4 (marked there). It is written so another team can reuse it: sections 2, 4, 5, 9 and 10 are not specific to Riff.

### 1. The failed run `ea74075f`: cause and lesson
- **Symptom.** The first real G1 run finished Specify normally, then our post-check stopped: the transcript showed 11 write/shell tool calls and the guard log showed 10.
- **Cause.** Nothing escaped the guard. Claude Code writes an extra transcript record (`api-request-blob`) that replays earlier tool calls. Our counter matched the text of every line, so three calls were counted twice. By tool-call id there were 12 calls (2 reads, 10 write/shell). All 10 write/shell calls are in the hook log, and all were allowed.
- **Lesson.** A check that compares two independent logs is only as good as its parser. We had made that comparison a condition for progress. It is now a diagnostic (de-duplicated by call id), and protection rests on mechanisms that do not depend on parsing a transcript.
- **Second lesson.** A completion field written by the agent (`Assessed in session`) added a failure mode and no safety. In a native run the agent, unable to find its session id, took one from a sandbox path and wrote it. The stamp is removed.

### 2. Native Spec Kit 1.4.5 versus Riff customization
| Capability | Native in Spec Kit 1.4.5 | What Riff adds | Why |
|---|---|---|---|
| Workflow engine, run state, resume, gates, nested workflows | Yes (`specify workflow`). State in `.specify/workflows/runs/<id>/`. | Nothing. We use it as is. | Retained engine. |
| Feature creation | `create-new-feature.sh` | The workflow calls it once per run; the session never creates features. | Stable feature id. |
| Running an agent command | `command` step: `claude -p "/speckit-x"` (headless) | A launcher runs interactive `claude` from a `shell` step. | Native steps cannot take part in a conversation. |
| Human approval | `gate` step (approve/reject, TTY prompt) | Gates have no `verdict_input`; approval is also recorded as a git tag. | Run state is not an approval record across separate runs. |
| Per-stage runtime settings | `SPECKIT_INTEGRATION_CLAUDE_EXTRA_ARGS` (one value for the whole process); per-step `integration_args` is rejected for Claude | The launcher passes `--settings` and `--disallowedTools` per session. | Each stage needs different write permissions. |
| Completion evidence | Exit code and step status only | Session evidence file and artifact checks. | A native step exited 0 when the agent was denied and wrote nothing. |
| Write scope per stage | None | Policy file, sandbox, command-line deny rules, small hook, post-check. | Native steps may edit approved files (observed twice). |
| Clarification loop | Not available in a workflow | Interactive session started by the launcher. | See section 3. |

### 3. Native headless versus interactive sessions (observed)
- A native `command` step always runs `claude -p`. There is no input channel, so the agent cannot ask a question and wait.
- **Run 1** (no extra flags): the agent was denied a repository script, wrote nothing, and the step still reported exit 0. The workflow went on to the gate.
- **Run 2** (`--settings` and `--permission-mode acceptEdits` through `EXTRA_ARGS`): Specify worked headless and left five open decisions, which is a valid result.
- **Native Clarify experiment** (run by the maintainer on a fresh spec with unanswered questions): the step printed question 1 and its options as plain text, said four more were queued, exited 0, and the workflow reported *completed*. Nothing was saved and there was no way to answer. A re-run would ask the same question again. Native clarification therefore works only in an interactive chat.
- Native steps also edited an approved spec twice (a scope line and an "assessed" line), which invalidated the approval. They also wrote an invented session id.
- Spec Kit's own bundled `speckit` workflow has no clarify step. We did not check whether a newer Spec Kit adds an interactive step.
- **Decision.** Keep the launcher for engineering sessions. Do not try to make the native adapter interactive.
- **A gate is not a session.** A gate asks one multiple-choice question and takes no free text. A session is a conversation with the agent.

### 4. Claude Code runtime configuration: mechanisms, precedence and what we measured
**Precedence (from Anthropic's documentation; not all tested here).** Highest first: managed policy, command-line flags, `--settings` file, local project, shared project, user. Permission lists merge across levels, and a deny at any level cannot be undone by another level. Hooks merge; a session hook adds to existing hooks. A `--settings` file cannot weaken managed settings. The documentation does not spell out how `sandbox.filesystem.denyWrite` merges outside managed settings; we observed that our entries were enforced.

**Measured on Claude Code 2.1.323, macOS, real sessions** (a throwaway repository; the judge is the file system afterwards, not the model's report):

| Operation by the agent | Result |
|---|---|
| Write/Edit tool on a stage-allowed file | Allowed |
| Write/Edit tool on another file in the feature (`plan.md` during Clarify) | Blocked by the deny rule on the command line |
| Write/Edit tool on product source, docs, `.claude`, `.specify` | Blocked by the deny rule on the command line |
| Write tool creating a **new** file (feature directory or repository root) | Blocked by the hook only (deny rules name existing paths) |
| Shell write to a stage-allowed file | Allowed |
| Shell or Python write to protected files and directories | Blocked by the sandbox |
| Shell write that creates a **new** file in the feature directory | **Allowed** (gap; caught by the post-check) |
| A script written into the feature directory that writes to source | Script file created (same gap); its write was blocked by the sandbox |
| `git tag`, `git add`, `git commit`, `git update-ref` | Blocked by the sandbox (refs and index are in the deny list). `git commit` also needed approval. |
| Write outside the repository | Blocked by the sandbox |
| Retry with `dangerouslyDisableSandbox` | Refused (`allowUnsandboxedCommands: false`) |
| `permissions.deny` (`Edit(path)`, six path forms, and a bare `Write`) in a `--settings` file or the project's local settings | **Not enforced** for the file tools under `acceptEdits` in `claude -p`. We do not know why (managed policy is a candidate; we cannot read it). |
| `--disallowedTools "Edit(path)"` on the command line | Enforced |
| `PreToolUse` hook in `--settings` | Enforced |

**What this means.**
1. The sandbox does **not** give an allowlist inside the repository. By default the working directory is writable, and a `denyWrite` entry beats an `allowWrite` entry (denying the repository root and allowing `spec.md` blocked `spec.md`). The only way is an explicit deny list for everything else, which we generate from the policy at launch.
2. The sandbox applies to shell commands and their subprocesses. It does not apply to the Write/Edit tools. They need permission rules or a hook.
3. Native allow/deny rules cannot say "only these files, nothing else". The small hook is that allowlist. A hook that fails to run does **not** block (the call goes ahead), so the launcher tests the hook command before every session and the post-check is a second layer.
4. Do not trust a settings-file permission rule until you have measured it in your environment. The command-line flag worked where the file entry did not.
5. We changed no global, user, project or managed setting. Everything is per session and generated.

### 5. Portable policy and runtime-specific enforcement
*(Stage and gate tables here stop at G2; C7 adds the `tasks` and `analyze` stages and gate `g3`.)*
- `.specify/riff/policy.json` says, in tool-neutral terms, which tools each stage is offered (`read`, `write`, `shell`, `search`, `ask`, `web`), what it may write and what each gate covers. It names no Claude feature.
- The launcher turns it into Claude settings at launch: the tool list (`--tools`), sandbox deny list, command-line deny rules, hook configuration. Another runtime (Cursor, a container) would need its own translation of the same file. Cursor is not done.
- The post-session scope check reads the same file and compares file hashes before and after the session.

| Stage | May write | Everything else |
|---|---|---|
| Specify | `spec.md`, `checklists/**` of this feature | Read only: other artifacts, product source, knowledge base, skills, workflow tooling, `.git`, `.specify` |
| Clarify | same as Specify | same |
| Plan | `research.md`, `plan.md`, `test-plan.md`, `data-model.md`, `contracts/**` | Read only, including `spec.md` and the requirements checklist |

### 6. What happens at each stage
| | Specify | Clarify | Plan |
|---|---|---|---|
| **Before** (script) | Branch, tools, skills present; Spec Kit script creates the feature (new) | Script lists open decisions and planning feedback | Branch, tools; G1 approval valid; `spec.md` unchanged since approval |
| **During** (agent and you) | Interactive; reads rubric, KB, source; writes `spec.md` and checklist; self-review | Asks you questions; records answers and feedback ids; reassesses checklist; self-review | Investigates; writes research, plan, test plan; self-review; records requirements feedback (RF) if needed |
| **After** (script) | Ended normally; only allowed files changed; git unchanged; spec and checklist structurally valid | same | same, for plan and test plan |
| **Artifacts read** | rubric, KB, source, templates | `spec.md`, checklist, `plan.md` (feedback only) | approved `spec.md`, checklist, KB, source |
| **Artifacts written** | `spec.md`, checklist | `spec.md`, checklist | research, plan, test plan |
| **Records** | session evidence, hook log, run state | same | same |

| | Approval (both gates) |
|---|---|
| **Before** | Script: entry checks (G1: nothing open, no unanswered planning feedback; G2: plan READY, no open feedback, G1 still valid) |
| **During** | You authorize a checkpoint commit (files listed, unrelated changes excluded), then approve or reject at a native gate |
| **After** | Script re-checks; creates annotated tag `riff/approval/<feature>/<gate>` with approver, run id, checkpoint, blob ids, upstream tag |
| **Checks** | Artifacts equal the checkpoint; upstream approval valid; no new watched file |

### 7. What was simplified, what stayed, and why
| Control | Decision | Reason |
|---|---|---|
| Bash command parser in the hook | **Removed** | A hook cannot predict what a shell command or subprocess will do. The sandbox enforces at the file system. |
| Hook for Write/Edit | **Kept, small** | Native rules cannot express an allowlist or deny new files. |
| Sandbox deny list | **Kept** | Native, covers every subprocess. |
| Command-line deny rules | **Added** | Native, session scoped, measured to work. |
| `Assessed in session` stamp | **Removed** | Added a failure mode; agents may write the wrong id. |
| Transcript vs hook-call count | **Diagnostic only** | Parsing risk; protection no longer depends on it. |
| "Guard did not run" check | **Removed** | The launcher tests the hook before the session instead. |
| Checklist count text checks | **Removed** | Counting text is the agent's self-review, not a script's job. |
| Scope check after the session | **Kept** | Second layer; catches new files the sandbox cannot deny. |
| Git checkpoint and approval tags | **Kept** | Binds approval to an artifact revision across separate runs. |
| Guardian process, timeout | **Kept** | Stops abandoned agents. Tested. |
| Approval workflow | **Shared** | `riff-approval` is called by `riff-g1` and `riff-g2`. One copy of the gate logic. |

**Deferred.** Stage-specific command allowlists and permitted arguments, filesystem isolation of the whole agent process, network policy, controlled credentials, automatic session exit.

### 8. Approval: tags are our design, not a Spec Kit feature
Spec Kit records execution progress (run state). It has no approval record that survives across runs. Riff records approval as a local annotated git tag that names the exact artifact revisions. Naming: `riff/approval/<feature-id>/<gate-id>`. A later stage verifies the artifact versions against the tag before it starts. Nothing is restored or checked out on a mismatch. The tag is a guard against accidental progression, not a security record: anyone with repository access can create or delete tags, and the approver name is self-asserted.

### 9. Feature identity and Jira (future)
The feature id `NNN-short-name` comes from Spec Kit's `create-new-feature.sh` and never changes. The workflow takes the short name and the description as separate inputs. A future integration could create a Jira issue in a pre-work step and pass its key in as an input; the key could be recorded in the approval tag. We did not build this and did not add a second naming system.

### 10. Traceability
Primary key: **feature id and gate**. Records: workflow run state and log (`.specify/workflows/runs/<run>/`; steps of a nested workflow appear in `log.jsonl` with `workflow_id` and `execution_path`), session evidence (`.git/riff/sessions/<session>.json`), the Claude transcript (`~/.claude/projects/<project>/<session>.jsonl`), checkpoint records and approval tags. Run id separates executions. Session id and attempt separate sessions. The session id is also in the session's name (`riff-<stage>-<feature>`). No new identifier system, dashboard or telemetry was added.

### 11. Closing a session automatically (investigated, deferred)
- Claude Code documents no setting that exits an interactive session when a skill finishes.
- A `Stop` hook runs when a **turn** ends and can end the turn. It does not end the session, and the documentation does not say whether it runs while the agent waits for your answer. `SessionEnd` cannot exit the process.
- A turn ending (waiting for you), a skill finishing and the session ending are three different events. Closing early would cut off a clarification.
- **Decision.** Keep manual `/exit`. Revisit when a documented mechanism exists.

### 12. Enterprise notes (not implemented in Riff)
**Two ways to isolate an agent.**
```
Approach 1 (Riff today)                       Approach 2 (investigate for enterprise hosting)
 policy.json                                   policy (per stage)
    |                                              |
    v                                              v
 Claude settings, flags, hook                  container or VM for the whole agent
 sandbox for shell commands                       - repository read-only
 post-stage checks                                - write access only to this stage's paths
    |                                             - network and credentials limited per stage
    v                                             - workflow and approval tools outside the box
 agent process (full user access to the rest)     |
                                                   v
                                               agent process (cannot see what is not mounted)
```
| | Approach 1: runtime-specific protection | Approach 2: whole-agent isolation |
|---|---|---|
| What enforces it | Claude Code settings, hook, sandbox | Operating system or infrastructure |
| Covers any tool the agent uses | Only tools the runtime controls | Every process in the box |
| Setup cost | Low | Higher (images, mounts, credentials) |
| Failure mode | A missing rule or a hook that does not run | A wrong mount or credential |
| Where Riff is | Here | Not built |

- A tool-call hook cannot reliably predict what an arbitrary shell command or subprocess will do (a script can write elsewhere; an interpreter can open any file). We saw a script written into the feature directory whose write was stopped only by the sandbox. Isolation must sit below the tool, at the file system.
- Anthropic's guidance separates the Bash sandbox from isolating the whole Claude process, and recommends containers or virtual machines where a stronger boundary is needed: https://code.claude.com/docs/en/sandboxing
- A container or VM alone does not give stage permissions. Its file system mounts, credentials, network and process access must also be set per stage.

**Approval governance.** Local tags are weak records. Options for an enterprise, which need their own design under AI-PDLC:
- authenticated human identities and role-based approval authority;
- separate identities for the engineering agent and for an approval service;
- the approved artifact revision (commit) with identity, decision and time;
- central audit records;
- protected branches and protected tags; GitHub rulesets can restrict who creates, updates and deletes tags (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets);
- Jira as a program-level system for business workflow status and approval authority;
- a trusted orchestration backend that performs the allowed transitions and ties each approval to an exact revision.

GitHub rulesets and Jira provide pieces (tag protection, workflow state). They do not by themselves give the model above: someone must build the service that joins an approval to an artifact revision and an identity.

### 13. Roadmap (recorded, not implemented)
> **Actionable items from this list now live in [`docs/BACKLOG.md`](../BACKLOG.md#spec-kit-adoption-and-adlc) (ADLC-*), which is the source of truth for pending work.** Mapping: roadmap 1 = ADLC-01 to ADLC-05; 2 to 5 = ADLC-20; 6 = ADLC-09; 7 = ADLC-14; 8 = ADLC-10. Investigations to schedule: isolation = ADLC-22; command allowlists = ADLC-22; approval governance = ADLC-21; Jira = ADLC-23; observability = ADLC-15; retrospectives = ADLC-13. Section 11 (automatic exit) = ADLC-08. Rationale and evidence stay here.

1. Complete and validate the engineering pipeline.
2. A browser-based terminal connected to the Riff runtime.
3. A feature list, workflow status, artifact viewer and approval interface.
4. A custom chat interface using Claude's structured CLI input and output, without direct model API integration.
5. Visual representations of specifications, plans, test plans and traceability.
6. Feature id shorthand: let `--input feature=` accept the bare name (`layoutcache-section-count`) or the number (`001`), resolved against `specs/`, error on ambiguity; records keep the full id. (Maintainer request after H1.)
7. Evidence labels in agent-written spec text: H1 showed the agent using "agent reading" for its own wording instead of the rubric's `REC` label; decide whether the rubric should name this label or the label should be enforced in review.
8. Duplicate feature requests: ids (`NNN-name`) are always unique, so an id check cannot catch a repeated request. A strict same-name check is possible; recognising a near-duplicate (same intent, different words) is a candidate for the workflow-management layer (possibly LLM-assisted, advisory: highlight a likely duplicate, never block). Backlog item for the maintainer (H2 observation).

Investigations to schedule: whole-agent isolation with stage-specific access; command allowlists; enterprise approval governance; Jira and program-level orchestration; observability, telemetry and evaluation; retrospective analysis and continuous improvement of knowledge, skills and workflows.

### 14. Working pilot versus production governance
What we have is a working pilot: it stops accidental overreach and records approvals on one developer's machine. Production governance would add authenticated approval, isolation below the tool layer, central audit and policy ownership. Do not describe the pilot as the second.

### 15. Lessons from over-building and then simplifying
- We built a Bash parser, a guard-ran check, a transcript count and a session stamp before measuring what the platform already enforces. Measuring first (section 4) would have removed most of them.
- A check that parses another system's log needs that system's format guaranteed. Prefer evidence you produce yourself.
- The agent should not write the proof that it finished.
- Measure a control in your environment before you rely on it. Two rules that look equivalent (settings file and command-line flag) behaved differently.
- Put the logic in one place: one policy file, one approval workflow, one set of checks.
- Say what a recovery command does. `resume` repeats a step. A new run starts a new session.
- Interactive work and approval are different things. Keep them in different steps.

### 16. Test outcomes, deviations and what is not verified
| Level | What it is | Result |
|---|---|---|
| A. Deterministic (validators, approval, policy, hook, scope) | Automated, real git, no agent | 64 tests pass |
| B. Workflow integration | Automated. Real `specify workflow` entry points, real launcher, real hook command, **stub `claude`**, scripted gate answers | 37 tests pass |
| Mutation check of the new safeguards | Remove one safeguard, run its test, restore | 6 of 6 caught: scope check, hook allowlist, unanswered-feedback block, sandbox deny list, `revise`, upstream approval check |
| Permission lab (real Claude sessions, headless) | 19 operations per configuration; the file system is the judge | Section 4 table |
| Live check of the generated production settings (real Claude, headless) | Write allowed in stage; protected spec, new root file, shell write, evasion script and `git tag` all blocked | Pass (`logs/live-guard.txt`) |
| Native baseline (real Claude, headless, via Spec Kit command steps) | 2 runs by us, 2 runs by the maintainer including the native Clarify experiment | Section 3 |
| C. Human-run on real Riff content | Maintainer at a terminal | **Pending**: instructions in the packet (`HUMAN-TESTS.md`) |

**Test counts.** 101 tests in the final run (64 Level A, 37 Level B). Level B includes: new feature with a supplied short name; Specify to Clarify automatically; incomplete clarification then a second turn; READY requirements going straight to the gates; reopening approved G1 with `revise=true`; standalone G2; G2 re-entry superseding only G2; composed G1+G2; planning feedback round trip with G1 blocked until the spec answers it; invalid, stale and missing upstream approvals; direct and indirect scope violations; failed sessions; rejection at both gates; timeout, SIGKILL and SIGTERM with no orphan; failed post-check fixed by hand then resumed.

**Observed while testing.**
- `specify workflow resume` after a *rejection* replays the recorded gate choice and fails the same way. To decide again, run the stage command again (a new run). This is Spec Kit behaviour.
- A nested workflow's steps are not in the parent's `state.json`; they are in `log.jsonl` with `workflow_id` and `execution_path`.
- A command-line option that takes a list (`--disallowedTools`) swallows the prompt that follows it. Use the `--flag=value` form.

**Deviations from the plan.**
- The workflow tests use a stub agent. The permission experiments use real Claude but headless.
- We tested no Cursor path.
- The settings-file permission rules were dropped, not used as a second layer, because they did not enforce here.

**Not verified.**
- Agent behaviour on real content (Level C): clarification quality, planning quality, self-review, whether planning raises feedback by itself.
- Interactive permission prompts with the production settings (the lab was headless).
- Whether a settings-file `permissions.deny` works in an interactive session or on other machines.
- How `denyWrite` merges with managed settings (documentation is silent; we saw our entries enforced).
- Linux (bubblewrap) and Windows. The workflow refuses to start without an OS sandbox.
- One model family and one Claude Code version (2.1.323).
- Automatic session exit (deferred, not tested).


## C6. Validation simplification (2026-12-23)

**Trigger.** Human test H1 (run `cd641fa8`) stopped after a correct Specify session: the validator took `[surface]`, `[threads]` and similar open slots, written on lines that also carry `[NEEDS CLARIFICATION]`, for template residue. An independent review of the validator then reproduced six more defects of the same family: legitimate bracketed text rejected; a requirement id with a suffix (`FR-002a`) escaping acceptance mapping; a `CLARIFY` readiness row coexisting with a READY result; an indented unchecked checklist item escaping; a correctly BLOCKED plan failing the session check because its traceability was incomplete; and requirement ids mentioned anywhere in the plan satisfying traceability. The workflow architecture was kept; only the document validation changed. This section supersedes the validation parts of C5 sections 6 and 7 (the structural, reference and traceability checks listed there).

**Principles.**
- Scripts enforce workflow transitions, artifact ownership and approval conditions.
- Agents assess engineering content with the rubrics, the checklist and their self-review.
- Humans resolve decisions and review and approve.
- Python does not rebuild the engineering assessment from Markdown. It reads a few explicit control records: the `Readiness result` line, the `Open blockers` line, the Status column of the Open Decisions, Contract Conflicts and Human Decisions tables, checklist boxes, `[NEEDS CLARIFICATION]` markers, `CLARIFY` readiness cells, and the Requirements Feedback entries.
- A valid incomplete outcome (NOT READY, draft plan, requirements-blocked plan) is a legitimate session result. The session check accepts it; the approval check refuses it.

**Two strengths, one module (`validate.py`).** *After a session (lenient):* normal completion, correct feature and stage, scope and git unchanged, the required basic artifacts, a recognizable outcome, readable control records, upstream approval for G2. *Before approval (strict):* READY result; artifacts exist; no unresolved Open Decision, Contract Conflict, `[NEEDS CLARIFICATION]`, `CLARIFY` row, unchecked checklist item or Open blockers; planning feedback answered (G1); G1 approval valid, no OPEN feedback, no undecided human decision, test plan present (G2). The entry checks run again inside `checkpoint-plan`, `checkpoint` and `approve`, so a resumed run cannot skip them (test `test_checkpoint_and_approval_recheck_readiness...`). Unreadable control records fail the session check with a message naming the line to fix, so the agent session can correct them.

**Planning feedback.** The old test (`RF-nn from plan.md` anywhere in the spec) let a mention count as an answer. G1 approval now needs `- RF-nn answered: <answer or where the spec answers it>` inside the spec's *Clarifications* section. Clarify writes it (command text and spec template updated, skills regenerated through the Spec Kit CLI, preset 0.3.1). Plan still closes the RF in `plan.md` after incorporating the answer. Ownership is unchanged.

**Disposition of checks.**

| Was | Now |
|---|---|
| Generic bracketed-prose placeholder detection (blocking) | **Removed.** Replaced by untouched-template detection from the template's own sentinel text (title and sample requirement line, with no readiness result). One placeholder never makes a written spec "unwritten" |
| `$ARGUMENTS` residue | Removed (not a reliable signal once the agent writes the file) |
| Required section lists (G1 9, plan 7, test plan 6), duplicate-section check | **Removed** (agent self-review, reviewer) |
| G1 Record and G2 Record field presence (4 and 4 fields) | **Reduced** to the two machine-read fields: `Readiness result` (must be recognizable, once) and `Open blockers` (optional, must say none to approve) |
| Id definition, duplicate ids, AC-to-FR references, checklist references, readiness rows D01-D15 (present, applicability, cited ids), per-FR acceptance mapping | **Removed** (the checklist and rubric own them) |
| Open Decision status vocabulary | Folded into the blocker rule: anything not ANSWERED or ACCEPTED-DEFERRAL blocks approval and is named |
| Checklist count text, session stamp, transcript counts | Already removed in C5 |
| Verification matrix parsing, TP status vocabulary, `UNEXECUTED_RESULT`, traceability (`UNTRACED`, `UNCOVERED`, unknown references) | **Removed.** Complete traceability and test coverage remain engineering obligations; only the script enforcement went |
| Requirements-traceability mentions | **Advisory** (`TRACEABILITY` warning: requirement ids never mentioned in plan or test plan; skipped for blocked plans). Mention is not proof |
| No `FR-nnn` found, empty checklist, READY claim with blockers (after session), NOT READY with no blocker | **Advisory** warnings, printed by the session check |
| Legacy `Approval:` line | Retained (approval integrity) |
| Readiness result recognizable; duplicate result line | Retained (hard, both strengths) |
| Unchecked items (now any indentation or bullet), open ODs and CONs, markers | Retained, approval only (and used for routing) |
| `CLARIFY` readiness cell | **New**, approval only: one rule instead of parsing the whole readiness table |
| RF entry status readable; BLOCKED needs a readable OPEN RF | Retained (hard): clarification depends on it |
| RF "outcome must be BLOCKED when an RF is open", READY with open items, blocker text | Advisory after the session; blocking at approval |
| Preflight strict G1 validation before planning | **Removed.** The approval tag already hashes the approved files; `approval.verify` stays |
| Scope, hook, sandbox, launcher, timeout, guardian, approval tags, checkpoint commits, revision verification | Unchanged |

**Size.** `validate.py` 362 to 223 lines (about 20 content checks removed). `docs.py` 135 to 154: the bracket detector went, small helpers came (untouched template, answer record, status column, any-indent checkbox).

**Lessons.**
1. Deterministic checks should enforce explicit workflow conditions, not describe good engineering.
2. Agent-written natural-language documents vary in formatting; a parser written against one run's output rejects the next.
3. Detailed Markdown parsing fails both ways: false rejections (a placeholder, an indented bullet) and missed defects (a suffixed id, a mention treated as an answer). Each parser added more surface for both.
4. Valid incomplete work is different from session failure. The first design treated an unfinished artifact as a failed session and stopped the workflow exactly where clarification should begin.
5. Workflow enforcement and engineering assessment have different owners. Moving the assessment to the rubric, the checklist and the reviewer loses nothing the script was reliably checking.

**Incomplete clarification (found in H1).** A clarify session that ended with open decisions failed the workflow at the readiness check, and `resume` repeated only that check. Now, after a clarify (or draft-plan) session, a script checks whether work remains and asks on the terminal: resume in a new session, or pause. Pause fails the session step, so `resume` starts a new session of that stage. The step timeout was raised to 6 hours because several sessions may share one step; each session keeps its own 55-minute limit. **Measured limit:** when the workflow process itself dies (terminal closed, SIGTERM, SIGKILL) the engine leaves the run "running" and refuses `resume`; the agent tree is stopped and files are untouched. The documented recovery is to run the stage again on the existing feature id. Tests cover specify and clarify killed by SIGTERM and SIGKILL, clarify timeout, crash, pause, resume and an unrecognized answer.

**Verification and limits.** The H1 failed-run files and a realistic blocked plan (partial design, one test row, RF-01 open) are regression fixtures. Automated results are in the packet. Human tests H1 to H6 are still to be run; real-agent output may still reveal formats the control-record readers do not accept, which will be reported as a clear message, not a silent pass.

### C6 addendum. Improvement backlog from the human tests (not implemented; maintainer to prioritise)

**IB-1. Behavior-affecting assumptions slip through planning (H3, feature 001, A-005).** The spec assumed "an omitted native cache id means the default cache" (A-005, UNCONFIRMED). In the G1 Clarify session the agent raised a concern about the default cache (a "backward compat" code comment and one search; it said it had not checked other uses), and asked; the maintainer deliberately left the spec unchanged to test planning. Planning then built on the assumption (D-03: omitted id uses the default cache) and recorded only a non-blocking implementer check, TQ-03 ("confirm the default cache is in the registry"). No `RF-nn` asked the product question: the consequence of an omitted id was never traced (the default cache is in fact used as a fallback and initial value: see the correction in `review-packets/M3-G3-MILESTONE/ERRATUM-A005.md`; the earlier claim that it is unused was retracted). Two process gaps, not a script gap:
1. *Approval surface.* G1 approval accepts agent readings and UNCONFIRMED assumptions "as written", but the gate does not show them.
2. *Planning has no rule to challenge them.* A technical-sounding `TQ` can hide a question whose answer changes what a caller observes.

Candidate changes (all in rubric, skills and templates; no new script parsing):
- **Spec and Clarify:** a rubric item for defaults and omitted inputs: for every optional input the spec states what omission means, and the agent checks with a source read that the target is live. A behavior-affecting assumption is either put to the provider as a question or recorded as `UNCONFIRMED` with the reason it is low impact.
- **G1 approval surface:** print the G1 Record's `Awaiting G1 confirmation` line verbatim in the checkpoint gate message (no parsing), so the approver sees the unconfirmed assumptions and agent readings they accept by approving.
- **Planning self-review ("assumption challenge"):** for each UNCONFIRMED assumption and each default or omitted-input behavior the design relies on, verify it against source and record Verified, Challenged or RF. Rule: if the answer changes what a caller observes, it is an `RF-nn` (requirements), not a `TQ` (implementer check). A TQ must not carry behavior-affecting doubt.
- **Plan template:** a short "Assumptions relied on" table (id, status, evidence).
- **Advisory script check only:** warn when spec assumption ids are never mentioned in the plan (same strength as the traceability warning).

**How to evaluate a fix.** Keep this feature's spec as the control and do not add the requirement to it. Freeze the G1-approved state of feature 001 (`spec.md`, checklist, plan, test plan, research, session evidence) as a fixture before the H4 loop changes it. After the skills change, replay the same G1-approved spec into a fresh feature in a scratch clone and run planning. Pass: planning raises an RF about the omitted id (or Clarify records an explicit answer) without being told. Fail: it again builds on A-005.

**Backlog mapping (2026-12-23).** IB-1 = ADLC-02 (evaluation ADLC-03); IB-2 = ADLC-09; IB-3 = ADLC-10; IB-4 = ADLC-14. Other items raised in the human tests: continue/pause and uncapped clarification = ADLC-07; killed-workflow recovery and run/session id display = ADLC-08; stale checks = ADLC-25. Study and platform items (harness configuration, modularity, Spec Kit versus custom, Spec Kit versus LangGraph, browser terminal and chat, enterprise, Cursor and platforms, telemetry, evaluations, retrospectives, independent reviews) = ADLC-11 to ADLC-24. Later additions: ADLC-27 (cross-feature dependencies), ADLC-28 (unknown workflow inputs are ignored), ADLC-29 (workflow-aware skill closing messages). Full list: `docs/BACKLOG.md`.

**IB-2. Feature id shorthand** (roadmap C5 item 6). **IB-3. Duplicate feature requests** (roadmap C5 item 8). **IB-4. `REC` label versus "agent reading"** (roadmap C5 item 7).

## C7. Skills hardening, G3 and the composed pipeline (2026-12-23)

**Status.** Implemented and tested at the levels listed below. PROPOSED until the maintainer reviews it. Scope, in the maintainer's words: complete the Spec Kit adoption pipeline through G3 in one cycle (skill improvements, Tasks, Analyze, G3, automatic feedback routing, automated workflow regression tests); detailed engineering-quality evaluation is later work. Backlog: ADLC-02, ADLC-04, ADLC-06 (G3 part), ADLC-07, ADLC-08, ADLC-14, ADLC-25, ADLC-29, ADLC-30 in `docs/BACKLOG.md`. Not done, by decision: Implement, Converge, G4, G5, a Spec Kit upgrade, Cursor, harness redesign.

### 1. The A-005 account, corrected
The earlier account (C6 addendum IB-1, review packets, the fixture README) said the default cache is "an unused legacy leftover" and that planning failed to notice. Re-reading the transcripts and the source @ 016754f shows: the maintainer asked in Clarify what the default cache was; the agent then investigated, found a "backward compat" comment and one search with no hit, **and said it had not checked other uses**. The claim was never verified, and the source contradicts it: `CollectionSubContainer.tsx:104` uses `nativeMod.layoutCacheId` when no id is passed, JS layouts initialise `_cache = nativeMod.layoutCache`, and `layoutCacheById` falls back to the default for an unknown id. The accurate finding: planning built on the UNCONFIRMED assumption A-005 (D-03) without tracing which code actually uses an omitted or default value, and recorded only an implementer check (TQ-03). It did not ask the consequential question. The control fixture is unchanged (sha256 verified); the erratum is `review-packets/M3-G3-MILESTONE/ERRATUM-A005.md`. The corrected pass criterion for improved skills is in ADLC-03.

### 2. Skill and rubric changes (addressing the class of failure, not LayoutCache)
Edited sources: `docs/adlc/requirements-readiness.md`, presets `riff-requirements` and `riff-design` (0.4.0), new preset `riff-delivery` (0.1.0), the overrides for the spec, plan, test-plan, research and tasks templates, new `analysis-template.md`. Effective skills were regenerated through the Spec Kit CLI (remove, add, `integration upgrade` for both integrations, `integration use`) and **inspected**: no unreplaced placeholder, the Riff rules precede and override the upstream text, Claude and Cursor bodies identical, 0 manifest hash mismatches.
- **Specify and Clarify.** A *requirements gap sweep* (resource and instance identity; selection and lookup; optional, omitted, default and invalid inputs; empty and duplicate states; initialization, ownership, lifecycle; concurrency and operating conditions; existing behavior and compatibility; failure behavior and observable acceptance). Four things kept visibly apart: intended behavior (`PROVIDER`), approved contracts (`APPROVED`), source-grounded facts (`SRC`, `TEST`, `DOC`), recommendations and assumptions (`REC`, `ASSUMED`). No behavior is invented from a name, a declaration, a comment or a legacy mechanism. A behavior-affecting assumption is not parked as UNCONFIRMED: it is asked or an Open Decision. Clarify is an independent critical reviewer that follows source references as far as the requirements question needs (the old "one targeted span" limit is gone), persists findings and accepted answers in the spec and checklist, and lists UNCONFIRMED assumptions and relied-on recommendations in the G1 Record line that the G1 gate now prints. An empty checklist blocks G1 approval (strict validation) but remains a valid draft. Use only rubric labels ("agent reading" is not a label).
- **Plan.** Trace the actual execution path (entry points, callers, data flow, instance creation, selection, registration, population, consumers, ownership, lifecycle, threading, boundaries, build conditions, existing tests). Existence is not use: investigate legacy or apparently unused paths when they matter, including indirect callers, generated bindings, dynamic dispatch and conditional compilation. Assumptions are listed (new plan section) and challenged; findings are classified once: requirements feedback (`RF`, back to G1), incomplete investigation (DRAFT), reserved decision (Human Decision), design choice (recommend one concrete solution), routine local choice (executor). No material question is deferred to implementation as "non-blocking". The design must be execution-ready (files, symbols, interfaces, failure behavior, state, ownership, concurrency, integration, sequencing). The test plan has to challenge the design: it names the test that would detect correct logic on the wrong path or instance, wrong selection or default, contract failure, state, lifecycle and concurrency failure, regression; each row has an oracle, setup, layer, environment, automation and command. Self-review checks the execution path, assumptions, readiness and verification adequacy, not only document completeness.
- **Tasks and Analyze (new).** See sections 3 and 4.
- **Closing messages.** Every governed skill tells the user to type `/exit` and what follows; none tells them to launch the next skill.

### 3. G3 model
- **Artifacts and ownership.** `tasks` writes only `tasks.md`; `analyze` writes only `analysis.md`; the policy matrix, the hook, the sandbox deny list and the post-session scope check cover both. `tasks.md` carries *Upstream Feedback* (`TF-nn`) and a *Tasks Record*; `analysis.md` carries *Findings* (`AF-nn`, severity MATERIAL or ADVISORY, responsible stage) and an *Analysis Record*. Gate `g3` requires `g2`; its artifacts and watch set are `tasks.md` and `analysis.md`; the approval tag, checkpoint commit, supersession cascade and chain verification are the existing mechanism, made generic over the gate list in `policy.json`.
- **Feedback.** One shape for RF (Plan), TF (Tasks) and AF (Analyze): `Status`, `Responsible stage`. The raiser closes its own entry on re-entry. Requirements-stage entries need `- <id> answered: ...` in the spec's Clarifications before G1 approval. Design-stage entries count as addressed once the plan stage ran after the raiser's session (script-written timestamps), so the loop cannot ask forever.
- **Stale protection.** After a Tasks or Analyze session a script writes `.git/riff/records/<feature>/<stage>.json` (git blob ids of every artifact examined; for Analyze also the hash of `analysis.md`). The agent cannot write it (sandbox deny on `.git/riff`). The G3 entry checks, the checkpoint and the approval re-check it, so an analysis can never approve changed artifacts, and a hand-edited `analysis.md` is stale. The same record lets Plan and Tasks skip a session whose inputs did not change.
- **Deterministic checks added** (all workflow conditions, no content parsing): readable outcome and feedback records, BLOCKED needs a readable OPEN entry, at least one `- [ ] Tnnn` task item at approval, no open TF, no open MATERIAL AF, upstream approval chain valid, records current. Advisory findings are listed at the checkpoint gate.

### 4. Routing (Spec Kit 1.4.5 capabilities, measured)
`test_routing_native.py` (3 tests, seconds) records what the installed engine does: `do-while` with a condition on an output of a step inside the loop; `max_iterations` ends the loop silently; `switch` on an output selects a nested `workflow` step; the nested workflow's declared outputs are readable by later steps; a failure inside a nested workflow fails the run and `resume` repeats only the failed step and then continues the loop. **Decision:** native composition, no separate coordinator. `riff-sdd` creates the feature once, then loops over a dispatcher step (`riff next`) that reads approvals, open feedback and stage records and names the next gate workflow (`riff-g1`, `riff-g2`, `riff-g3`), with a continue-or-pause gate before any backward hop, and a final check (`done-check`) because the loop cap ends it silently. The gate workflows stay independently usable. An engineering outcome that is not an approval (blocked, draft) ends a gate workflow as `completed` with an `outcome` output and a printed next command; failures are reserved for tooling and safety problems, rejections and pauses. Rules: earliest affected stage first (requirements, then design and verification, then tasks); valid work and approvals are reused (a stage whose inputs did not change is not run again; superseding asks first); the same dispatch twice in one run with no change in artifacts or open feedback stops the loop; the iteration limit is 40.

### 5. Verification, by level (they establish different things)
| Level | What it establishes | Result |
|---|---|---|
| Deterministic validation and unit checks | workflow conditions, policy matrix, validators, records, approval chain, routing and dispatcher decisions | 124 tests pass (validators, policy and hook, approval, G3 governance, dispatcher, routing capability), about 90 s |
| Workflow integration with a simulated agent (real engine, launcher, hook, validators, approval scripts, git; scripted human input) | transitions, guardrails, recovery, loops, standalone and composed | 77 tests pass: 45 in the earlier G1/G2 suite (updated for outcome semantics) and 32 new for `riff-g3` and the composed `riff-sdd` (success, blocked and draft outcomes, every feedback route, repeated loops, rejection, pause, timeout, crash, kill, stale analysis, unauthorized writes and git changes, existing-feature re-entry) |
| Mutation checks (19 safeguards removed one at a time in a copy) | the tests protect the safeguards | 23 mutations, all caught (the last two were repaired and re-run individually after the full 23-run reported them; see the packet log) |
| Actual runtime, automated (real Claude, headless, generated production settings) | the generated permissions are enforced for plan, tasks and analyze | all checks passed for `plan`, `tasks` and `analyze` (`live_guard.py`, run again after the final changes) |
| Actual runtime, interactive | launch, terminal, gates, termination with real Claude | **pending maintainer** (R1 to R4, `docs/adlc/workflows.md`) |
| Engineering quality evaluation | whether real specifications, plans, tasks and analyses are good | **pending** (ADLC-03); nothing above establishes it |

### 6. Defects found by the milestone's own testing
(1) `revise=true` on `riff-g3` suppressed Analyze because the post-Tasks routing step saw the same flag: fixed (that step ignores it). (2) A mutation (removing the unanswered-feedback check from the G1 gate) was **not caught**: the only test reached the pause path before the gate; a direct deterministic test now covers each of RF, TF and AF. (3) Old tests assumed a blocked plan fails the run and that `riff-sdd` stops at G2; they were rewritten for outcomes and the extended composition. (4) A test used the wrong number of scripted answers and hung until the harness timeout: tests that script gates count prompts explicitly.

### 6a. Independent review of the aggregate diff (fresh-context agent, read-only)
It found eight items. **Fixed, with tests:** an answered requirements-feedback entry left OPEN (or its id reused) would never be asked again, so a plan, task or analysis session that leaves an answered entry OPEN is now rejected with the fix named, and the skills say to close it as superseded and raise a new id; the sample `RF-01` in the plan template was a live OPEN entry (now commented out, and bracketed titles are ignored); a stage record could be written from files a developer changed after the session (on `resume`), so it is now refused unless every examined file still matches the session-end snapshot; READY written next to an OPEN entry fell through to a hard failure instead of routing, so routing now follows the open entries, not the outcome line; the feedback text is computed once per launch so a second session of the same run is handed the same findings; the composed workflow's preflight now checks all five skills; documentation and workflow descriptions that still said "G1 and G2". **Documented, not fixed:** the analysis record covers the feature's artifacts plus `constraints.md` and the constitution but not product source or the KB (a limit now stated in ADLC.md and `workflows.md`); G2's plan record is checked when routing, not again at checkpoint; a standalone re-run of a stage that is still blocked spends a session to reproduce the same blocked result (the composed workflow does not do this).

### 7. Limits and not verified
Interactive real-Claude runs of Tasks and Analyze and the feedback loop with a real agent (R1 to R4); everything about engineering quality; Linux, Windows, Cursor; other models and Claude Code versions; the 40-iteration cap and the loop on very large features were not measured; Spec Kit still cannot resume a run left `running`; the cross-feature dependency gap (ADLC-27) is unchanged; plain-session use of the skills stays ungoverned. The stub agent proves workflow mechanics, never what a real agent writes: a real agent may produce an outcome line or record in a form the readers reject, which the workflow reports with the line to fix.

### 8. Lessons
Design the shared record shape once (RF, TF, AF) and every stage, validator and router reuses it. Make "who closes an entry" explicit or loops never end. A script, not the agent, must write anything that proves what was examined. A test that only reaches a safeguard through an earlier safeguard does not protect it: mutate it. Native composition was enough once measured; a coordinator would have duplicated the engine.

## C8. Development checkpoint (2026-12-25)

**This is a development checkpoint to move work between machines. It is not acceptance of the architecture, of the proposed engineering policies, or of production readiness.** Everything under `docs/adlc/`, the presets, the harness and the constitution stays **proposed, pending maintainer review**. No approval tags are part of this commit. Branch `chore/speckit-adoption`, base `dcb47c8`; M1, M2 and M3 work is included.

### Status by capability
| Capability | Implemented | Verified how | Not verified |
|---|---|---|---|
| G1, G2, G3 workflows (`riff-g1`, `riff-g2`, `riff-g3`), shared `riff-approval`, approval tags, supersession cascade g1 to g3 | yes | simulated-agent integration tests; real-Claude headless guard for plan, tasks, analyze; maintainer-run interactive tests H1 to H6 (G1/G2, earlier build) | Interactive G3 happy path; G1 re-approval and the cascade with real Claude after feedback |
| Composed `riff-sdd` with feedback loops (earliest stage, confirmation before a backward hop, continue/pause, no-progress stop) | yes | simulated-agent tests, native-engine routing test | Real Claude: Tasks blocked, back to G2/Plan, Analyze blocked, back to G1/Clarify ran as designed (maintainer-reported, 2026-12-24, scratch repo); the run was **not** observed to completion |
| Skills, rubric and templates (class-of-failure rules) | yes; skills regenerated by the Spec Kit CLI, manifests 0 mismatches | read by the author and one fresh-context model review | Engineering quality of the artifacts they produce (ADLC-03 pending) |
| Automated suite | `python3 .specify/riff/tests/run_all.py`: 202 tests (201 at the last full run, 690 s, 0 failures; one regression test added since, run in `test_validate.G1`) | `--quick`: deterministic part only | Full suite was not re-run for the checkpoint; mutation check last run before the two later fixes and the new test |
| Mutation check | 23 safeguards | all caught (two re-run individually) | The new `WITHDRAWN` test was not mutation-checked |

### Interactive tests, by who ran them
- **Maintainer-reported, real Claude, scratch repository `001-mini-count` (2026-12-24):** R1 (`riff-g3`): Tasks wrote a blocked task list with TF-01 and TF-02, the workflow ended `completed` with a next command (pass). `riff-sdd`: routed back to G2, Plan answered both entries; Analyze ran and reported four MATERIAL findings; the dispatcher asked `continue`/`pause` and went to G1 Clarify (pass). The Clarify session then **looped**: the agent set OD-001 to `WITHDRAWN`, the validator rejected it and the retry was not told why. Fixed in this checkpoint (validator accepts `WITHDRAWN` and `SUPERSEDED`; retry prompts carry the script's reasons). **The re-run after the fix has not been reported.**
- **Pending (maintainer):** R1 to R4 on a fixture with real source files (R3 killed run, R4 pause and continue); interactive Cursor; Linux and Windows.
- **Earlier, maintainer-reported:** H1 to H6 (G1, G2, pause, rejection, denial, idempotency) on the pre-M3 build.

### Known defects and limitations
- The scratch runtime-check fixture has no product source, so agents correctly report "blocked"; it tests mechanics only. Its plan cites `cache.cpp`, which does not exist.
- The closing line "The next stage starts automatically" is printed even when the stage ends blocked.
- A standalone re-run of a blocked stage spends an agent session to reproduce the blocked result; the composed workflow does not.
- The analysis record covers the feature artifacts, `constraints.md` and the constitution, not product source or the KB.
- Plain Claude sessions are ungoverned (no sandbox, no gates). A killed run cannot be `resume`d (Spec Kit limit): re-run with `--input feature=<id>`. Unknown `--input` names are ignored (ADLC-28). Cross-feature dependencies are not tracked (ADLC-27).
- Claude Code and macOS only. Spec Kit stays 1.4.5.

### Open architectural discussion (ADLC-32)
Validation is regular-expression based over Markdown, so wording changes in skills or templates can break validators. Whether to keep Markdown with a versioned grammar and one parser, add a machine-readable sidecar, or generate Markdown from structured data is **undecided**. Nothing of the structured-artifact architecture is implemented. The minimal web demonstration (ADLC-20) is the intended next milestone **subject to that decision**.

### A-005
The earlier account of the default cache as "an unused legacy leftover" was wrong; see `evidence/m3-g3-milestone/ERRATUM-A005.md`. Whether all Riff instances share one default cache object is not established.

### Evidence kept outside the repository (not lost, but not portable)
Copy these by hand if you need them on the other machine: the frozen A-005 control fixture's transcripts, session evidence and tooling snapshot (`../ue6549/a005-control-fixture/`, sha256 manifest inside; they contain local paths and conversations, so they are **not** committed); the older review packets `review-packets/M2-*` and the full `M3-G3-MILESTONE` patch and source copy (the committed `evidence/` keeps only the sanitized reports and logs); the scratch repositories `riff-runtime-check` and `riff-final-trial`. `/tmp/rc-test1` holds a copy of a local Claude settings file and should be deleted by its owner. Excluded from the commit and ignored: `.claude/settings.local.json`, `__pycache__`, `.specify/.workflow-install.lock`, `.specify/workflows/runs/`, build outputs and `node_modules`.

### Resume on another machine
See `workflows.md`, "Setting up a new machine".

## D. Testing and improvements

**Interactively tested (maintainer, real slash commands):**
- Claude Code: `/speckit-specify` and `/speckit-clarify` tested interactively, on earlier versions of the skills; these produced the closure-pass corrections (checklist wording, deferral semantics, authority labels, stale manifest hashes).
- Cursor: `/speckit-specify` and `/speckit-clarify` tested interactively, on earlier versions of the skills. The `scrollToIndex` clarification reached 18/27 checklist checks with G1 `PENDING`. Observed good behavior: explained an unfamiliar term with examples, asked a prerequisite question before the original decision, inspected the relevant JavaScript source, detected contradictory provider answers, withdrew an earlier exception when the requirement changed. Observed problems that led to the final corrections: weak rationale accepted, resolved conflicts still described as active, an obligation recorded as a conflict, inconsistent "inspected / not inspected" evidence, duplicate requirements.

**Tested only by supplementary agent execution** (headless agent following the effective `SKILL.md` in a disposable workspace; script outputs supplied by the harness; mock provider answers; not the slash-command entry point):
- Atomic checklist and proportionality; checklist synchronization after clarify and stale-reference recovery; approved vs proposed rule conflicts; KB-first behavior; targeted source inspection (verified in 2 of 6 attempts, the others honestly marked unverified); gate integrity (no agent-written approval in any run).
- The five late corrections: rationale evaluation, conflict withdrawal, obligation vs contradiction (including re-testing after each answer), evidence consistency, duplicate merging; and the final two: removed requirement IDs rejected by the checker, and valid scope narrowing vs a material unresolved risk.

**Not verified:** the final corrected skills have **not** been retested through the actual interactive entry points in either agent. **Accepted limitation (maintainer decision, M1 closed):** that final interactive regression is deferred to M2 or later and will use a real engineering requirement; it has not passed and must not be reported as passed. Also unverified: upstream scripts and hooks in headless runs; the `plan` and later skills and the Riff plan/test-plan overrides; behavior across other models or many sessions.

**Lasting findings from the supplementary evaluations:**
- Questions must be understandable cold: plain language, context, trade-offs, a description next to every ID.
- Detect contradictory answers before saving, and show both statements.
- Judge rationales ("because I want to test it" is a motivation, not a justification for production API behavior); ask one follow-up for a need, a risk or a narrower form.
- Separate actual conflicts from hypothetical ones, and contradictions from obligations; re-test after each answer; keep withdrawn conflicts as history without calling the current requirement a violation.
- Detect duplicate requirements across the whole list, not only the edited ones; keep one ID, log the merge.
- Keep evidence consistent: one claim cannot be both inspected and not checked.
- Distinguish legitimate blockers from unnecessary ones: an ordinary exclusion is a decision; a named risk is a blocker.
- **Deterministic validation catches mechanical drift** (undefined, superseded or removed IDs; counts; readiness vs open items; approval never written). **It cannot judge meaning.** Advisory heuristics (duplicate wording, bare-preference rationale, obligation-as-conflict) produce false positives and are warnings only.

## E. Known limitations

- LLM reasoning quality varies by model and run; a passing run shows the instructions *can* produce the behavior, not that they always do.
- Skills cannot anticipate every edge case; unexpected cases need a human.
- Deterministic validation does not replace semantic evaluation; heuristics can be wrong in both directions.
- Humans remain responsible for final engineering judgment, including every gate.
- The stage-gate enforcement system is incomplete: `speckit-plan` checks G1 by agent instruction (Step 0 of preset `riff-design`), not by a deterministic script, so it is bypassable and model-dependent. Later gates are unenforced.
- Skill-evaluation infrastructure (regression suites, model comparison, versioned skills) does not exist in the repository.
- Generated skills and manifests need the regeneration procedure in B; a preset edit leaves stale hashes until it is run.
- The doc-derived claims in Part III were not all re-verified; the installed behavior above supersedes them.
- The final skill text has had no interactive regression (deferred to M2 or later, with a real requirement; see D).
- Statuses are unchanged by this work: constitution unratified, every `CS-*` rule proposed, `constraints.md` proposed, no G1 approved.

## F. Next milestones

- **M2 - design and verification planning.** First, run the deferred interactive regression of the final `specify` and `clarify` skills in Claude Code and Cursor on a real engineering requirement, and record the result here. Then: *(done in C4: deterministic G1 verification before planning)* source-grounded technical investigation; design (`plan.md`) and the verification plan (`test-plan.md`); task generation (`tasks.md`), with the Riff plan, test-plan and tasks overrides exercised and corrected.
- **Subsequent stages:** analysis and G3 authorization, implementation in small batches, validation and independent review (G4), delivery (G5); the YAML workflow only after the manual sequence is proven.
- **Cross-cutting:** versioned skills and a changelog; regression evaluations promoted from the M1 scenarios (the first candidates are the conflict, rationale, exclusion and duplicate cases); observability of workflow runs; comparison across models; continuous improvement from real use; deciding whether an evaluation harness belongs in the repository.

---

# Part II: Lessons Learned — Agentifying an Existing Repository

Add new bullets under the matching milestone heading; keep them reusable (no incidental troubleshooting).

## Foundation: knowledge and instructions (Stage 1)
- Separate observed implementation facts from approved architecture contracts; label each claim FACT, CONTRACT, CONVENTION, OPEN or RISK, and record drift instead of silently resolving it.
- Treat evidence and authority as two axes. "Where did this come from" (source, comment, test, provider) is not "has anyone approved it".
- Give every rule, fact or decision one canonical home and link to it. A constitution or entry file that copies the KB will drift.
- Keep the agent entry point small and vendor-neutral; make each tool adapter a pointer, not a second copy.
- Load knowledge progressively (entry file, then the index, then the entry the task needs). Whole-repo loading degrades answers and hides the relevant rule.
- A direction is not an approval, and a document's existence is not its approval. Keep states (proposed, direction, approved) visible wherever a rule is cited.
- Doc comments and KB entries go stale; code is the evidence for current behavior. Record stale comments as findings rather than fixing them inside unrelated work.

## Framework adoption (Spec Kit)
- Research is not installation: verify claims against the installed version and the real generated files. Several doc-derived expectations did not hold.
- Customize through the framework's supported extension points (presets that wrap, template overrides), never by editing generated files or forking upstream commands. Keep the rules themselves in framework-neutral documents.
- Generated output and its bookkeeping (manifests, hashes) need a documented regeneration procedure and a read-only verification; one "obvious" command (upgrade) silently dropped the customization.
- Snapshot before any regeneration, verify byte-identity afterwards, and never hand-edit hashes or bypass the tool.
- Keep the agent runtime's own permission policy intact; design tests that work within it and say plainly what could not run.

## Requirements engineering (M1)
- Build requirements from the KB first; reading source is a deliberate, triggered step with a stated reason, and deeper investigation is planning work.
- Never let the agent invent numbers, defaults or approvers. A known gap is an Open Decision; recording a gap does not resolve it, and a checklist item passes only when the spec satisfies the condition.
- Keep gate checklists short and atomic, one condition per item; keep the reasoning in the spec, so the two cannot disagree. Compute counts from the file.
- Humans approve gates. The agent may recommend, record decisions and report blockers, and must never write an approval.
- Ask like a colleague, not a form: plain words, context, neutral options with trade-offs, a human-readable description next to every ID, and a recommendation only when evidence supports it.
- Check every answer against earlier answers and existing rules before saving; surface contradictions instead of choosing a side.
- Evaluate rationales. A bare preference is recorded as stated but is not a justification for production behavior.
- Distinguish a contradiction (cannot satisfy both) from an obligation (extra work). Give conflicts a lifecycle (open, decided, confirmed by a human, withdrawn) and keep withdrawn ones as history.
- An ordinary explicit scope exclusion is a decision, not a blocker; a stated risk, an approved contract or a dependency on the excluded behavior makes it one.
- State each requirement once; scope each evidence claim to what was actually read.
- Use deterministic checks for mechanical consistency (IDs, statuses, counts, readiness vs open items). Leave meaning to review; keep heuristic checks advisory.
- Test skills by running them on scenarios, expect to find defects (the first run of several regression cases failed), fix the rule, and re-run. One passing run is not a guarantee.
- Label every test honestly (static, supplementary, real entry point) and say what remains unverified. Real-entry-point acceptance by a human is the closing step.
- Separate policy from enforcement in the documents. Say what is required, and separately what is mechanically enforced today.
- Keep temporary review evidence outside the repository; promote only durable conclusions to the KB, standards, ADRs or this record.

## M2 and later
- **Read the installed script before designing re-entry.** Spec Kit 1.4.5 `setup-plan.sh` was already non-destructive for `plan.md`; the real overwrite risk was in the upstream `specify` skill (it writes `spec.md` unconditionally when `SPECIFY_FEATURE_DIRECTORY` names an existing feature). Check each command's write path, not only the one you expect.
- **A wrapper can change what upstream scripts do not.** Upstream `plan` always produced `quickstart.md`, `research.md` and `data-model.md`; suppressing them was safe only after checking that scripts and later commands test for existence and never require them.
- **Give each gate one readable state line and keep copies out of other files.** Copying the approval line into another record created a second `Approval` list item; copy the value, not the line.
- **Separate "agent decides" from "agent records".** Recording an explicit human approval from the conversation removes a manual step without letting the agent grant approval. Test both the refusal cases (vague praise, spec not READY) and the success case.
- **Headless runs have limits.** Under the managed permission policy, `claude -p` cannot run repository scripts. Real slash-command runs still exercise the skill text; script-dependent flows need an interactive or agent-executed run, labelled as such.
- **Hooks are advice; workflow steps are enforcement.** Extension hooks are run by the agent and can be skipped or reordered; deterministic checks, gates and approvals belong in native workflow shell and gate steps (see C3). Re-test hook behaviour interactively, not headless.
- **Test the tests.** Remove each safeguard once and confirm the matching test fails; a first full green run proved nothing until we did. Several design errors (a G1/G2 deadlock on open feedback, an upstream approval that was not re-verified) surfaced only in workflow-level tests.
- **Make completion evidence run-specific.** An exit code, an unchanged file or an older valid artifact does not show a session finished; a token the agent writes last, bound to this launch, does.
- **Say which recovery command does what.** In Spec Kit 1.4.5 `resume` re-runs only the failed step, so a failed post-check needs different advice from a failed session.
- **Never trust an agent step's exit code.** `claude -p` reports success after a permission denial; follow it with a deterministic check.

---

# Part III: Original adoption spike (historical, 2026-11-26)

> **Historical record.** Written before installation from current official Spec Kit documentation and prior reviews. It is **not** the operational source of Spec Kit configuration; Part I and `.specify/` are. Differences found after installation: the project uses a **preset with wrapped commands** (not only project-local overrides); `specify init --here --force` was **not** used (the preset and integrations were added without it); the generated requirements checklist is replaced by a short atomic list; this record does not claim that the B1.16 or B1.15 pilots named in the spike were completed; the `strategy: wrap` mechanism and the manifest behavior described in Part I were learned only by installing. The spike did not execute any installation, initialization, command run or integration test on the developer's repository at the time.

### Verdict

**Adopt GitHub Spec Kit** as Riff's IDE-native SDD process. **Do not build** a separate requirement-refinement engine, autonomous agent orchestration runtime, investigation launcher or defensive shell parser. Use Claude Code/Cursor and the existing source-grounded KB. The [frozen Riff ADLC](ADLC.md) defines the shared workflow; the [requirements rubric](requirements-readiness.md) defines its first quality gate.

### What Spec Kit actually supplies

- Installed CLI and agent integrations (skills or slash commands for Claude, Cursor, Copilot and others).
- Constitution and templates for specification, design plan, checklist, executable tasks; `clarify`, `analyze`, `implement`, `converge`.
- Project-local template overrides, reusable presets, extensions, and YAML workflows with human review gates and resume state.
- Task generation *inside a feature/codebase*: exact files, story-based phases, dependencies, parallel markers, independently testable work. Across services works when a feature plan spans them; not an automatic organization-wide team scheduler.
- **Not guaranteed:** complete mobile/web requirements, project-aware architectural evidence, mandatory test planning, independent code review, actual working CI, or risk-free deployment. Riff must define these via constitution, templates and gates.

### Minimal Riff customization

| Priority | Mechanism | Riff addition | Why |
|---|---|---|---|
| Required | `.specify/memory/constitution.md` | Reference `AGENTS.md`, approved requirements/constraints, KB, source-vs-intent distinctions; human approval and truthful verification | Ensures every phase uses existing authority without duplicating KB |
| Required | **Project-local spec/checklist template override** | Include applicability/defer/exclude assessment, mobile/web readiness rubric, diagnostics, lifecycle, compatibility, error/thread constraints | Default generic specs do not establish our completeness standard |
| Required | **Project-local plan template override** | Trace KB/source, alternatives, ownership/thread-affinity, assertion strategy, failure/exception taxonomy, telemetry/logging overhead/privacy, explicit architecture review | Forces implementation safety decisions into the plan |
| Required | **Supporting `test-plan.md` template/reference** | Requirements×UT/IT/contract/manual/UAT/E2E/device/perf matrix, test oracle, first-milestone coverage and deferred owner | Default Spec Kit tasks only add test tasks when requested; Riff requires verification work |
| Required | **Tasks template or preset adjustment** | Each task maps to requirements and a test, bounded files and outcome, dependency, done/check | Drives atomic tasks and prevents vague implementation directives |
| Required | Human gates in fixed ADLC | G1 requirements, G2 design/test plan, G3 analysis/tasks and authorization, G4 independent review, G5 delivery | Default bundled workflow has spec/plan review gates, but not necessarily all Riff gates |
| Later | Spec Kit YAML workflow/overlay | Automate the same fixed sequence, persistent checkpoints and gate pauses | Level 2 autonomy; first confirm command/config behavior in project |
| Not now | New skill, extension, custom CLI, guards | None unless an actual gap is demonstrated | Avoid rebuilding vendor capabilities |

**Choice of customization type:** start with **project-local overrides** in `.specify/templates/overrides/` and a short Riff-specific supplemental file, not a publishable preset yet. When the configuration has stabilized and should serve other codebases, package it as a preset with `prepend`, `append` or `wrap` rather than forking upstream commands. Verify resolution against the pinned installed version with `specify preset resolve` where applicable.

### Safe adoption procedure (not performed here)

1. Merge Stage 1 through the approved Git process; create a clean, dedicated Spec Kit adoption branch from the integration branch. Verify stashes and unrelated files untouched.
2. Pin the current Specify CLI release, check integration compatibility. Example official installation: `uv tool install specify-cli`; run `specify --version`.
3. On the dedicated branch, initialize in place following the **existing-project** guide. Official form: `specify init --here --force --integration claude`. The `--force` option may overwrite files at conflicting managed paths: **review the diff carefully**, especially `.claude/`, `CLAUDE.md`, root `AGENTS.md` and `.cursor/`.
4. Add Cursor through the supported integration mechanism after inspecting installed integration state (e.g., `specify integration install cursor-agent`); do not assume the same command/skill path in every IDE.
5. Build constitution from *references* to existing project authority. Do not copy the KB or propose approval for still-PROPOSED `CS-*` rules.
6. Use project-local template overrides for Riff's requirements, plan, test strategy and task granularity. Check they are actually resolved by the installed commands; don't merely create unused Markdown files.
7. **Pilot B1.16 through specify → clarify → checklist → G1**, because it has genuinely open design decisions. Assess how the agent questions the requirement provider. Do not authorize product code changes.
8. If that passes, run **B1.15** as a bounded end-to-end workflow candidate after its requirements/design/test plan are approved. The first milestone is UT + IT + manual verification, with comprehensive future coverage mapped.
9. Compare a fresh Claude and fresh Cursor session: automatic skill discovery, resolved template content, answers, artifact shape, consent gates and repository diff. Only then introduce a YAML workflow for automated orchestration.

### Fixed ADLC mapping (summary)

`specify → clarify → generated requirements-quality checklist → G1 → plan + test-plan → G2 → tasks → analyze → G3 → implement → converge + verification + independent review → G4 → PR/merge/release → G5`

This is one workflow for all Riff tasks. Small tasks have short artifacts; they do not skip phases. Source/KB investigation lives inside specify/clarify/plan as needed; a separate `riff-investigate` skill can be added only if pilots show it improves evidence quality.

### Important compatibility and risk checks

- **Constitution authority:** existing accepted decisions and constraints vs proposed `CS-*` wording; keep them separate.
- **Artifact ownership:** project-level canonical backlog `docs/BACKLOG.md` remains source of truth; feature-local `tasks.md` is not the backlog.
- **Tool collision:** Spec Kit may install generated command/skill files. Never overwrite user-written adapters without reviewing the exact installation diff.
- **Test generation:** upstream task command says tests are optional unless requested; customize so Riff requires appropriate test tasks and the comprehensive test matrix.
- **Workflow semantics:** bundled `speckit` YAML workflow contains review gates after spec and plan, but additional G3/G4/G5 gates need configuration; workflow gates are not OS security sandboxes.
- **Current Riff platform:** iOS only; Android/Web checklist rows can be N/A in the initial Riff pilot, while retaining the shared rubric for later adoption.
- **Not proved in this spike:** generated files in your local version, installed command behavior, discovery/compatibility in Cursor and Claude, model quality/latency, or safety of eventual automated merging.

### Next practical deliverable

One small reviewed PR on an adoption branch adding Spec Kit integration, constitution references, and the Riff template overrides. Then run the B1.16 requirements-conversation pilot **without code modifications**. Record question quality, missing dimensions, user corrections and checklist pass/fail; tune templates only where failure evidence justifies it.

### Official references

- Existing-project guide: https://github.github.com/spec-kit/how-to/existing-projects.html
- Agentic SDD commands: https://github.github.com/spec-kit/reference/agentic-sdd.html
- Core tasks implementation: https://github.com/github/spec-kit/blob/main/templates/commands/tasks.md
- Customization guide: https://github.github.com/spec-kit/how-to/customization.html
- Template resolution and presets: https://github.github.com/spec-kit/presets/overview.html
- Workflows and human gates: https://github.github.com/spec-kit/workflows/overview.html
- Spec-of-specs guidance: https://github.github.com/spec-kit/how-to/spec-of-specs.html
- Integration catalog: https://github.github.com/spec-kit/integrations/index.html
