"""Workflow-control checks on the G1 (spec + checklist) and G2 (plan + test plan) artifacts.

Scripts enforce transitions, ownership and approval conditions; agents assess engineering content (rubric, checklist, self-review);
humans decide and approve. So this module reads only a few control records: the readiness result, the open-blockers line, the status
columns of the Open Decisions / Contract Conflicts / Human Decisions tables, open readiness rows, checklist boxes, `[NEEDS CLARIFICATION]`
markers, and the feedback entries. A control record it cannot read stops the gate. It does not check other section layout, references,
traceability or matrix contents.

Once a spec says it is ready, and again before approval, G1 also checks that nothing was closed by a word alone: every readiness area is
filled in, an answered Open Decision or a settled conflict says what, who and when, a postponed one says why, by whom and when, and every assumption line
can be read.

Two strengths: lenient (after a session: a valid incomplete outcome is accepted) and strict (before approval: ready and nothing open)."""
from __future__ import annotations

import os
import re

from . import docs, questions
from .common import Fail

G1_OUTCOMES = ("READY FOR G1 REVIEW", "NOT READY")
G2_OUTCOMES = ("BLOCKED — REQUIREMENTS CLARIFICATION", "DRAFT — NEEDS REVIEW", "READY FOR G2 REVIEW")
TASKS_OUTCOMES = ("BLOCKED — UPSTREAM FEEDBACK", "DRAFT — NEEDS REVIEW", "READY FOR ANALYSIS")
ANALYSIS_OUTCOMES = ("BLOCKED — MATERIAL FINDINGS", "DRAFT — ANALYSIS INCOMPLETE", "READY FOR G3 REVIEW")
PLAIN_NONE_RE = re.compile(r"^none\.?$", re.I)
NONE_LIKE_RE = re.compile(r"^(none\b|n/a\b|no\b|nothing\b|[-—–]|$)", re.I)
CONFLICT_STATUS_RE = re.compile(r"^(OPEN|DECIDED|G1-CONFIRMED|WITHDRAWN)(?![\w-])", re.I)  # the rulebook's list (section 6)
NOTHING_RE = re.compile(r"^(|none|none found|none yet|not yet|n/?a|tbd|pending|unassigned|unconfirmed|-+|—|–|\.\.\.|\[.*\])\.?$", re.I)  # a cell that says nothing
AREA_STATUSES = ("covered", "open", "not applicable")
DEFERRAL_COLUMNS = ("reason", "risk", "owner", "accepted by", "date")  # how the headings of `Accepted Risks and Deferrals` start
NOT_A_PERSON = ("agent", "the agent")
NEVER_INVENT = "Never make up a name, a date or a decision: if nobody decided, set it back to OPEN."


class Report(object):
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, code, message, artifact=None):
        self.errors.append((code, message, artifact))

    def warn(self, code, message, artifact=None):
        self.warnings.append((code, message, artifact))

    @property
    def ok(self):
        return not self.errors

    def as_dict(self):
        return {"ok": self.ok, "errors": [list(e) for e in self.errors], "warnings": [list(w) for w in self.warnings]}

    def raise_if_failed(self, title, next_action):
        if self.errors:
            affected = sorted({e[2] for e in self.errors if e[2]})
            reason = "".join("\n    - [%s] %s" % (c, m) for c, m, _a in self.errors[:12])
            if len(self.errors) > 12:
                reason += "\n    - and %d more" % (len(self.errors) - 12)
            fail = Fail(title, reason, affected, next_action)
            fail.problems = [m for _c, m, _a in self.errors[:12]]
            raise fail


def _present(feature, name):
    return os.path.isfile(feature.path(name)) and os.path.getsize(feature.path(name)) > 0


def _legacy_approval(text, report, artifact):
    for number, line in enumerate(docs.clean(text).split("\n"), 1):
        if re.match(r"^\s*[-*]\s+\*\*Approval\*\*\s*:", line):
            report.error("LEGACY_APPROVAL", "line %d has an Approval field. Approval lives only in the git approval tag; "
                         "an agent-written APPROVED value is not valid. Delete the line." % number, artifact)


def _single(text, name, report, artifact):
    values = docs.record_field(text, name)
    if len(values) > 1:
        report.error("DUPLICATE_FIELD", "record field %r appears %d times; keep one" % (name, len(values)), artifact)
    return values[0].strip() if values else None


def _outcome(text, outcomes, report, artifact):
    """The recognizable stage outcome: `- **Readiness result**: <outcome>. Reasons: ...`."""
    value = _single(text, "Readiness result", report, artifact) or ""
    outcome = next((o for o in outcomes if value.startswith(o)), None)
    if outcome is None:
        report.error("NO_OUTCOME", "no recognizable result. The record needs a line `- **Readiness result**: <%s>. Reasons: ...` (got %r)"
                     % (" | ".join(outcomes), value[:60]), artifact)
    return outcome, value


