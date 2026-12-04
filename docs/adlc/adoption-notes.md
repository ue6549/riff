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
| [`requirements-readiness.md`](requirements-readiness.md) | How requirements are drafted, clarified and judged for G1: 15 dimensions, evidence labels and authority, questioning, atomic checklist, conflicts | Product requirements; architecture facts | Proposed (v0.3) |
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
| Spec Kit CLI | **1.4.5** (`specify`, installed with `uv tool`). Initialized in place on branch `chore/speckit-adoption`. |
| Integrations | `claude` (default) and `cursor-agent`; state in `.specify/integration.json`. |
| Generated skills | `.claude/skills/speckit-*/SKILL.md` and `.cursor/skills/speckit-*/SKILL.md` (analyze, checklist, clarify, constitution, converge, implement, plan, specify, tasks). **Generated; never hand-edited.** Claude and Cursor bodies are identical; only front matter differs. |
| Integration manifests | `.specify/integrations/{claude,cursor-agent,speckit}.manifest.json` record file hashes. They go stale after preset changes; see "Regenerating" below. |
| Preset | `riff-requirements` v0.1.0, priority 5. **Source:** `.specify/preset-src/riff-requirements/` (edit here). **Installed copy:** `.specify/presets/riff-requirements/` (output of `specify preset add --dev`; `.composed/` holds the resolved wrapper). |
| Wrapped (customized) commands | `speckit.specify` and `speckit.clarify`, both `strategy: wrap`: the upstream 1.4.5 procedure is embedded unchanged at `{CORE_TEMPLATE}`; Riff rules precede and follow it and say which upstream instructions they supersede. The wrapper `description:` must match upstream, because a wrapper description replaces the skill description. |
| Unchanged upstream commands | `plan`, `tasks`, `analyze`, `implement`, `converge`, `constitution`, and the standalone `checklist` (which runs after planning). Their Riff template overrides exist but were not exercised in M1. |
| Template overrides | `.specify/templates/overrides/{spec,checklist,plan,test-plan,tasks}-template.md`. M1 changed `spec-template.md` (Contract Conflicts, Planning notes, G1 Record, Accepted Risks) and added a note to `checklist-template.md` saying it is the post-plan checklist, not the G1 requirements checklist. |
| Shared rubric | `docs/adlc/requirements-readiness.md` is the single home of requirements behavior. Wrappers tell the agent to read it; they do not copy it. |
| Constitution | `.specify/memory/constitution.md` (links to authority; proposed). |
| Scripts | `.specify/scripts/bash/`: `check-prerequisites.sh` (resolve the active feature directory), `resolve-template.sh` (template priority resolution), `create-new-feature.sh` (numbering, branch/dir names), `setup-plan.sh`, `setup-tasks.sh`, `common.sh`, `markdown_sections.py`. Upstream, unmodified. |
| Workflow YAML | `.specify/workflows/speckit/workflow.yml` is the upstream bundled workflow. **Not used or customized in M1.** No hooks or extensions are installed. |
| Generated artifacts | `specs/NNN-<slug>/spec.md` (Problem, Clarifications, Current Behavior as evidence, Scope, scenarios, FR/NFR/AC, Readiness table for 15 dimensions, Contract Conflicts, Open Decisions, Planning notes, Deferrals, Success Criteria, Assumptions, G1 Record) and `checklists/requirements.md` (short atomic yes/no checks plus summary). `.specify/feature.json` points at the active feature. |

**Regenerating after a preset change** (verified procedure; use the supported CLI only): `specify preset remove riff-requirements`; `specify preset add --dev .specify/preset-src/riff-requirements --priority 5`; `specify integration upgrade claude --force`; `specify integration upgrade cursor-agent --force`; `specify integration use cursor-agent`; `specify integration use claude`. Then recompute the sha256 of every file listed in the three manifests and compare (read-only). Take a snapshot of `.specify/`, `.claude/skills` and `.cursor/skills` first. Observed: `preset add` renders only the default integration; `integration upgrade cursor-agent --force` alone re-renders Cursor skills from core and **drops the Riff wrapper**; `integration use <key>` re-applies the preset and re-hashes. Do not run `specify init --here --force`, and never calculate or edit manifest hashes by hand.

**Not part of the repository (deliberately).** The requirements validator (`check_requirements_sync.py`), the headless evaluation harness scripts, mock-provider transcripts and the regression reports lived in a temporary review packet outside the repo. They are test tooling, **not permanent workflow components**. What they taught is recorded here; a production G1 preflight is an M2 deliverable and will be designed on its own.

