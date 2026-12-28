# Riff Requirements Readiness Rubric — v0.7

**Status:** proposed, pending maintainer review (like the rest of `docs/adlc/`). The Specify and Clarify stages read this file. G1 is the developer's approval of the requirements.

This is a guide for judging requirements, not a questionnaire. It says what to look at. The agent decides which parts matter for the feature, and asks the requirements provider only what it cannot find out from evidence.

**iOS only.** Only iOS native behavior is a shipping target (`docs/engineering/constraints.md`). Never assume Android or Web. If a request mentions them, record the platform as excluded, or as a wider scope that the provider decides on. Never infer parity.

## 1. Areas, exclusions and planning notes

The spec's readiness table has one row for each of the 11 areas of the question list (section 2): `covered` (name the FR, NFR or AC that says what must happen), `open` (name the Open Decision, `OD-nnn`) or `not applicable` (give the reason why this feature cannot affect the area). `None` is not an answer in this table. If there is no requirement to name, the area is `open`, not `covered`.

- An `open` area blocks G1, unless every Open Decision it names is postponed (`ACCEPTED-DEFERRAL`).
- A `not applicable` area with a sound reason needs no question.
- **Every requirement has an acceptance criterion with a result we can observe.**
- **A postponed decision** needs a reason, a risk, an owner, the person who accepted it and the date, in *Accepted Risks and Deferrals*, in a row that starts with its `OD-nnn`. Only the provider or developer accepts. Never make up a name or a date: without them the decision stays `OPEN`.
- **A request to skip or defer something** ("skip diagnostics") is a request, not proof that nothing is needed. Record it in the provider's words. Then check whether an existing capability already covers it, and whether this feature changes what that covers. It is an exclusion (`not applicable` with a reason), a postponed decision or a contract conflict. "No new work needed" is valid only when the provider stated or confirmed it with a reason. Silence or lack of interest never means that. Do not invent work nobody asked for.
- **Leaving something out of scope is the provider's decision.** Record it under Scope in their words, with the date. Nothing more is needed, and do not ask why, unless one of these four applies:
  1. It is an approved contract, a mandatory security or accessibility duty, or a safety rule. A casual exclusion cannot waive these: that is a contract conflict (section 6).
  2. Leaving it out makes a requirement in scope impossible, or contradicts something the provider has not settled.
  3. This feature changes it or depends on it (excluded is not the same as untouched).
  4. The provider or a source names a concrete risk to users, data or compatibility.

  If one applies, ask for a reason, postpone it with the five facts above, or record a conflict. If none applies, the affected areas are `not applicable` (or `covered` for the part in scope), with a reason that points to the exclusion. When the provider narrows their own earlier statement, that settles it. It is not a contradiction.
- **Planning notes.** A technical question whose answer would not change what is agreed or how it is accepted (algorithm, internal structure, scheduling) is not an Open Decision. List it under *Planning notes* for the Plan stage. Anything that changes behavior, scope, a default, compatibility, a measurable target or how we test is not a planning note.
- **State each behavior once.** One behavior, one requirement ID. If two requirements have the same trigger and outcome, keep one, make the other point to it or remove it, and record the removal in the spec's *Clarifications*. Keep two only when each adds something the other lacks (an FR for the behavior, an NFR for a measurable quality of it), and say what.

## 2. The question list and how to use it (Specify and Clarify)

The general list of 11 areas is one data file, [`.specify/riff/questions.json`](../../.specify/riff/questions.json). Specify and Clarify get it when their session starts, so it is not copied here. It only says where to look; specific questions come from the modules the feature touches. Follow these steps for every feature, and again in every Clarify session:

1. Name the modules the request affects.
2. Collect what each one promises and expects: approved rules, constraints, public interfaces, and known traps from the knowledge base. Check in the code what the feature depends on (section 3).
3. For each of these, ask: does this feature depend on it, keep it or change it? Is anything left undecided? Do the same for repo-wide rules, at the stage where they matter:
   - Specify and Clarify: the constitution, the constraints that affect behaviour, public API, defaults or compatibility, and the short table in `docs/engineering/conventions.md` section 4.
   - Plan: all of those again, plus the conventions and standards for the languages it touches.
   - Implement and Review: the conventions and standards for the changed files.

   A repo-wide rule is normally followed, not asked about. Ask a person only when the request conflicts with a rule, a rule does not cover the case, two rules disagree, or the rule itself requires the maintainer's approval. Say whether the rule is approved or only proposed.