def _open_blockers(text, report, artifact, strict):
    """The `Open blockers` line. Only a plain `none` is none; "none except X" is unreadable and stops. A list of blockers is normal while
    work goes on and stops approval. Returns "none", "listed", "unclear" or None (no such line)."""
    found = [(number, docs.plain(m.group(1))) for number, line in enumerate(docs.uncomment(text).split("\n"), 1)
             for m in [re.match(r"^\s*[-*]\s+\*\*Open blockers\*\*\s*:(.*)$", line)] if m]
    if not found:
        return None
    if len(found) > 1:
        report.error("DUPLICATE_FIELD", "lines %s: record field 'Open blockers' appears %d times; keep one" % (", ".join(str(n) for n, _v in found), len(found)), artifact)
    number, value = found[0]
    if PLAIN_NONE_RE.match(value):
        return "none"
    if NONE_LIKE_RE.match(value):
        report.error("BLOCKERS_LINE", "line %d: Open blockers says %r. Write exactly `none`, or list the IDs that still block." % (number, value[:80]), artifact)
        return "unclear"
    if strict:
        report.error("UNRESOLVED", "line %d: Open blockers still lists %r. It must say `none` before approval." % (number, value[:80]), artifact)
    return "listed"


def _register(body, title, prefix, report, artifact, required=True):
    """The rows of one control table, with everything that cannot be read reported."""
    found = docs.section_lines(body, title)
    if not found and required:
        report.error("MISSING_SECTION", "the section `## %s` is missing or renamed. Add it back with exactly that heading; write `none found` inside if there is nothing." % title, artifact)
    rows, problems = docs.register_rows(found, prefix)
    for number, message in problems:
        report.error("UNREADABLE_ROW", "line %d: %s" % (number, message), artifact)
    return rows


def _open_areas(body, accepted):
    """Readiness rows marked `open` (or the older `CLARIFY`). An open row blocks unless every open decision it names was accepted as a risk."""
    blockers = []
    tables_found, _orphans = docs.numbered_rows(docs.section_lines(body, "Requirements Readiness Assessment"))
    for header, rows in tables_found:
        column = next((i for i, h in enumerate(header) if "status" in h.lower()), None)
        for number, cells in rows:
            values = [docs.plain(c).lower() for c in cells]
            marked = column is not None and len(values) > column and re.match(r"(open|clarify)\b", values[column])
            if not (marked or any(v in ("open", "clarify") for v in values[1:])):
                continue
            named = re.findall(r"\bOD-\d+", " ".join(cells))
            if not named or any(n not in accepted for n in named):
                blockers.append("line %d: area %s is still open (%s)" % (number, docs.plain(cells[0]), ", ".join(named) or "it names no open decision"))
    return blockers


# ---------------------------------------------------------------- G1

def written(cell):
    """True when a table cell says something: not empty, not `None`, not a placeholder."""
    return not NOTHING_RE.match(docs.plain(cell or ""))


def deferrals(body):
    """The rows of `Accepted Risks and Deferrals` by the ID in their first column: {id: [(line, {heading: cell})]}."""
    found = {}
    for header, rows in docs.numbered_rows(docs.section_lines(body, "Accepted Risks and Deferrals"))[0]:
        names = [docs.plain(h).lower() for h in header]
        for number, cells in rows:
            if cells:
                found.setdefault(docs.plain(cells[0]), []).append((number, dict(zip(names, cells))))
    return found


def _cell(cells, start):
    return next((value for name, value in cells.items() if name.startswith(start)), "")


def _area_problems(body, report, artifact):
    """Every area of the question list has a row, a known status and a filled last column; `covered` names a requirement."""
    tables_found = docs.numbered_rows(docs.section_lines(body, "Requirements Readiness Assessment"))[0]
    rows = [(number, header, cells) for header, body_rows in tables_found for number, cells in body_rows if cells]
    if not rows:
        report.error("AREA_MISSING", "the readiness table is missing or has no rows. Add one row for each area of the question list.", artifact)
        return
    for area in [a["id"] for a in questions.areas()]:
        mine = [r for r in rows if docs.plain(r[2][0]).lower() == area]
        if not mine:
            report.error("AREA_MISSING", "the readiness table has no row for the area %r. Add it." % area, artifact)
        for number, header, cells in mine:
            column = next((i for i, h in enumerate(header) if "status" in h.lower()), None)
            status = docs.plain(cells[column]).lower() if column is not None and len(cells) > column else ""
            if len(cells) > len(header):
                report.error("AREA_ROW", "line %d: the row of area %s has more cells than the table has columns. Remove the extra `|`." % (number, area), artifact)
            elif status not in AREA_STATUSES:
                report.error("AREA_STATUS", "line %d: area %s has status %r. Use covered, open or not applicable." % (number, area, status[:30]), artifact)
            elif len(cells) < len(header) or not written(cells[-1]):
                report.error("AREA_EMPTY", "line %d: area %s is %s but its last column is empty or says None. Name the requirement or the open decision, "
                             "or give the reason." % (number, area, status), artifact)
            elif status == "covered" and not re.search(r"\b(FR|NFR|AC)-\d+", cells[-1]):
                report.error("AREA_REFS", "line %d: area %s says covered but names no FR, NFR or AC. Name one, or mark the area open." % (number, area), artifact)


