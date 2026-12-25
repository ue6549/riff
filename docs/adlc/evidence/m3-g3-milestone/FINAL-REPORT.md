# Milestone report: skills hardening, Tasks, Analyze, G3, composed pipeline (2026-12-23)

Branch `chore/speckit-adoption`, base `dcb47c8`. **Nothing is committed, staged or pushed.** Spec Kit stays 1.4.5. Claude Code and macOS only. `M3-WORKING-TREE.patch` is the whole working tree against `dcb47c8` (65 files; it still contains the earlier uncommitted M1/M2 work; reverse-apply check passes; 0 files staged). Execution checklist: `CHECKLIST.md`. Design notes: `DESIGN-NOTES.md`. Full account: `docs/adoption-notes.md` section C7.

## 1. What now exists
- **One entry point.** `specify workflow run riff-sdd` (new feature: `--input new_feature_name=... --input description="..."`; existing feature: `--input feature=<id>`) runs Specify, Clarify, G1, Plan, G2, Tasks, Analyze, G3 and routes feedback to the earliest stage that owns it, asking you before a backward hop, offering continue or pause when work remains, stopping when nothing changes. `riff-g1`, `riff-g2`, `riff-g3` and the shared `riff-approval` remain usable on their own.
- **Tasks and Analyze** are governed stages: write scopes, hook, sandbox, git protection and approval chain extend through G3. Tasks writes only `tasks.md` (records `TF-nn` upstream feedback); Analyze runs in a fresh context and writes only `analysis.md` (findings `AF-nn` with severity, evidence and responsible stage). A script records the exact revisions Analyze examined, so a stale analysis cannot approve changed artifacts.
- **Skills, rubric, templates.** Requirements gap sweep, source-evidence and label rules, Clarify as independent critical reviewer, assumption challenge, execution-path tracing, execution-ready design and verification that challenges the design (all class-of-failure rules, nothing LayoutCache-specific); workflow-aware closing messages; one evidence-label vocabulary. Skills were regenerated through the Spec Kit CLI and inspected.
- **Backlog** reconciled: ADLC-01 accepted with documented limits, ADLC-02, 04, 14, 29, 30 done, 06, 07, 08, 25 in progress with completed and remaining scope stated, ADLC-03 pending and not a prerequisite, ADLC-20 (minimal local web demo) promoted to P0 and ready, wider interface scope kept as ADLC-31. Protected product entries are untouched.