4. Take each input, result and stored thing in the request through the general list, to catch what no module document mentions.
5. Write specific questions, look for the answers first (sources in section 3), and ask a person only what is left. Questions about how to build it go to Plan.

What the code does today is evidence, not a promise, unless an approved source says so. Existing performance and validation statements are historical or unverified where documented; reading code is not a test run.

Write findings into files, not only into the conversation: a settled answer goes into the requirement text, its Open Decision row and the checklist; an unsettled behavior question is an Open Decision; a fact about current behavior goes into *Current Behavior* with its label; a technical question that would not change intent or acceptance is a Planning note.

## 3. Knowledge-source protocol

Before stating a fact or suggesting an answer, look in this order and stop when it is answered. **A question about what the code does today is not answered by the KB:** it only says where to look, so go on to the source (item 5), or label the claim `DOC`. **Do not load the whole knowledge base (KB).**

1. The requirements provider's own description.
2. Approved contracts and decisions: `docs/adr/`, `docs/engineering/policy-decisions.md`, approved items in `docs/BACKLOG.md` (read only).
3. The KB: `docs/architecture/INDEX.md`, then only the entries that matter (`KB-nnn`, `CF-nnn`, `COQ-nn`).
4. `docs/engineering/constraints.md` and conventions, **minding their approval status** (`CS-*` rules are proposed unless the maintainer approved them).
5. Source and tests for current behavior, as far as the stage allows (below).
6. Official external documentation (React Native, Fabric, Apple UIKit) when a platform contract matters. Name the document and version.
7. General engineering knowledge, only to raise risks and options to ask about. It is never a project fact.

**Knowledge is a lead; the code decides.** A KB entry says what someone understood or intended. It is never proof of what the code does now, whatever its grade and even if the file has not changed since.
- **What the code does today:** when a requirement or a design depends on it, open the lines and cite them. An entry that nothing depends on needs no check.
- **What Riff should do** comes from the maintainer's approved decisions. The code can only show whether a decision is followed. If they differ, report the difference; do not decide quietly that the code is right.
- **Specify** may leave an unchecked claim as `DOC`. It must be checked before Plan relies on it.
- **If it cannot be checked**, mark it `Unverified` and plan how to test it. If it is important, the plan stays a draft.

Label every claim of substance in a spec or a question with exactly one of:

| Label | Meaning |
|---|---|
| `SRC` | You read it in the **executable** code (a default comes from the declaration, the branch that applies it or the function body), cited as `file:lines @ <short commit>` (`git rev-parse --short HEAD`). It says what the code *does*, not what it should do. Comments, docstrings, README text and KB entries are not `SRC`. |
| `DOC` | A comment, docstring, README or KB entry says it and you did not check it in the code. A pointer, not proof; say what would check it. |
| `TEST` | Seen in a test or at runtime. Say what actually ran. A planned test is not a passed test. KB entries are not `TEST`. |
| `PROVIDER` | A statement by the requirements provider (name, date, question ID). The only source of new intent, but not an approved contract: it can conflict with one. |
| `APPROVED` | An approved requirement, contract or decision (cite its ID). |
| `EXT-DOC` | A documented external contract (cite document and version). |
| `REC` | Your recommendation. Never a requirement until the provider decides. Say how sure you are and what would change it. |
| `ASSUMED` | Not checked; say who must confirm. |
| `OPEN` | Not settled; it has an Open Decision. |

**A label says where a claim came from. It does not say whether a decision is accepted.** When you cite a rule or contract, record that too:

