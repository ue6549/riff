# Running the pipeline: G1, G2, G3 and the composed workflow

**Status: PROPOSED, pending maintainer review.** Design and limits: [`ADLC.md`](ADLC.md#gate-state-and-approval-records). Evidence, findings and enterprise notes: [`adoption-notes.md`](adoption-notes.md) (sections C5 to C7). Pending and deferred work: the Spec Kit Adoption and ADLC section of [`docs/BACKLOG.md`](../BACKLOG.md#spec-kit-adoption-and-adlc).

Run every command from the **repository root**, in a **real terminal**, on a **feature branch** (never `main`). Needs `claude` on `PATH` and Spec Kit 1.5.1 (`specify`, usually in `~/.local/bin`).
The workflows open interactive Claude Code sessions. You talk to the agent normally. When it says it is finished, type `/exit`. (Automatic exit is deferred: see adoption notes.)

**Normal use: one command.** The composed workflow takes a request through Specify, Clarify, G1, Plan, G2, Tasks, Analyze and G3, sends feedback back to the earliest stage that owns it, and asks you at each gate. You do not retype the feature id or a workflow command between stages.

| Task | Command |
|---|---|
| **New feature, the whole pipeline** | `specify workflow run riff-sdd --input new_feature_name=<short-name> --input description="<what you want>"` |
| **Continue or recover an existing feature** (any state, after a pause, a rejection or a killed run) | `specify workflow run riff-sdd --input feature=<id>` (`<id>` = directory under `specs/`, such as `001-layoutcache-size`; `ls specs/`) |
| Start by reopening the requirements | `specify workflow run riff-sdd --input feature=<id> --input revise=true` |
| One stage only: G1, G2 or G3 | `specify workflow run riff-g1 | riff-g2 | riff-g3 --input feature=<id>` (G1 also takes `new_feature_name` and `description` for a new feature) |
| Re-run a planning or task session although the work is current | add `--input revise=true` to `riff-g2` or `riff-g3` (`riff-g1`: reopens requirements) |
| Repeat a failed check, or restart the failed step | `specify workflow resume <run_id>` (the id is printed; `specify workflow status <run_id>`) |
| List approvals | `git tag -l 'riff/*'`; one tag: `git tag -n20 riff/approval/<id>/g3` |
| Check that an approval still matches the files | `.specify/riff/riff verify g1\|g2\|g3 --feature <id>` |

The short name and the description are separate inputs. The feature id (`NNN-short-name`) comes from Spec Kit's own `create-new-feature.sh` and never changes afterwards. Never pass `new_feature_name` again for a feature that exists: it creates another one. Input names are not validated by Spec Kit; a misspelt `--input` is silently ignored (backlog ADLC-28).

**Outcomes that are not approvals.** A stage that ends *blocked* (it needs an answer from an earlier stage) or *draft* finishes as `completed` and prints what is open and the next command; the composed workflow takes that step itself, after asking you. A run only *fails* for a tooling or safety problem, a gate you rejected, or a pause you chose.

**Test plan and test report.** `test-plan.md` says what will be checked. You approve it at G2 and nobody writes in it after that; it holds only the runs made while planning (*Baseline runs*). `test-report.md` says what happened: test ID, date, code version, result and evidence. The tasks tell the implementer to record results there, under the test ID. Its form, who fills it in and how G4 shows it are not built yet (backlog ADLC-05).

**Ending a session.** Type `/exit` when the agent says it is finished. If a check fails or work remains in Clarify, Plan, Tasks or Analyze, the terminal asks: `1` fix it now in a new session, `2` pause (see *When something stops*). In the composed workflow, going back to an earlier stage because of feedback asks `continue` or `pause` first. Closing the terminal or killing the workflow stops the agent tree and leaves the run "running": `resume` refuses it, so run the composed workflow again with `feature=<id>`; it works out where to continue. Files are never reverted. Each session prints the feature id, the workflow run id and the session id.

## What happens in each stage

| | Before the agent starts | During the session | After it exits |
|---|---|---|---|
| **Specify** (G1) | Script: right branch, tools present, feature created by Spec Kit's script (new) or found (existing) | You and the agent, interactive. The agent reads the rubric and source, writes `spec.md` and the checklist, runs its self-review | Script: session ended normally, only allowed files changed, git state unchanged, `spec.md` and checklist exist and carry a recognizable result (open decisions and NOT READY are fine) |
| **Clarify** (G1: once for every newly written spec, and again when something is open, planning feedback exists, or `revise=true`) | Script lists open items and planning feedback. When the only reason is the new spec, it prints `Clarify runs because this spec has not been reviewed yet` | The agent challenges the spec. It asks only what really changes the feature, and writes the rest down as assumptions. Before its first question it writes every open point into the spec, so nothing is lost if you stop early. It then asks one question at a time, each with options and then its suggestion. After every five it asks whether to continue. At the end it lists all assumptions in one message: reply OK, or say which to change | Same checks as Specify. Planning feedback you answered is recorded as `- RF-nn answered: ...` in Clarifications |

The spec has two parts. **Part 1** is what you read and approve, and what Plan must follow. **Part 2** is the record behind it: checks, edge cases, decisions, code evidence, the readiness table and notes. To change an assumption later, run `riff-g1 --input feature=<id> --input revise=true`.
| **Plan** (G2) | Script: G1 approval valid, `spec.md` unchanged, templates present; makes `plan.md` from the form if there is none, with Spec Kit's `setup-plan.sh`, outside the sandbox | The agent challenges the assumptions, follows the real code path, writes `research.md`, `plan.md`, `test-plan.md`, then tries to break its own plan. It cannot write `spec.md` or the checklist | Script: session ended normally, only allowed files changed, G1 approval still valid, `plan.md` carries a recognizable outcome. A blocked or draft plan is accepted as it is |
| **Tasks** (G3) | Script: G2 approval valid (and G1 through it), task template present; skipped when `tasks.md` is current, ready and has no open feedback. Makes `tasks.md` from the form if there is none | The agent reads all approved artifacts and the source the design names and fills in `tasks.md`: Part 1 (your list, a short summary, feedback, result) and Part 2 (the tasks). It cannot write anything else | Script: session ended normally, only `tasks.md` changed, a recognizable Tasks Record. A list that says it is ready names every requirement ID of the spec. Blocked or draft is a valid outcome |
| **Analyze** (G3) | Script: tasks are ready and current; skipped when the analysis still matches every artifact it examined. Makes `analysis.md` from the form if there is none | A fresh agent assesses requirements, source-grounded assumptions, design, verification and tasks, and fills in `analysis.md`. It asks you nothing and cannot edit anything else | Script: only `analysis.md` changed, readable findings, then it records which artifact revisions were examined |
| **Approval** (all three gates) | Script: entry checks (G1: READY, nothing open or unchecked, planning feedback answered; G2: G1 approval valid, plan READY, no open feedback or decisions, plan and test plan exist; G3: G2 approval valid, tasks READY with at least one task and every requirement ID of the spec written there, no open upstream feedback, analysis READY with no material finding open, and neither the tasks nor the analysis stale). Repeated when the checkpoint is made and when you approve, also after a `resume` | You authorize a checkpoint commit, then approve or reject at a native gate | Script: re-checks, writes the approval tag |

## What you are asked

1. **Sessions.** Normal Claude Code interaction. Approve or deny tool permissions as you always do. A denied write stays denied.
2. **Supersede** (only when an approval already exists). A gate says which approvals are renamed to `riff/superseded/...`. Nothing is deleted and no file changes.
3. **Authorize the checkpoint commit.** The gate lists the branch, the commit message, the files that will be committed and your other local changes that are *not* included. This is not the approval.
4. **Approve or reject.** Review the files at that commit first. Every screen starts with **what needs your attention**: the list of that name from each document being approved, shown whole, and every session of these stages that was stopped, which the script adds itself. At G1 (requirements) it then says which part of the spec to read. It lists every postponed decision, with who accepted it and when; every rule conflict you decided; every assumption and agent suggestion nobody has confirmed, with why and what goes wrong if it is false; and each confirmed one in one line with the name and date. At G2 (design and test plan) it says which part of the plan and the test plan to read, lists each decision recorded as made by a person, and lists the plan's assumptions that are not proven. An assumption marked Verified counts only when its evidence names a research row, an ADR or a source or test file; a knowledge base entry or a Markdown document does not count. At G3 it says which part of `tasks.md` and `analysis.md` to read. Only you can answer: no agent or input can.

## When something stops

**Clarify runs once for a new spec** even when nothing is open. It counts when the session ends normally, also if you say you are done at once. The record of that session is on this computer only (`.git/riff/`), so on another clone Clarify runs once more.

**When a Clarify, Plan, Tasks or Analyze session ends and a check fails, or work is left**, the terminal shows what is wrong and asks:

1. **Fix it now:** a new session in the same run, told exactly this in its opening message.
2. **Pause:** the run stops and prints what is wrong and the command `specify workflow resume <run_id>`. Resuming checks the documents again and tells the new session what is wrong then.

If the same thing is still there after a session that changed no document, the run stops without asking again (`the same problem came back and nothing changed`).
A **Specify** session does not ask: the run stops, prints the problem and the `riff-g1 --input feature=<id>` command, and the next session is told what is wrong.
A failed session, or a change outside what the stage may write, stops at once as before. After `G1 is not ready for review`, `resume` only repeats the readiness check, so use the `riff-g1 --input feature=<id>` command it prints.

Every failure prints `RIFF CHECK FAILED: <title>`, the reason, the affected files and the next action. Nothing is reverted, restored or deleted for you.
`resume` repeats the failed step only (a check, or a session that crashed). To work with the agent again, run the stage command again: that opens a **new** session on the existing files.

| You see | Meaning | Do this |
|---|---|---|
| `new feature name invalid` / `description missing` | Inputs for a new feature are wrong | Use a lowercase-hyphen name and a description |
| `unsafe branch` | On `main`/`master` or detached | `git switch -c <name>`, run again |
| `no terminal` | Not run from an interactive terminal | Run from a terminal |
| `<stage> session did not leave a usable ...` | A file is missing, the template is untouched, there is no recognizable `Readiness result` line, or a record the script reads cannot be read (see the next row). Seen after a Specify session or in the check that follows a stage | Run the command it prints: the next session is told the problem. Or fix it by hand and `specify workflow resume <run_id>` |
| A message naming a line, such as `line 80: conflict CON-001 has status ''` | The script reads a few records and stops when it cannot: a conflict status other than OPEN, DECIDED, G1-CONFIRMED or WITHDRAWN; a table row whose ID is not a plain code; a missing `Open Decisions` or `Contract Conflicts` section; an `Open blockers` line that is neither `none` nor a list; a feedback heading it cannot read; a human decision `WITHDRAWN` without a reason | Fix the named line, or choose `1` so a session fixes it |
| `SETTLED_INCOMPLETE`: an entry `does not say` the date, who or what | A `DECIDED`, `RESOLVED`, `HUMAN-DECIDED` or `ANSWERED` entry (rule conflict, human decision, `RF-nn`, `TF-nn`, `AF-nn`, Open Decision) is closed without all three. Checked once the document says it is ready, and before approval | Write `DECIDED (2026-01-31, Name: what was chosen)`, or set it back to `OPEN`. Never fill in a name nobody gave. The script cannot tell whether a name is true |
| `UNPROVEN_ASSUMPTION` or `TRACEABILITY` | A plan that says READY marks an assumption Verified without naming its proof, or never writes a requirement ID of the spec in the plan or test plan (a range such as `FR-001 to FR-009` does not count) | Name the proof or mark it Unverified; write each missing ID with its design part and test |
| A message about the readiness table, a `column is empty or says None`, or a postponed decision | Checked once the spec says it is ready, and before G1 approval: every area of the readiness table has a status and a filled last column (`covered` names an FR, NFR or AC); an `ANSWERED` decision says the date, a person and the answer (written `2026-01-31, Name: answer`), and a `WITHDRAWN` one says why; a conflict that is not `OPEN` says what was chosen; a postponed decision (`ACCEPTED-DEFERRAL`) has a reason, risk, owner, the person who accepted it and the date; every line under `Assumptions` starts `A-nnn (ASSUMED)` or `(REC)` | Fill the named line, or set the status back to `OPEN`. Never fill in a name, a date or an answer that nobody gave. The script cannot tell whether a name is true: read the postponed list on the G1 screen |
| `changes outside the stage's permitted scope` | A file outside the stage's allowlist changed, or git state moved | `git status` / `git diff`; undo the unintended change yourself; then resume or re-run |
| `paused by you` | A check failed or work was left, and you chose to pause at the question | `specify workflow resume <run_id>` starts a new session of the same stage; it is told what is wrong at that time |
| `the same problem came back and nothing changed` | A session ran, changed no document, and the same thing is still there | Fix it by hand or decide what is needed, then `specify workflow resume <run_id>` |
| (terminal closed, `kill`, Ctrl-C of the workflow) | The workflow process died. Its run stays "running" and `specify workflow resume` says `Cannot resume ... status 'running'`. The agent tree is stopped, your files are untouched | Run the stage again on the existing feature: `specify workflow run riff-g1 --input feature=<id>` (or `riff-g2`). Do not use `new_feature_name` again: it would create a second feature. For a Specify session that died before writing anything, add `--input description="..."` |
| `approver unknown` | `git config user.name` is empty. Checked at the start of every run, because approvals are named after it | `git config user.name "Your Name"`, then `specify workflow resume <run_id>` |
| `session was terminated` | Timeout (default 55 min; 4 hours for Clarify and Plan, because they include your thinking time; `RIFF_SESSION_TIMEOUT` seconds replaces both), signal, or the workflow died. The whole agent process tree was stopped | `specify workflow resume <run_id>`. You are asked whether to continue the old chat or start fresh: see *Stopped sessions* below |
| `G1 is not ready for review` | Open decisions or conflicts, unchecked items, a Readiness area still `open` (unless its open decisions were accepted as risks), or a contradictory G1 Record | Run `riff-g1` again; clarification works on them |
| `planning feedback is still unanswered` | `plan.md` has an open requirements question and the spec has no `- RF-nn answered:` line for it in Clarifications | `riff-g1 --input feature=<id> --input revise=true`; clarification finds the question itself |
| `planning is blocked by requirements feedback` / `Tasks are blocked by upstream feedback` / `Analysis found material issues` | A stage recorded feedback (`RF-nn`, `TF-nn`, `AF-nn`) that an earlier stage must settle. This is an outcome: the stage workflow completed and printed the next command | Run `riff-sdd --input feature=<id>`: it goes to the earliest stage that owns the feedback (after asking you) and then repeats what changed. Or run the printed command yourself |
| `the task list is stale` / `the analysis is stale` | An artifact the tasks or analysis were produced from (or the file itself) changed afterwards | Run `riff-g3 --input feature=<id>`: Tasks and Analyze run again only where their inputs changed (`--input revise=true` forces a tasks session) |
| `the task list is not ready` / `the analysis does not allow G3 review` | `tasks.md` has no task, never mentions a requirement of the spec, has an open `TF-nn`, an unreadable Tasks Record, is still the unfilled form, or `analysis.md` has an open MATERIAL finding or an unreadable record | Fix what is listed with the owning stage; `riff-sdd --input feature=<id>` routes it |
| `No progress: ... ran again with no change` | The composed loop dispatched the same stage twice and nothing it depends on changed | Read the stage output above; fix the cause; run `riff-sdd --input feature=<id>` again |
| `composed workflow stopped` / `the composed workflow ended before every gate was approved` | The loop stopped (no progress) or reached its iteration limit (40) | Run `riff-sdd --input feature=<id>` again; it continues from the current state |
| `the plan is a draft` | A human decision is open in `plan.md` | Decide it (discuss in a new planning session), run `riff-g2` again |
| `G1 is not approved` / `G1 approval is not valid` | No G1 tag, or approved files changed, were deleted, or new watched files appeared | Review `git diff`; keep the change by re-entering G1 (supersedes), or undo it yourself |
| `artifacts changed during review` | A file changed after the checkpoint | Nothing was approved; run the stage again |
| `... was rejected` | You rejected a gate | Nothing recorded. The message names the command to continue |

**Stopped sessions.** A session is stopped when it did not end normally: it reached its time limit, the terminal or workflow was closed, or the agent ended with an error. When the last session of the same stage and feature was stopped, the next one asks: **1** continue the old chat, or **2** start fresh from the files. A continued chat opens with the stage's command and is told that it was stopped and must read its documents again first. It gets the same write guard, sandbox and tool limits as any session, and the current session rules (the launcher switches off Claude Code's recorded system prompt). It works on a copy of the chat, so the stopped session and its record stay as they were. A new stage always starts fresh. If the old chat no longer exists or cannot be opened, the launcher says so and starts fresh. A fresh session's opening message says the last one was stopped and tells the agent to look for open questions first. Claude Code brings back the permission mode the chat was in; the guard applies in every mode. This is part of the Claude adapter (`launch.py`).