def _settled_problems(body, report, artifact):
    """A status other than OPEN must say how the point was settled. Otherwise one word would close it."""
    for row in docs.register_rows(docs.section_lines(body, "Open Decisions"), "OD")[0]:
        status = (row["status"] or "").upper()
        word = next((w for w in ("ANSWERED", "WITHDRAWN", "SUPERSEDED") if status.startswith(w)), None)
        if word and not written(_cell(row["cells"], "answer")):
            report.error("ANSWER_MISSING", "line %d: %s is %s but its `Answer, answerer, date` column is empty or says None. Do not invent an answer: "
                         "if there is none, set it back to OPEN." % (row["line"], row["id"], word), artifact)
        elif word == "ANSWERED":
            lacking = docs.settled_lacks(_cell(row["cells"], "answer"), person=True)
            if lacking:
                report.error("SETTLED_INCOMPLETE", "line %d: %s is ANSWERED but its `Answer, answerer, date` column does not say %s. Write `2026-01-31, "
                             "<name>: <their answer>`. %s" % (row["line"], row["id"], ", ".join(lacking), NEVER_INVENT), artifact)
    for row in docs.register_rows(docs.section_lines(body, "Contract Conflicts"), "CON")[0]:
        match = CONFLICT_STATUS_RE.match(row["status"] or "")
        if not match or match.group(1).upper() == "OPEN":
            continue
        choice = next((value for name, value in row["cells"].items() if "choice" in name), "")
        if written(choice) and match.group(1).upper() != "WITHDRAWN":
            lacking = docs.settled_lacks(choice, person=True)
            if lacking:
                report.error("SETTLED_INCOMPLETE", "line %d: conflict %s is %s but its choice column does not say %s. Write `2026-01-31, <name>: <what was "
                             "chosen and why>`. %s" % (row["line"], row["id"], match.group(1).upper(), ", ".join(lacking), NEVER_INVENT), artifact)
        if not written(choice):
            report.error("CHOICE_MISSING", "line %d: conflict %s is %s but its `Developer's choice and rationale` column is empty or says None. Do not invent "
                         "a choice or a reason: if nobody chose, set it back to OPEN." % (row["line"], row["id"], match.group(1).upper()), artifact)


def _deferral_problems(body, report, artifact):
    """A postponed decision has a row that says why, at what risk, who owns it, who accepted it and when."""
    rows = deferrals(body)
    never = "Do not make up a name or a date: if nobody accepted it, set it back to OPEN."
    for decision in docs.register_rows(docs.section_lines(body, "Open Decisions"), "OD")[0]:
        if not (decision["status"] or "").upper().startswith("ACCEPTED"):
            continue
        key = decision["id"]
        if key not in rows:
            report.error("DEFERRAL_MISSING", "line %d: %s is ACCEPTED-DEFERRAL but `Accepted Risks and Deferrals` has no row that starts with %s. Add one with "
                         "the reason, risk, owner, who accepted it and the date. %s" % (decision["line"], key, key, never), artifact)
        for number, cells in rows.get(key, []):
            lacking = []
            for name in DEFERRAL_COLUMNS:
                value = _cell(cells, name)
                if not written(value) or (name == "accepted by" and docs.plain(value).lower() in NOT_A_PERSON):
                    lacking.append(name)
                elif name == "date" and not re.search(r"\d{4}-\d{2}-\d{2}", value):
                    lacking.append("date (write it as 2026-12-27)")
            if lacking:
                report.error("DEFERRAL_INCOMPLETE", "line %d: the postponed decision %s lacks: %s. %s" % (number, key, ", ".join(lacking), never), artifact)


def _assumption_problems(body, report, artifact):
    """Every line under `Assumptions` has an ID and a kind, so the approval screen can show it with its \"If false\"."""
    for number, raw in docs.entries(docs.section_lines(body, "Assumptions")):
        plain = docs.plain(raw)
        if not docs.NOTHING_LINE_RE.match(plain) and not docs.ASSUMPTION_RE.match(plain):
            report.error("ASSUMPTION_UNREADABLE", "line %d: cannot read this line under `Assumptions`: %r. Write `- A-001 (`ASSUMED` or `REC`): <text>. "
                         "Why: ... If false: ...`, or `None`." % (number, raw[:70]), artifact)