| Status | Meaning | How to show it |
|---|---|---|
| Approved | A maintainer decision or accepted contract (ADR `accepted`, backlog decision, a constraint that records a maintainer decision with its date, an `APPROVED_*` policy state) | cite the ID and date |
| Proposed | Written down but not accepted: `constraints.md` rows without a recorded maintainer decision, `CS-*` rules (`PROPOSED`), `PD-*` entries marked `DIRECTION` or `PREFERRED DESIGN` whose rule text is not accepted, KB claims | say "proposed" and what is pending |
| Unconfirmed | The sources do not show the status | say so; ask the developer, do not guess |

Use the status the source itself states. Do not raise a proposed rule to approved, and do not lower an approved decision because the document that records it is still proposed (say which part is approved). Never write that something breaks an "approved contract" unless the status is Approved.

**How far to read code depends on the stage.**
- **Specify** starts from the KB. Read code narrowly, only where the request cannot be understood without it: does the API, prop or mechanism exist, what is its declared default, which existing mechanism does the request mean or build on. Do not investigate design.
- **Clarify** is a requirements analyst: it finds what is unclear, missing, contradictory or wrongly assumed in the requirements, and settles it with the developer. It does not only process the Open Decisions that Specify left: it runs the steps of section 2 itself. It is not a code review or a design check, and it asks only what would change what is asked for, not only how it is built (planning notes, section 1). It reads only enough source and tests to ask the right question or to check a claim the spec depends on, then stops: tracing the whole path and choosing a design is Plan's job. Typical reasons to read: the question depends on the current behavior, default, identity or selection of an interface or resource; the spec depends on a claim that rests only on the KB; a claim is contradicted or outdated; two sources disagree; a recommendation depends on behavior no evidence establishes; the spec assumes what an existing mechanism does. Record what you read, what you did not read and what the evidence shows.
- **Plan** does the detailed investigation (algorithms, scheduling, performance, alternatives, migration). If planning shows that an approved requirement's intent, scope or acceptance must change, it records requirements feedback, and the requirement goes back to G1; Plan never edits the spec. Implementation-only changes do not reopen G1.

Rules for evidence:
- **Keep four things visibly apart:** what the provider wants (`PROVIDER`), approved contracts (`APPROVED`), facts from sources (`SRC`, `TEST`, `DOC`), and your recommendations and assumptions (`REC`, `ASSUMED`).
- **What the code does today is not a requirement by itself.** Current behavior goes in *Current Behavior*, not in an FR. An FR needs a provider answer or an `APPROVED` source.
- **A name or a comment does not prove use.** That a class, function, flag, comment or registry entry exists does not show that it is used or intended. Before you say something is used, unused, the default or the source of truth, follow who calls it and where the data goes (`SRC`), or label it `DOC` or `ASSUMED`. Before the spec builds on an existing mechanism, check that it is on the path the request is about.
- **Say which part you read.** If a claim spans layers (a JavaScript wrapper and the native path behind it), label each layer. Before saving, search your spec and checklist for "not checked", "not verified" and "not inspected", and make sure no `SRC` row contradicts them. If you could not read something, write "not verified: <reason>".
- If a comment and the code disagree, record both and the drift (candidate `DD-nn`); do not fix it.
- Never present an approved contract as observed behavior, or the other way round. When evidence is missing or old, say so. Do not fill the gap with a plausible guess.
- **Use only the labels above.** Your own reading, offered for the provider to confirm, is `REC`.

## 4. Ask, assume and judge reasons

How to ask questions is part of the Clarify skill (`speckit.clarify`).

**Ask or assume.** For every point the request leaves unclear:
- **Ask** (an Open Decision) when the answer really changes the feature: public API, scope, release behavior, compatibility, personal data, safety (a crash or lost data), a clash with a rule, or two reasonable answers that lead to different products.
- **Assume** when the answer follows from what the provider already said, keeps today's behavior, or is a small detail that is easy to change later.
- **Never assume how the existing code works.** Check it in the code, or ask.
- **What happens when an input is missing is never a small detail:** ask, unless the provider or an approved source already says.