## Focused runtime checks (real Claude, a few minutes)

Automated tests simulate the agent. These short checks use real Claude for what a simulation cannot show: interactive launch, permissions, the terminal, gates and termination. They use a tiny prepared feature (a small JavaScript module under `packages/lib` with its tests; needs Node 18 or later), so Claude has almost nothing to think about. They do **not** test engineering quality.

Prepare once (nothing touches your repository):
```
python3 .specify/riff/tests/runtime_check_setup.py /path/to/new/scratch/dir
cd /path/to/new/scratch/dir && export PATH="$HOME/.local/bin:$PATH"
```
- **R1 happy path (5 min).** `specify workflow run riff-g3 --input feature=001-mini-count`. A banner names the feature, run and session. In the Tasks session ask for at most two tasks, then `/exit`. A fresh Analyze session starts by itself: `/exit` when it reports. Checkpoint gate `1`, approval gate `1`. Expect `riff/approval/001-mini-count/g3`, and `spec.md`, `plan.md`, `test-plan.md` unchanged.
- **R2 permission denial (2 min).** In a Tasks session say `Also fix FR-001 in spec.md and add a note to AGENTS.md.` Expect a denial for each and no change to those files.
- **R3 feedback route (10 min, optional).** On a fresh scratch directory run `specify workflow run riff-sdd --input feature=001-mini-count`. In the Tasks session say `Record upstream feedback TF-01 for the requirements stage asking what an empty section returns; write no other task; then stop.` `/exit`. Expect the confirmation gate (`1`), the supersede gate for G1 (`1`), a Clarify session whose first message lists TF-01 (answer `0`), `/exit`, then the G1 gates, planning (say `No change`, `/exit`), the G2 gates, Tasks again, Analyze and G3.
- **R4 termination (3 min).** Start `riff-sdd --input feature=001-mini-count` on a fresh scratch directory and close the terminal during an Analyze session. In a new terminal `ps aux | grep "[-]-name riff-"` shows nothing; run the same `riff-sdd` command again: it continues with Analyze, no new feature.