def g1_blockers(spec_text, items, report, artifact):
    """What keeps G1 from approval, computed from the explicit control records only. Records that cannot be read are errors in `report`."""
    body = docs.uncomment(spec_text)
    od = _register(body, "Open Decisions", "OD", report, artifact)
    con = _register(body, "Contract Conflicts", "CON", report, artifact)
    blockers, accepted = [], set()
    for row in od:
        key, status = row["id"], (row["status"] or "").upper()
        if status.startswith("OPEN"):
            blockers.append("%s is OPEN" % key)
        elif not status.startswith(("ANSWERED", "ACCEPTED", "WITHDRAWN", "SUPERSEDED")):
            blockers.append("%s has unrecognized status %r (use OPEN, ANSWERED, ACCEPTED-DEFERRAL or WITHDRAWN)" % (key, status[:30]))
        if status.startswith("ACCEPTED"):
            accepted.add(key)
    for row in con:
        if row["status"] is None:
            continue  # already reported: no Status column
        match = CONFLICT_STATUS_RE.match(row["status"])
        if not match:
            report.error("CONFLICT_STATUS", "line %d: conflict %s has status %r. Use OPEN, DECIDED, G1-CONFIRMED or WITHDRAWN." % (row["line"], row["id"], row["status"][:30]), artifact)
        elif match.group(1).upper() == "OPEN":
            blockers.append("%s is OPEN" % row["id"])
    blockers += _open_areas(body, accepted)
    blockers += ["%s unchecked" % cid for done, cid in items if not done]
    for number, line in enumerate(docs.clean(spec_text).split("\n"), 1):
        if "[NEEDS CLARIFICATION" in line:
            refs = re.findall(r"OD-\d+", line)
            if not refs or any(r not in accepted for r in refs):
                blockers.append("[NEEDS CLARIFICATION] marker on line %d" % number)
    return blockers


def validate_g1(feature, strict=False):
    report = Report()
    spec_rel, chk_rel = feature.relpath("spec.md"), feature.relpath("checklists/requirements.md")
    if not _present(feature, "spec.md"):
        report.error("MISSING_ARTIFACT", "spec.md is missing or empty", spec_rel)
        return report, {}
    text = docs.read_text(feature.path("spec.md"))
    if docs.is_untouched_spec(text):
        report.error("TEMPLATE_UNTOUCHED", "spec.md is still the unwritten template (no requirement and no readiness result)", spec_rel)
        return report, {"untouched": True, "readiness": "", "blockers": [], "open_decisions": [], "checklist": "0/0"}
    _legacy_approval(text, report, spec_rel)
    outcome, readiness = _outcome(text, G1_OUTCOMES, report, spec_rel)
    _open_blockers(text, report, spec_rel, strict)
    items = []
    if not _present(feature, "checklists/requirements.md"):
        report.error("MISSING_ARTIFACT", "checklists/requirements.md is missing or empty", chk_rel)
    else:
        items = docs.checkbox_items(docs.read_text(feature.path("checklists/requirements.md")))
    blockers = g1_blockers(text, items, report, spec_rel)
    ready = outcome == G1_OUTCOMES[0]
    if ready or strict:  # unfinished work may have gaps
        body = docs.uncomment(text)
        _area_problems(body, report, spec_rel)
        _settled_problems(body, report, spec_rel)
        _deferral_problems(body, report, spec_rel)
        _assumption_problems(body, report, spec_rel)
    if not re.search(r"\*\*N?FR-\d", docs.clean(text)):
        report.warn("NO_REQUIREMENTS", "no **FR-nnn** requirement found", spec_rel)
    if not items and not report.errors:
        report.warn("CHECKLIST_EMPTY", "the checklist has no CHKnnn checkbox items", chk_rel)
    if ready and blockers and not strict:
        report.warn("READY_CLAIM", "the record says READY but: " + "; ".join(blockers[:6]), spec_rel)
    if outcome == G1_OUTCOMES[1] and not blockers:
        report.warn("NOT_READY_WITHOUT_BLOCKER", "the record says NOT READY but no blocker is recorded in the control records", spec_rel)
    if strict:
        if not ready:
            report.error("NOT_READY", "G1 is not READY FOR G1 REVIEW (result: %s)" % (readiness[:60] or "missing"), spec_rel)
        if not items and os.path.isfile(feature.path("checklists/requirements.md")):
            report.error("CHECKLIST_EMPTY", "the checklist has no CHKnnn checkbox items", chk_rel)
        for blocker in blockers[:8]:
            report.error("UNRESOLVED", blocker, spec_rel)
        if len(blockers) > 8:
            report.error("UNRESOLVED", "and %d more open items" % (len(blockers) - 8), spec_rel)
    open_od = [b.split(" ")[0] for b in blockers if re.match(r"^OD-\d+ ", b)]
    return report, {"readiness": readiness, "blockers": blockers, "open_decisions": open_od,
                    "checklist": "%d/%d" % (sum(1 for d, _c in items if d), len(items))}