Every assumption, and every `REC` the spec relies on, is one line in *Assumptions* with an ID, the reason, "If false" and the requirement it affects. **An assumption is never the only place that says what Riff must do:** that is written in a requirement. One the provider has not confirmed stays `UNCONFIRMED`, and the G1 approval screen shows it.

**Rationale quality.** A rationale for an exception, a deferral, a scope cut or an API/behavior choice must say what consumer need, risk or trade-off it serves. A bare preference or convenience ("because I want to test it", "just to try", "for now") is recorded verbatim as stated but is not a sufficient justification for production API or behavior. Do not reject it and do not decide for the developer. Ask one follow-up: what need or risk does this serve, and would a narrower form serve it (a test-only or debug-only seam, an opt-in, a deferral with owner and acceptor)? Until a sufficient rationale or a narrower form is recorded, the item stays `OPEN` (rationale insufficient); a purely personal-test reason may justify a test-only or debug-only scope, not a public default.

## 5. Generated feature requirements checklist (G1 evidence)

`specs/<feature>/checklists/requirements.md` is created by Specify and reassessed by Clarify. It answers one question: **does `spec.md`, as written now, meet the criteria for G1 review?** It is not the post-plan `speckit-checklist` output, and it is never approval. `spec.md` holds the requirements, evidence, Open Decisions, conflicts and history. The checklist holds only short yes/no checks. It does not repeat them.

**Item format** (nothing else on the line): `- [ ] CHK004 <one condition, stated as a fact that is true or false>. (performance, NFR-001, OD-003)`. The references are the area and the spec IDs the reviewer should look at.

**One condition per item.** "Targets are defined or recorded as Open Decisions" is two conditions, and an Open Decision satisfies neither.

**Tick only when the spec meets it now.**
- Read the content: a heading or a filled cell is not evidence.
- Finding a gap is not resolving it. `[ ]` while information or a decision is missing.
- A postponed decision satisfies a condition only when its row is complete (section 1).
- Never tick to reach a count, rewrite the spec to turn a box green, or invent a decision to close a gap.

**Judgement only.** The script already checks that no Open Decision or conflict is `OPEN`, that no `[NEEDS CLARIFICATION]` mark remains without a postponed decision, that every area has a status and a filled last column, that a postponed decision's row is complete, and that every assumption line has an ID. Do not add items for these.

**Proportional.** The checklist does not need one item per area. Start from the baseline, then add the extra items for areas that are `covered` or `open`, worded for this feature. Leave out areas that are `not applicable`. Do not pad. A small bug fix usually gives a short list (reproduction and expected behavior, edge cases, regression check). A performance or public API change adds target, compatibility, default and migration items.

| Baseline (always) | Conditions to check |
|---|---|
| Areas | each `covered` area is really covered by the requirements it names · each `not applicable` reason is good for this feature · each postponed decision's reason is good enough |
| Intent | observed problem and requested behavior are separate · affected actors are named · every FR has actor, trigger and outcome · every FR traces to a `PROVIDER` or `APPROVED` source · no two requirements state the same behavior · no requirement or success criterion says how to build it |
| Stories and acceptance | user stories cover the main uses · every FR and NFR has at least one AC · every AC has an observable result and a named way to check it |
| Scope | in and out of scope are explicit · each exclusion is recorded as a provider decision · each exclusion that meets one of the four cases (section 1) is postponed or recorded as a conflict · platform scope is explicit (iOS only) |
| Assumptions | each assumption has a reason and "If false" · each says who confirmed it or who must · none is a point that must be asked (section 4) · none says how existing code works · none is the only place that says what Riff must do |
| Questions | each promise of an affected module that the feature depends on, keeps or changes is covered by a requirement or an Open Decision · each input, result and stored thing in the request was taken through the 11 areas · no claim about existing behavior rests only on a name, declaration or comment |
| Contracts | every conflict with an existing contract or constraint is recorded (section 6) · each conflict has a resolution the developer chose, with a sufficient reason · no obligation is recorded as a conflict |