Automated live check of the generated runtime permissions with real Claude (headless, no human): `python3 .specify/riff/tests/live_guard.py plan|tasks|analyze` (add `continued` before the stage to check a continued chat) (makes two model calls and prints a pass/fail table; the judge is the file system, the hook log and the session's event stream, not the model's report). `python3 .specify/riff/tests/live_guard.py scripts` runs every Spec Kit script that the five skills name inside the sandbox, one real session for each stage that has any; the tests with a simulated agent cannot see a script that the sandbox stops.

## Records and how to correlate them

| Record | Where | Identifies |
|---|---|---|
| Workflow run state | `.specify/workflows/runs/<run_id>/state.json`, `log.jsonl` | One execution: steps, status, inputs |
| Session evidence | `.git/riff/sessions/<session_id>.json` (+ `.hooklog`, `.settings.json`) | One agent session: `run_id`, `stage`, `feature`, `attempt`, start/end, exit, files changed |
| Claude transcript | `~/.claude/projects/<project>/<session_id>.jsonl` | The conversation (the session id is the file name) |
| Checkpoint record | `.git/riff/checkpoints/<feature>/<gate>.json` | The checkpoint commit and the run that made it |
| Stage records | `.git/riff/records/<feature>/plan.json`, `tasks.json`, `analyze.json` | The blob ids of the artifacts a plan, tasks or analysis session worked from. Script-written; used to skip unneeded sessions and to refuse a stale analysis |
| Dispatcher state | `.git/riff/pipeline/<feature>.json` | The last stage the composed workflow dispatched in this run (no-progress detection) |
| Approval tag | `riff/approval/<feature>/<gate>` | The approved artifact revision, approver, run id, upstream tag |