# ---------------------------------------------------------------- G2

STAGE_WORDS = (("requirement", "requirements"), ("design", "design"), ("verif", "verification"), ("test", "verification"), ("task", "tasks"))
STAGE_RANK = {"requirements": 1, "design": 2, "verification": 2, "tasks": 3}


def stage_of(value):
    """Normalise a `Responsible stage` value to requirements, design, verification or tasks (None when unreadable)."""
    low = (value or "").strip().lower().lstrip("*_` ")
    return next((name for word, name in STAGE_WORDS if low.startswith(word)), None)


def feedback_entries(text, prefix, section):
    """Entries `### PREFIX-nn: title` with `- **Status**: OPEN | RESOLVED (...)`, optional `Severity` and `Responsible stage`, at any heading
    level. Returns (entries, [(line, problem)]): a heading in the feedback section that names an entry but cannot be read is a problem."""
    body = docs.uncomment(text)
    lines = body.split("\n")
    marks = docs.headings(body)
    inside = {number for number, _line in docs.section_lines(body, section)}
    start_re = re.compile(r"^(%s-\d+)\b\]?[\s:.—–-]*(.*)$" % prefix)
    out, problems, read_until = [], [], 0
    for index, (level, title, number) in enumerate(marks):
        name = docs.plain(title).lstrip("[ ")
        match = start_re.match(name)
        if not match:
            if number in inside and number > read_until and re.search(r"\b%s-\d+" % prefix, name):
                problems.append((number, "cannot read the feedback heading %r. Write `### %s-nn: title`." % (title[:60], prefix)))
            continue
        read_until = next((n - 1 for later, t, n in marks[index + 1:] if later <= level or start_re.match(docs.plain(t).lstrip("[ "))), len(lines))
        fields = {k: docs.plain(v[0]) for k, v in docs.record_fields("\n".join(lines[number:read_until])).items()}
        written_status = fields.get("Status", "")
        status = written_status.upper()
        if match.group(2).startswith("["):  # the template's unfilled example
            continue
        out.append({"id": match.group(1), "line": number, "title": match.group(2).strip(), "status": status, "status_text": written_status,
                    "severity": fields.get("Severity", "").upper(),
                    "stage_text": fields.get("Responsible stage", ""), "stage": stage_of(fields.get("Responsible stage", "")),
                    "question": fields.get("Question or decision needed", "")})
    return out, problems


def rf_entries(text):
    """Requirements Feedback entries of plan.md (RF-nn). They always concern requirements."""
    entries, problems = feedback_entries(text, "RF", "Requirements Feedback")
    for e in entries:
        e["stage"] = "requirements"
    return entries, problems


def tf_entries(text):
    """Upstream Feedback entries of tasks.md (TF-nn); responsible stage requirements, design or verification."""
    return feedback_entries(text, "TF", "Upstream Feedback")


def af_entries(text):
    """Findings of analysis.md (AF-nn)."""
    return feedback_entries(text, "AF", "Findings")


def _settled(report, artifact, line, subject, rest, word, person=False, what_elsewhere=False):
    """Report a DECIDED, RESOLVED or HUMAN-DECIDED entry that does not say the date, who and what."""
    lacking = docs.settled_lacks(rest, person, what_elsewhere)
    if lacking:
        form = "%s (<name>, 2026-01-31)" % word if what_elsewhere else "%s (2026-01-31, <%s>: <%s>)" % (
            word, "name" if person else "who", "what was chosen" if person else "what changed")
        report.error("SETTLED_INCOMPLETE", "line %d: %s is %s but does not say %s. Write `%s`. %s"
                     % (line, subject, word, ", ".join(lacking), form, NEVER_INVENT), artifact)


def _after(status, word):
    """What follows the status word, or None when the status is another one."""
    match = re.match(r"%s(?![\w-])" % word, status, re.I)
    return status[match.end():] if match else None