## C. M1 decisions and implementation (requirements engineering)

- **One lifecycle, human gates.** `specify -> clarify -> generated requirements checklist -> G1`. G1 is approved by a human only; the agent recommends and never approves. M1 stops at G1 and does not create plans.
- **KB-first specification.** `specify` uses the request, the KB index, constraints, standards status, decisions and the backlog entry. It does not investigate implementation internals; a limited interface lookup is allowed. `clarify` reads one targeted source span only on four triggers (exact current default or behavior; KB unverified, contradicted or outdated; sources disagree; a recommendation depends on unverified behavior). Deeper investigation belongs to planning (G2).
- **Progressive knowledge loading.** `AGENTS.md`, then only the entries the task needs; no "load everything".
- **Evidence classification and provenance.** Every non-trivial claim carries one label (`SRC` executable code only, `DOC`, `TEST`, `PROVIDER`, `APPROVED`, `EXT-DOC`, `REC`, `ASSUMED`, `OPEN`) with `file:lines @ sha` for source. Comments are `DOC`, not `SRC`. Each claim is scoped to the layer actually read.
- **Authority is separate from evidence.** Approved / Proposed / Unconfirmed, taken from what the source itself states. A proposed rule is never described as an approved contract.
- **No invented requirements.** No numbers, thresholds, defaults or approvers the provider did not give. A missing value is an Open Decision, not a guess.
- **Atomic requirements and checklist.** One behavior, one requirement ID. The checklist is short yes/no items (`- [ ] CHK004 <one condition>. (D11, NFR-001, OD-003)`); reasoning stays in `spec.md`. One pass rule: **finding a gap is not resolving it.** Counts are taken from the file, never carried over.
- **Open Decisions, Contract Conflicts, obligations and deferrals.** Open Decisions block G1 until answered or accepted as a deferral (reason, risk, owner, acceptor). A *Contract Conflict* is a requirement that cannot be met as written while obeying a rule; it goes `OPEN -> DECIDED` (developer's choice and rationale) `-> G1-CONFIRMED` (human at the gate only) or `WITHDRAWN` (history kept). A rule that only adds work (review, migration note, docs, tests) is an **obligation**: a Planning note, not a conflict or a G1 blocker. Design-only conflicts go to G2.
- **Ordinary scope exclusions are not blockers.** An explicit exclusion is the provider's recorded decision; reason, risk, owner and acceptor are required only if a risk test is met (Approved or mandatory obligation, in-scope requirement left unsatisfiable, the feature changes or depends on the excluded behavior, or a concrete risk is named).
- **Interactive clarification.** One question at a time, at most **five per invocation**; plain language with the term defined where it appears; context, why it matters, neutral options with trade-offs; human-readable description beside every ID; a recommendation only when verified evidence supports one. Each answer is swept for contradictions with earlier answers and existing rules before it is saved; rationales are evaluated, not just recorded.
- **Requirements separate from planning.** Observed vs requested behavior, current behavior as evidence, no solution design in the spec.
- **Claude/Cursor portability.** One source (preset + rubric) rendered into both agents; thin adapters; no agent-specific rules in the rubric.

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
- The stage-gate enforcement system is incomplete: G1 approval before planning is an ADLC requirement, but nothing deterministic stops `speckit-plan` without it. Later gates are unenforced.
- Skill-evaluation infrastructure (regression suites, model comparison, versioned skills) does not exist in the repository.
- Generated skills and manifests need the regeneration procedure in B; a preset edit leaves stale hashes until it is run.
- The doc-derived claims in Part III were not all re-verified; the installed behavior above supersedes them.
- The final skill text has had no interactive regression (deferred to M2 or later, with a real requirement; see D).
- Statuses are unchanged by this work: constitution unratified, every `CS-*` rule proposed, `constraints.md` proposed, no G1 approved.

## F. Next milestones

- **M2 - design and verification planning.** First, run the deferred interactive regression of the final `specify` and `clarify` skills in Claude Code and Cursor on a real engineering requirement, and record the result here. Then: deterministic G1 preflight for `speckit-plan` (refuse without a human-approved G1 record); source-grounded technical investigation; design (`plan.md`) and the verification plan (`test-plan.md`); task generation (`tasks.md`), with the Riff plan, test-plan and tasks overrides exercised and corrected.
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
- _(add lessons here)_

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