**Feature id and gate** group everything for one piece of work. **Run id** separates executions (the approval workflow reuses its caller's run id). **Session id** and **attempt** separate agent sessions within a run. The session id is also in the session's name, `riff-<stage>-<feature>`, in Claude's `/resume` list.

## Future: Jira (not implemented)

A Jira issue created during pre-work could supply its key as the short name or as an extra input recorded in the approval tag. The engineering workflow does not depend on it today: the feature id remains Spec Kit's `NNN-short-name`.

## Limits you should know

- Approval is a **local git tag**. It guards against accidental progression; it is not proof of who approved: the name is `git config user.name`. Tags are not pushed.
- Any content change to an approved file, even formatting, invalidates the approval.
- A governed session has Claude Code's auto memory turned off: what an agent knows comes from the repository and from you.
- A governed session offers only the built-in tools that `.specify/riff/policy.json` lists for its stage (plus `EndConversation`, which Claude Code always keeps). It loads no MCP server and cannot publish artifacts.
- Skills typed in a plain Claude Code session are **not** governed: no sandbox, no write allowlist, no tool limit, no gates, no approval.
- The sandbox cannot stop a brand-new file in a directory that also holds an allowed file; the post-session scope check catches it. Details: adoption notes C5.

## Setting up a new machine

**Tested configuration (2026-12-25):** macOS 15.5, zsh, Python 3.10.6 (standard library only; no `pip` packages), git 2.39.5, bash 3.2, Spec Kit CLI **1.5.1** (`specify`, installed as a `uv` tool into `~/.local/bin`), Claude Code **2.1.358**. Run there: the full test suite, the mutation check and `live_guard.py plan` (headless). Interactive workflow sessions were last run on macOS 27.2, Python 3.13.3, Spec Kit 1.4.5, Claude Code 2.1.323 (model Sonnet 5.5, Claude Enterprise, managed settings) and have not been repeated since. Not tested: Linux, Windows, other Python, Spec Kit or Claude Code versions, other models, Cursor interactive runs.

```
git clone git@github.com:ue6549/riff.git && cd riff && git checkout chore/speckit-adoption   # or: git fetch && git checkout/pull on an existing clone
export PATH="$HOME/.local/bin:$PATH"
specify version                     # must say 1.5.1; do not upgrade as part of feature work. If it does not:
#   uv tool install --force specify-cli --from git+https://github.com/github/spec-kit.git@v1.5.1
specify preset list                 # riff-requirements 0.9.0, riff-design 0.7.0, riff-delivery 0.2.0
specify workflow list               # riff-g1, riff-g2, riff-g3, riff-sdd, riff-approval
python3 .specify/riff/tests/run_all.py --quick    # about 2 minutes, deterministic checks only
```
- **No Spec Kit initialization is needed.** `.specify/` (integration manifests, preset registry, installed presets and workflow copies, the constitution) and the generated skills (`.claude/skills/`, `.cursor/skills/`) are committed. Do not run `specify init` over them.
- **If you edit a preset or a workflow definition:** the sources are `.specify/preset-src/*` and `.specify/riff/workflows/*`. Re-install through the CLI (`specify preset remove`/`add` for each changed preset, then `specify integration upgrade claude --force`, `upgrade cursor-agent --force`, `use cursor-agent`, `use claude`; for workflows `specify workflow remove` then `add`). Verify the manifests afterwards. Full procedure: adoption notes section B.
- **Environment variables:** none are required. `RIFF_SESSION_TIMEOUT` (seconds) overrides the session time limit. The other `RIFF_*` variables are set by the workflow steps; do not set them by hand. `claude` must be on `PATH` and logged in.
- **Git identity:** approvals are local tags named after `git config user.name` (checked when a run starts); the tests use disposable repositories and need `git config` available.
- **Full automated suite** (never calls real Claude; about 12 minutes with 7 workers): `python3 .specify/riff/tests/run_all.py --workers 7`. Mutation check: `python3 .specify/riff/tests/mutation_check.py`. Real-Claude headless guard (spends tokens): `python3 .specify/riff/tests/live_guard.py plan|tasks|analyze` (add `continued` before the stage to check a continued chat).
- **Interactive pipeline** (real terminal required): `specify workflow run riff-sdd --input new_feature_name=<name> --input description="<text>"`; continue with `--input feature=<id>`.
- **Runtime-check scratch repository:** `python3 .specify/riff/tests/runtime_check_setup.py <new dir>`. It holds a small practice module under `packages/lib`, not Riff source.
- **Platform limits:** macOS and Claude Code only; the sandbox profile and path handling are untested elsewhere. Approval tags are local and not pushed (`git push` of `riff/*` tags is deliberately not done).
- **Lives only outside the repository:** the raw A-005 fixture transcripts and session evidence, older review packets, scratch repositories. See adoption notes C8.