def _plan_settled_problems(body, report, artifact):
    """Once the plan says it is ready: each human decision says the date, a person and what, and each `Verified` assumption names its proof."""
    for row in docs.register_rows(docs.section_lines(body, "Human Decisions Required"), "HD")[0]:
        rest = _after(row["status"] or "", "DECIDED")
        if rest is not None:
            _settled(report, artifact, row["line"], "human decision %s" % row["id"], rest, "DECIDED", person=True)
    for header, rows in docs.numbered_rows(docs.section_lines(body, "Design Decisions"))[0]:
        for number, cells in rows:
            for cell in cells:
                rest = _after(docs.plain(cell), "HUMAN-DECIDED")
                if rest is not None:
                    _settled(report, artifact, number, "design decision %s" % (docs.plain(cells[0]) or "(no ID)"), rest, "HUMAN-DECIDED",
                             person=True, what_elsewhere=True)
    for header, rows in docs.numbered_rows(docs.section_lines(body, "Assumptions Relied On"))[0]:
        names = [docs.plain(h).lower() for h in header]
        status_at = next((i for i, h in enumerate(names) if "status" in h), None)
        proof_at = next((i for i, h in enumerate(names) if h.startswith("evidence")), None)
        for number, cells in rows:
            if status_at is None or len(cells) <= status_at or _after(docs.plain(cells[status_at]), "Verified") is None:
                continue
            if proof_at is None or len(cells) <= proof_at or not docs.proof_written(cells[proof_at]):
                report.error("UNPROVEN_ASSUMPTION", "line %d: %s is marked Verified but its evidence column does not say what proves it. Name the research "
                             "row (E-01), the source line (`file:lines`), test file or ADR, or mark it Unverified and the plan DRAFT. A knowledge base entry or a "
                             "Markdown document does not prove it."
                             % (number, docs.plain(cells[0]) or "an assumption"), artifact)


def validate_g2(feature, strict=False, spec_ids=None):
    """Lenient: plan.md exists, carries a recognizable outcome, and its feedback records are readable. A blocked or draft plan is a valid result;
    technical sections and test-plan.md may be incomplete. Strict (before approval): ready, nothing open, both mandatory artifacts present.
    Once the plan says it is ready, and before approval: every settled entry says the date, who and what, every `Verified` assumption names
    its proof, and every requirement id of the spec is written in the plan or the test plan."""
    report = Report()
    plan_rel, tp_rel = feature.relpath("plan.md"), feature.relpath("test-plan.md")
    if not _present(feature, "plan.md"):
        report.error("MISSING_ARTIFACT", "plan.md is missing or empty", plan_rel)
        return report, {}
    plan = docs.read_text(feature.path("plan.md"))
    _legacy_approval(plan, report, plan_rel)
    outcome, _readiness = _outcome(plan, G2_OUTCOMES, report, plan_rel)
    blockers_line = _open_blockers(plan, report, plan_rel, strict)
    rfs, problems = rf_entries(plan)
    _heading_problems(problems, report, plan_rel)
    open_rf = [r for r in rfs if r["status"].startswith("OPEN")]
    for r in rfs:
        if not (r["status"].startswith("OPEN") or r["status"].startswith("RESOLVED")):
            report.error("RF_STATUS", "line %d: %s has status %r; use `OPEN` or `RESOLVED (<date>, <who>: what the spec now says)`" % (r["line"], r["id"], r["status"][:40]), plan_rel)
    if outcome == G2_OUTCOMES[0] and not open_rf:
        report.error("BLOCKED_WITHOUT_FEEDBACK", "the outcome is BLOCKED but no `### RF-nn` entry with `Status: OPEN` is recorded, so clarification has nothing to read", plan_rel)
    open_hd = []
    for row in _register(docs.uncomment(plan), "Human Decisions Required", "HD", report, plan_rel, required=False):
        status = row["status"] or ""
        if re.match(r"DECIDED(?![\w-])", status, re.I):
            continue
        if re.match(r"WITHDRAWN(?![\w-])", status, re.I):
            if re.search(r"\w", status[len("WITHDRAWN"):]):
                continue
            report.error("DECISION_STATUS", "line %d: human decision %s is WITHDRAWN without a reason. Write `WITHDRAWN (why)`." % (row["line"], row["id"]), plan_rel)
        open_hd.append(row["id"])
    ready = outcome == G2_OUTCOMES[2]
    if open_rf and outcome not in (None, G2_OUTCOMES[0]) and not strict:
        report.warn("FEEDBACK_OUTCOME", "%s is OPEN but the outcome is not BLOCKED" % ", ".join(r["id"] for r in open_rf), plan_rel)
    if ready and (open_hd or blockers_line == "listed") and not strict:
        report.warn("READY_CLAIM", "the record says READY but decisions or blockers are open", plan_rel)
    if ready or strict:
        _plan_settled_problems(docs.uncomment(plan), report, plan_rel)
        for r in rfs:
            rest = _after(r["status_text"], "RESOLVED")
            if rest is not None:
                _settled(report, plan_rel, r["line"], r["id"], rest, "RESOLVED")
    spec_ids = spec_ids_of(feature) if spec_ids is None else spec_ids
    if outcome is not None and outcome != G2_OUTCOMES[0]:
        texts = [plan] + ([docs.read_text(feature.path("test-plan.md"))] if _present(feature, "test-plan.md") else [])
        _traceability(report, plan_rel, spec_ids, texts, "the plan and test plan never mention %s. Give each a design part and a test, or a named gap, "
                      "and write each ID (a range does not count)", ready or strict)
    if strict:
        if not _present(feature, "test-plan.md"):
            report.error("MISSING_ARTIFACT", "test-plan.md is missing or empty", tp_rel)
        else:
            _legacy_approval(docs.read_text(feature.path("test-plan.md")), report, tp_rel)
        if not ready:
            report.error("NOT_READY", "G2 is not READY FOR G2 REVIEW (outcome: %s)" % (outcome or "missing"), plan_rel)
        if open_rf:
            report.error("OPEN_FEEDBACK", "requirements feedback is OPEN: " + ", ".join(r["id"] for r in open_rf), plan_rel)
        if open_hd:
            report.error("OPEN_DECISION", "human decisions still open: %s. Each needs `DECIDED (<date>, <name>: what was chosen)` or `WITHDRAWN (why)`." % ", ".join(open_hd), plan_rel)
    return report, {"outcome": outcome, "open_rf": [r["id"] + ": " + r["title"] for r in open_rf], "open_decisions": open_hd}