| Extra (when the area is `covered` or `open`) | Condition to check |
|---|---|
| behaviour | boundary, empty, duplicate and error cases are specified |
| inputs, compatibility | defaults and compatibility behavior are specified |
| target, interaction, lifecycle, threads, failures | the behavior for that area is specified (one item per area) |
| performance | a measurable target exists (a separate item from the NFR existing) |
| failures (diagnosis) | the need to diagnose is stated, including a confirmed "no new instrumentation" with a reason |
| verification | the way to check each AC, and at which level, is identified |

Each part of a baseline row separated by `·` is its own item. Leave out items that cannot apply (no conflict recorded, no assumptions).

**File layout.** Nothing else goes in the file; the result is in the spec's G1 Record.

```markdown
# Requirements Checklist: [FEATURE NAME]

**Spec**: [spec.md](../spec.md) | **Assessed**: [DATE] by speckit-specify | speckit-clarify (session [n])
**Marking**: `[x]` = the current spec satisfies the condition. `[ ]` = it does not yet. Evidence for G1 review, not approval.

## Checks
- [x] CHK001 Each `covered` area is covered by the requirements it names. (readiness table)
- [ ] CHK002 Applicable performance targets are measurable. (performance, NFR-001, OD-003)
```

**Readiness result** (the spec's G1 Record): `NOT READY` if any box is `[ ]`, any Open Decision is `OPEN`, or any conflict is `OPEN`. `READY FOR G1 REVIEW` only when none remain. Decided conflicts and postponed decisions are listed under *Awaiting G1 confirmation*: they do not block review, and **G1 approval is a human decision the agent never records.**

## 6. Conflicts with existing contracts

**If the requirement cannot be delivered as written while obeying an existing rule** (a constraint, ADR, approved decision, `PD-*` direction, proposed standard or KB contract), record a contract conflict. The developer chooses: **keep the rule** (and change the requirement), **make an exception** for this feature, or **change the rule**. No separate expert approves it, and never invent an approver.

**Conflict or extra work?** If the requirement can be delivered as written, but obeying the rule adds work, review or documentation (an API review, a migration note, a test, a KB update), it is an **obligation**, not a conflict. It gets no `CON` row and does not block G1. Write it under *Planning notes* with the prefix `Obligation:`. If meeting it changes behavior, defaults, compatibility or acceptance (for example a migration path users must be told about), that part is a requirement: write the FR or NFR and, if its value is unknown, an Open Decision. A provider's "do whatever the rules require" does not turn approval or paperwork into a requirement. When it is unclear whether a rule contradicts or only adds work, say which and ask once; do not default to a conflict.

1. **Identify and cite** the new requirement and the existing rule (ID and source).
2. **Say the rule's status**: Approved, Proposed or Unconfirmed (section 3). If only part of a document is approved, say which part.
3. **Explain in plain words** what each side would force, and what changes in acceptance, compatibility or risk.
4. **The developer decides**, with the three choices above. For an Approved rule, deviating needs an explicit exception. For a Proposed rule, the developer decides too: keep it or change it.
5. **Record** it in *Contract Conflicts*: requirement, rule and status, the conflict in one line, options, the developer's choice and reason (`PROVIDER`) with the date and who chose, status, and whether the KB or an ADR needs updating. Keep the matching Open Decision until it is decided. Judge the reason (section 4, *Rationale quality*) before writing `DECIDED`.
6. **Status**: `OPEN` (no choice yet, or the reason is not sufficient) → `DECIDED` (the developer chose and gave a sufficient reason; confirmation at G1 pending). Only a person confirms a conflict at G1. **The agent never writes `G1-CONFIRMED`.** `WITHDRAWN` (the requirement no longer causes the conflict; the row is kept, and its choice column says what changed).

A conflict about what the feature must do is decided during requirements and confirmed at G1. A conflict that only comes from a proposed technical solution belongs to the Plan stage: note it under *Planning notes*. A material conflict found after a gate sends the affected document back to that gate.

The *Contract Conflicts* table and the decision records stay in `spec.md`, so the planner and the reviewer see each deviation and each "KB or ADR update needed" flag. The change that owns the KB or ADR updates it, not Specify or Clarify.