## 2. Correction to the A-005 account
Earlier reports said the default cache is "an unused legacy leftover". Not verified, and source shows it is used (sub-container fallback, layout classes' initial cache, unknown-id fallback). Accurate finding: planning accepted the unconfirmed assumption without tracing which code uses an omitted or default value, and recorded only an implementer check. Control fixture unchanged (sha256 verified). Erratum: `ERRATUM-A005.md`; corrected pass criterion in ADLC-03.

## 3. Verification, by level (they establish different things)
| Level | Result |
|---|---|
| Deterministic and unit checks | **124 pass** (about 90 s: `run_all.py --quick`) |
| Workflow integration, simulated agent, real engine, launcher, hook, validators, approval scripts, git, scripted human input | **77 pass** (45 earlier G1/G2 tests updated, 32 new for G3 and the composed workflow) |
| Single command | `python3 .specify/riff/tests/run_all.py` : **201 tests, 0 failures, 690 s** with 7 workers (`logs/full-suite-final.txt`). A final edit to one test was re-run with the quick suite (124 pass) |
| Mutation check (`mutation_check.py`) | 23 safeguards removed one at a time in a copy: **all caught**. The full run reported 2 not caught (a broken mutation string, and a test that exercised only the helper); both were repaired and re-run individually, not as a full 23 again |
| Real Claude, headless, generated production settings (`live_guard.py plan|tasks|analyze`) | **all checks pass for the three stages** (writes allowed only to the stage's file; spec, plan, tasks, analysis protected; no root file, no tag, no shell write outside scope) |
| Real Claude, interactive (launch, terminal, gates, termination) | **Not done. Needs you** (section 6) |
| Engineering quality of real specs, plans, tasks, analyses | **Not evaluated** (ADLC-03). None of the above establishes it |

An independent fresh-context review of the aggregate diff found eight items; five were real defects and are fixed with tests (answered feedback left open or reused, live sample entry in the plan template, stage record written from files edited after the session, READY outcome next to open feedback not routed, feedback text recomputed per session), plus a routing gap my own multi-loop test exposed (alternating stages that change nothing were not stopped; now they are). Limits that remain are listed in C7 section 7.

## 4. Defects found by this milestone's testing (all fixed)
`revise=true` on `riff-g3` skipped Analyze; an unanswered-feedback check at the G1 gate had no test reaching it (mutation found it); tests that assumed blocked plans fail runs; a scripted-answer miscount that hung a test; alternating loops not detected; and the review items above.

## 5. Operating instructions
```
cd <repo root, on a feature branch>
export PATH="$HOME/.local/bin:$PATH"
specify workflow run riff-sdd --input new_feature_name=<short-name> --input description="<what you want>"
specify workflow run riff-sdd --input feature=<id>            # continue, recover after a pause, a rejection or a killed run
specify workflow run riff-sdd --input feature=<id> --input revise=true   # start by reopening requirements
```
Type `/exit` when the agent says it is finished. If work remains you are asked: `1` another session, `2` pause. Going back to an earlier stage because of feedback asks `continue` or `pause`. Gates: `1` authorize the checkpoint, `1` approve (`2` rejects; nothing is recorded). A killed run cannot be `resume`d (Spec Kit limit): run the same command again with `feature=<id>`. Approvals: `git tag -l 'riff/*'`. Details: `docs/workflows.md`. Regression: `python3 .specify/riff/tests/run_all.py` (`--quick` for the deterministic part, `-k <text>` to select), `python3 .specify/riff/tests/mutation_check.py`.

## 6. What needs you
1. **Interactive runtime checks R1 to R4** (about 20 minutes in total; `docs/workflows.md`, "Focused runtime checks"). A prepared scratch repository exists at a scratch repository made by `runtime_check_setup.py` (feature `001-mini-count`, G1 and G2 approved): `cd` there, `export PATH="$HOME/.local/bin:$PATH"`, `specify workflow run riff-g3 --input feature=001-mini-count` (R1). For R3 and R4 prepare a fresh scratch directory with `python3 .specify/riff/tests/runtime_check_setup.py <new dir>`.
2. **Housekeeping:** `/tmp/rc-test1` is an earlier scratch copy of mine that also contains a copy of your `.claude/settings.local.json` (the setup script now excludes it). I could not delete or blank it (denied); please delete the directory.
3. Decide on the open items in section 7 and authorize any commits (none made).

## 7. Deferred and open (all in `docs/BACKLOG.md`)
ADLC-03 engineering-quality evaluations (A-005 replay, M1 cases, real features, executor handoff); ADLC-20 minimal local web demonstration (next, P0, ready); ADLC-05/06 review, implementation, G4, G5; ADLC-07 five-question cap; ADLC-08 automatic exit; ADLC-09/10 feature-id shorthand and duplicate detection; ADLC-27 cross-feature dependencies; ADLC-28 unknown workflow inputs are ignored; configuration consolidation, packaging, Spec Kit versus custom skills and LangGraph, enterprise governance and isolation, telemetry, retrospectives (ADLC-12 to ADLC-24). Not started by decision: Implement, Converge, Spec Kit upgrade, Cursor, harness redesign.

## 8. A review plan in logical slices (each can be read on its own)
1. **Scope and corrections:** `ERRATUM-A005.md`, `docs/BACKLOG.md` (ADLC section), `docs/adoption-notes.md` C7.
2. **Skills, rubric, templates (T03 to T05):** `docs/requirements-readiness.md`; `source/.specify/preset-src/*`; `source/.specify/templates/overrides/*`; read the regenerated `.claude/skills/speckit-*/SKILL.md` in the patch.
3. **G3 governance (T06):** `policy.json`, `riffsdd/validate.py` (G3 and feedback parts), `records.py`, `approval.py`, `stages.py` (`gate_ready`, `post_session`); tests `test_g3.py`.
4. **Tasks and Analyze stages (T07, T08):** `preset-src/riff-delivery`, `launch.py` prompts, `stages.py` post-session and routes; `test_pipeline.G3Workflow`.
5. **Outcome semantics and `riff-g2`/`riff-g3` (T09):** the two workflow files, `stages.final_outcome`.
6. **Routing and composition (T10, T11):** `pipeline.py`, `riff-sdd.yml`, `test_routing_native.py`, `test_pipeline.Composed`.
7. **Regression strategy (T12):** `run_all.py`, `mutation_check.py`, `stub_claude.py` modes, the updated `test_workflows.py`.
8. **Runtime and documentation (T13, T14):** `live_guard.py`, `runtime_check_setup.py`, `docs/ADLC.md`, `docs/workflows.md`.

## 9. Packet contents
`FINAL-REPORT.md`, `CHECKLIST.md`, `DESIGN-NOTES.md`, `ERRATUM-A005.md`, `M3-WORKING-TREE.patch`, `docs/` (ADLC, adoption notes, runbook, rubric, backlog), `source/.specify/` (tooling, tests, workflows, presets, template overrides), `logs/` (full suite, mutation, live guard). Earlier packets (`M2-REVIEW-H1-H3` and older) are history; the A-005 control fixture is `../../a005-control-fixture/`.