# ---------------------------------------------------------------- G3 (Tasks, Analyze)

TASK_ITEM_RE = re.compile(r"^\s*[-*]\s+\[[ xX]\]\s+T\d+", re.M)


def _heading_problems(problems, report, artifact):
    for number, message in problems:
        report.error("FEEDBACK_HEADING", "line %d: %s" % (number, message), artifact)


def _check_entries(entries, report, artifact, allowed_stages, severity=False, settled=False):
    for e in entries:
        if not (e["status"].startswith("OPEN") or e["status"].startswith("RESOLVED")):
            report.error("FEEDBACK_STATUS", "line %d: %s has status %r; use `OPEN` or `RESOLVED (<date>, <who>: what changed)`" % (e["line"], e["id"], e["status"][:40]), artifact)
        if e["stage"] not in allowed_stages:
            report.error("FEEDBACK_STAGE", "%s has Responsible stage %r; use one of: %s" % (e["id"], e["stage_text"][:30], ", ".join(sorted(allowed_stages))), artifact)
        rest = _after(e["status_text"], "RESOLVED") if settled else None
        if rest is not None:
            _settled(report, artifact, e["line"], e["id"], rest, "RESOLVED")
        if severity and e["severity"] not in ("MATERIAL", "ADVISORY"):
            report.error("FEEDBACK_SEVERITY", "%s has Severity %r; use MATERIAL or ADVISORY" % (e["id"], e["severity"][:20]), artifact)
    ids = [e["id"] for e in entries]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        report.error("DUPLICATE_ID", "%s appears more than once" % dup, artifact)


def _traceability(report, artifact, spec_ids, texts, said, stop):
    """Every requirement id of the spec is written somewhere in these documents. `said` has a %s for the missing ids; without `stop` it only warns."""
    mentioned = set(re.findall(r"\bN?FR-\d{3}[a-z]*\b", "\n".join(docs.uncomment(t) for t in texts)))
    missing = sorted(set(spec_ids) - mentioned)
    if missing and stop:
        report.error("TRACEABILITY", said % ", ".join(missing), artifact)
    elif missing:
        report.warn("TRACEABILITY", "advisory: " + said % ", ".join(missing), artifact)


def _unfilled(report, artifact, name, text):
    """An unfilled form is not a document: nothing else in it is read."""
    if not docs.is_untouched_form(name, text):
        return False
    report.error("TEMPLATE_UNTOUCHED", "%s is still the unfilled form: its title and its result are not filled in" % name, artifact)
    return True


def validate_tasks(feature, strict=False):
    """tasks.md: recognizable outcome and readable upstream feedback after the session; ready, no open feedback and at least one task item before analysis.
    Once the list says it is ready, and before approval, every requirement id of the spec is written in it."""
    report = Report()
    rel = feature.relpath("tasks.md")
    if not _present(feature, "tasks.md"):
        report.error("MISSING_ARTIFACT", "tasks.md is missing or empty", rel)
        return report, {}
    text = docs.read_text(feature.path("tasks.md"))
    if _unfilled(report, rel, "tasks.md", text):
        return report, {}
    _legacy_approval(text, report, rel)
    outcome, _readiness = _outcome(text, TASKS_OUTCOMES, report, rel)
    _open_blockers(text, report, rel, strict)
    entries, problems = tf_entries(text)
    _heading_problems(problems, report, rel)
    _check_entries(entries, report, rel, {"requirements", "design", "verification"}, settled=strict or outcome == TASKS_OUTCOMES[2])
    open_tf = [e for e in entries if e["status"].startswith("OPEN")]
    items = len(TASK_ITEM_RE.findall(docs.clean(text)))
    if outcome == TASKS_OUTCOMES[0] and not open_tf:
        report.error("BLOCKED_WITHOUT_FEEDBACK", "the outcome is BLOCKED but no `### TF-nn` entry with `Status: OPEN` is recorded, so the receiving stage has nothing to read", rel)
    if open_tf and outcome not in (None, TASKS_OUTCOMES[0]) and not strict:
        report.warn("FEEDBACK_OUTCOME", "%s is OPEN but the outcome is not BLOCKED" % ", ".join(e["id"] for e in open_tf), rel)
    if not items and outcome not in (None, TASKS_OUTCOMES[0]):
        report.warn("NO_TASKS", "no `- [ ] Tnnn` task item found", rel)
    if outcome is not None and outcome != TASKS_OUTCOMES[0]:
        _traceability(report, rel, spec_ids_of(feature), [text], "the task list never mentions %s. Give each a task, or list it under `Requirements with "
                      "no task` with the reason, and write each ID (a range does not count)", strict or outcome == TASKS_OUTCOMES[2])
    if strict:
        if outcome != TASKS_OUTCOMES[2]:
            report.error("NOT_READY", "tasks are not READY FOR ANALYSIS (outcome: %s)" % (outcome or "missing"), rel)
        if open_tf:
            report.error("OPEN_FEEDBACK", "upstream feedback is OPEN: " + ", ".join(e["id"] for e in open_tf), rel)
        if not items:
            report.error("NO_TASKS", "tasks.md has no `- [ ] Tnnn` task item", rel)
    return report, {"outcome": outcome, "open_feedback": [(e["id"], e["title"], e["stage"]) for e in open_tf], "tasks": items}


def validate_analysis(feature, strict=False):
    """analysis.md: recognizable outcome and readable findings after the session; ready and no open material finding before G3 approval."""
    report = Report()
    rel = feature.relpath("analysis.md")
    if not _present(feature, "analysis.md"):
        report.error("MISSING_ARTIFACT", "analysis.md is missing or empty", rel)
        return report, {}
    text = docs.read_text(feature.path("analysis.md"))
    if _unfilled(report, rel, "analysis.md", text):
        return report, {}
    _legacy_approval(text, report, rel)
    outcome, _readiness = _outcome(text, ANALYSIS_OUTCOMES, report, rel)
    _open_blockers(text, report, rel, strict)
    entries, problems = af_entries(text)
    _heading_problems(problems, report, rel)
    _check_entries(entries, report, rel, {"requirements", "design", "verification", "tasks"}, severity=True,
                   settled=strict or outcome == ANALYSIS_OUTCOMES[2])
    open_entries = [e for e in entries if e["status"].startswith("OPEN")]
    material = [e for e in open_entries if e["severity"] == "MATERIAL"]
    advisory = [e for e in open_entries if e["severity"] == "ADVISORY"]
    if outcome == ANALYSIS_OUTCOMES[0] and not material:
        report.error("BLOCKED_WITHOUT_FINDINGS", "the outcome is BLOCKED but no `### AF-nn` finding with `Status: OPEN` and `Severity: MATERIAL` is recorded, so no stage can be told what to fix", rel)
    if material and outcome not in (None, ANALYSIS_OUTCOMES[0]) and not strict:
        report.warn("FINDING_OUTCOME", "%s is an OPEN material finding but the outcome is not BLOCKED" % ", ".join(e["id"] for e in material), rel)
    if strict:
        if outcome != ANALYSIS_OUTCOMES[2]:
            report.error("NOT_READY", "analysis is not READY FOR G3 REVIEW (outcome: %s)" % (outcome or "missing"), rel)
        if material:
            report.error("OPEN_FINDING", "material findings are OPEN: " + ", ".join(e["id"] for e in material), rel)
    return report, {"outcome": outcome, "open_material": [(e["id"], e["title"], e["stage"]) for e in material],
                    "open_advisory": [(e["id"], e["title"], e["stage"]) for e in advisory]}


def earliest_stage(entries):
    """The earliest affected stage among (id, title, stage) tuples: requirements, then design/verification (planning), then tasks."""
    ranked = [(STAGE_RANK[stage], stage) for _i, _t, stage in entries if stage in STAGE_RANK]
    return min(ranked)[1] if ranked else None


def spec_ids_of(feature):
    """Requirement ids the spec defines (`**FR-001**`, `**NFR-002a**`)."""
    if not os.path.isfile(feature.path("spec.md")):
        return set()
    return set(re.findall(r"\*\*(N?FR-\d{3}[a-z]*)\*\*", docs.clean(docs.read_text(feature.path("spec.md")))))
