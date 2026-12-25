"""Workflow-control checks on the G1 (spec + checklist) and G2 (plan + test plan) artifacts.

Scripts enforce transitions, ownership and approval conditions; agents assess engineering content (rubric, checklist, self-review);
humans decide and approve. So this module reads only a few control records: the readiness result, the open-blockers line, the status
columns of the Open Decisions / Contract Conflicts / Human Decisions tables, checklist boxes, `[NEEDS CLARIFICATION]` markers, and
the Requirements Feedback entries. It does not check section layout, id formats, references, traceability or matrix contents.

Two strengths: lenient (after a session: a valid incomplete outcome is accepted) and strict (before approval: ready and nothing open)."""
from __future__ import annotations

import os
import re

from . import docs
from .common import Fail

G1_OUTCOMES = ("READY FOR G1 REVIEW", "NOT READY")
G2_OUTCOMES = ("BLOCKED — REQUIREMENTS CLARIFICATION", "DRAFT — NEEDS REVIEW", "READY FOR G2 REVIEW")
TASKS_OUTCOMES = ("BLOCKED — UPSTREAM FEEDBACK", "DRAFT — NEEDS REVIEW", "READY FOR ANALYSIS")
ANALYSIS_OUTCOMES = ("BLOCKED — MATERIAL FINDINGS", "DRAFT — ANALYSIS INCOMPLETE", "READY FOR G3 REVIEW")
NONE_RE = re.compile(r"^\W*(none|n/a|no blockers|nothing)\b", re.I)
EMPTY_VALUES = ("", "-", "—")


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
            reason = "; ".join("[%s] %s" % (c, m) for c, m, _a in self.errors[:12])
            if len(self.errors) > 12:
                reason += "; and %d more" % (len(self.errors) - 12)
            raise Fail(title, reason, affected, next_action)


def _is_none(value):
    return value is None or value.strip() in EMPTY_VALUES or bool(NONE_RE.match(value.strip()))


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


# ---------------------------------------------------------------- G1

def g1_blockers(spec_text, items):
    """What keeps G1 from approval, computed from the explicit control records only."""
    body = docs.clean(spec_text)
    od = docs.status_rows("\n".join(docs.sections(body, "Open Decisions")), "OD")
    con = docs.status_rows("\n".join(docs.sections(body, "Contract Conflicts")), "CON")
    blockers = []
    for key, status in od:
        status = status.upper()
        if status.startswith("OPEN"):
            blockers.append("%s is OPEN" % key)
        elif not status.startswith(("ANSWERED", "ACCEPTED", "WITHDRAWN", "SUPERSEDED")):
            blockers.append("%s has unrecognized status %r (use OPEN, ANSWERED, ACCEPTED-DEFERRAL or WITHDRAWN)" % (key, status[:30]))
    blockers += ["%s is OPEN" % key for key, status in con if status.upper().startswith("OPEN")]
    for table in docs.tables("\n".join(docs.sections(body, "Requirements Readiness Assessment"))):
        for row in table["rows"]:
            if row and any(cell.strip().upper() == "CLARIFY" for cell in row[1:]):
                blockers.append("readiness row %s is marked CLARIFY" % row[0])
    blockers += ["%s unchecked" % cid for done, cid in items if not done]
    deferred = {key for key, status in od if status.upper().startswith("ACCEPTED")}
    for number, line in enumerate(body.split("\n"), 1):
        if "[NEEDS CLARIFICATION" in line:
            refs = re.findall(r"OD-\d+", line)
            if not refs or any(r not in deferred for r in refs):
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
    open_blockers = _single(text, "Open blockers", report, spec_rel)
    items = []
    if not _present(feature, "checklists/requirements.md"):
        report.error("MISSING_ARTIFACT", "checklists/requirements.md is missing or empty", chk_rel)
    else:
        items = docs.checkbox_items(docs.read_text(feature.path("checklists/requirements.md")))
    blockers = g1_blockers(text, items)
    ready = outcome == G1_OUTCOMES[0]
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
        if blockers:
            report.error("UNRESOLVED", "unresolved: " + "; ".join(blockers[:8]) + ("; and %d more" % (len(blockers) - 8) if len(blockers) > 8 else ""), spec_rel)
        if open_blockers is not None and not _is_none(open_blockers):
            report.error("UNRESOLVED", "the record's Open blockers says %r" % open_blockers[:80], spec_rel)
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
    """Entries `### PREFIX-nn: title` of a feedback section with `- **Status**: OPEN | RESOLVED (...)`, optional `Severity` and `Responsible stage`.
    Returns (entries, section body)."""
    found = docs.sections(docs.clean(text), section)
    out = []
    if not found:
        return out, ""
    for block in re.split(r"(?m)^###\s+", found[0])[1:]:
        match = re.match(r"(%s-\d+)\b[\s:.—–-]*(.*)" % prefix, block.split("\n", 1)[0])
        if not match:
            continue
        if match.group(2).strip().startswith("["):  # an unfilled template placeholder, not an entry
            continue
        fields = docs.record_fields(block)
        out.append({"id": match.group(1), "title": match.group(2).strip(), "status": fields.get("Status", [""])[0].strip().upper(),
                    "severity": fields.get("Severity", [""])[0].strip().upper(),
                    "stage_text": fields.get("Responsible stage", [""])[0], "stage": stage_of(fields.get("Responsible stage", [""])[0]),
                    "question": fields.get("Question or decision needed", [""])[0]})
    return out, found[0]


def rf_entries(text):
    """Requirements Feedback entries of plan.md (RF-nn). They always concern requirements."""
    entries, body = feedback_entries(text, "RF", "Requirements Feedback")
    for e in entries:
        e["stage"] = "requirements"
    return entries, body


def tf_entries(text):
    """Upstream Feedback entries of tasks.md (TF-nn); responsible stage requirements, design or verification."""
    return feedback_entries(text, "TF", "Upstream Feedback")


def af_entries(text):
    """Findings of analysis.md (AF-nn)."""
    return feedback_entries(text, "AF", "Findings")


def validate_g2(feature, strict=False, spec_ids=None):
    """Lenient: plan.md exists, carries a recognizable outcome, and its feedback records are readable. A blocked or draft plan is a valid result;
    technical sections and test-plan.md may be incomplete. Strict (before approval): ready, nothing open, both mandatory artifacts present.
    `spec_ids` only feeds an advisory warning."""
    report = Report()
    plan_rel, tp_rel = feature.relpath("plan.md"), feature.relpath("test-plan.md")
    if not _present(feature, "plan.md"):
        report.error("MISSING_ARTIFACT", "plan.md is missing or empty", plan_rel)
        return report, {}
    plan = docs.read_text(feature.path("plan.md"))
    _legacy_approval(plan, report, plan_rel)
    outcome, _readiness = _outcome(plan, G2_OUTCOMES, report, plan_rel)
    open_blockers = _single(plan, "Open blockers", report, plan_rel)
    rfs, _body = rf_entries(plan)
    open_rf = [r for r in rfs if r["status"].startswith("OPEN")]
    for r in rfs:
        if not (r["status"].startswith("OPEN") or r["status"].startswith("RESOLVED")):
            report.error("RF_STATUS", "%s has status %r; use `OPEN` or `RESOLVED (<date>: what the spec now says)`" % (r["id"], r["status"][:40]), plan_rel)
    if outcome == G2_OUTCOMES[0] and not open_rf:
        report.error("BLOCKED_WITHOUT_FEEDBACK", "the outcome is BLOCKED but no `### RF-nn` entry with `Status: OPEN` is recorded, so clarification has nothing to read", plan_rel)
    open_hd = [h for h, s in docs.status_rows("\n".join(docs.sections(docs.clean(plan), "Human Decisions Required")), "HD") if not s.upper().startswith("DECIDED")]
    ready = outcome == G2_OUTCOMES[2]
    if open_rf and outcome not in (None, G2_OUTCOMES[0]) and not strict:
        report.warn("FEEDBACK_OUTCOME", "%s is OPEN but the outcome is not BLOCKED" % ", ".join(r["id"] for r in open_rf), plan_rel)
    if ready and (open_hd or (open_blockers is not None and not _is_none(open_blockers))) and not strict:
        report.warn("READY_CLAIM", "the record says READY but decisions or blockers are open", plan_rel)
    if outcome is not None and outcome != G2_OUTCOMES[0] and spec_ids:
        mentioned = set(re.findall(r"\bN?FR-\d{3}[a-z]*\b", docs.clean(plan)))
        if _present(feature, "test-plan.md"):
            mentioned |= set(re.findall(r"\bN?FR-\d{3}[a-z]*\b", docs.clean(docs.read_text(feature.path("test-plan.md")))))
        missing = sorted(set(spec_ids) - mentioned)
        if missing:
            report.warn("TRACEABILITY", "advisory: the plan and test plan never mention %s. Complete traceability is still required (agent self-review, reviewer)" % ", ".join(missing), plan_rel)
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
            report.error("OPEN_DECISION", "human decisions are not DECIDED: " + ", ".join(open_hd), plan_rel)
        if open_blockers is not None and not _is_none(open_blockers):
            report.error("UNRESOLVED", "the record's Open blockers says %r" % open_blockers[:80], plan_rel)
    return report, {"outcome": outcome, "open_rf": [r["id"] + ": " + r["title"] for r in open_rf], "open_decisions": open_hd}


# ---------------------------------------------------------------- G3 (Tasks, Analyze)

TASK_ITEM_RE = re.compile(r"^\s*[-*]\s+\[[ xX]\]\s+T\d+", re.M)


def _check_entries(entries, report, artifact, allowed_stages, severity=False):
    for e in entries:
        if not (e["status"].startswith("OPEN") or e["status"].startswith("RESOLVED")):
            report.error("FEEDBACK_STATUS", "%s has status %r; use `OPEN` or `RESOLVED (<date>: what changed)`" % (e["id"], e["status"][:40]), artifact)
        if e["stage"] not in allowed_stages:
            report.error("FEEDBACK_STAGE", "%s has Responsible stage %r; use one of: %s" % (e["id"], e["stage_text"][:30], ", ".join(sorted(allowed_stages))), artifact)
        if severity and e["severity"] not in ("MATERIAL", "ADVISORY"):
            report.error("FEEDBACK_SEVERITY", "%s has Severity %r; use MATERIAL or ADVISORY" % (e["id"], e["severity"][:20]), artifact)
    ids = [e["id"] for e in entries]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        report.error("DUPLICATE_ID", "%s appears more than once" % dup, artifact)


def validate_tasks(feature, strict=False):
    """tasks.md: recognizable outcome and readable upstream feedback after the session; ready, no open feedback and at least one task item before analysis."""
    report = Report()
    rel = feature.relpath("tasks.md")
    if not _present(feature, "tasks.md"):
        report.error("MISSING_ARTIFACT", "tasks.md is missing or empty", rel)
        return report, {}
    text = docs.read_text(feature.path("tasks.md"))
    _legacy_approval(text, report, rel)
    outcome, _readiness = _outcome(text, TASKS_OUTCOMES, report, rel)
    open_blockers = _single(text, "Open blockers", report, rel)
    entries, _body = tf_entries(text)
    _check_entries(entries, report, rel, {"requirements", "design", "verification"})
    open_tf = [e for e in entries if e["status"].startswith("OPEN")]
    items = len(TASK_ITEM_RE.findall(docs.clean(text)))
    if outcome == TASKS_OUTCOMES[0] and not open_tf:
        report.error("BLOCKED_WITHOUT_FEEDBACK", "the outcome is BLOCKED but no `### TF-nn` entry with `Status: OPEN` is recorded, so the receiving stage has nothing to read", rel)
    if open_tf and outcome not in (None, TASKS_OUTCOMES[0]) and not strict:
        report.warn("FEEDBACK_OUTCOME", "%s is OPEN but the outcome is not BLOCKED" % ", ".join(e["id"] for e in open_tf), rel)
    if not items and outcome not in (None, TASKS_OUTCOMES[0]):
        report.warn("NO_TASKS", "no `- [ ] Tnnn` task item found", rel)
    if strict:
        if outcome != TASKS_OUTCOMES[2]:
            report.error("NOT_READY", "tasks are not READY FOR ANALYSIS (outcome: %s)" % (outcome or "missing"), rel)
        if open_tf:
            report.error("OPEN_FEEDBACK", "upstream feedback is OPEN: " + ", ".join(e["id"] for e in open_tf), rel)
        if not items:
            report.error("NO_TASKS", "tasks.md has no `- [ ] Tnnn` task item", rel)
        if open_blockers is not None and not _is_none(open_blockers):
            report.error("UNRESOLVED", "the record's Open blockers says %r" % open_blockers[:80], rel)
    return report, {"outcome": outcome, "open_feedback": [(e["id"], e["title"], e["stage"]) for e in open_tf], "tasks": items}


def validate_analysis(feature, strict=False):
    """analysis.md: recognizable outcome and readable findings after the session; ready and no open material finding before G3 approval."""
    report = Report()
    rel = feature.relpath("analysis.md")
    if not _present(feature, "analysis.md"):
        report.error("MISSING_ARTIFACT", "analysis.md is missing or empty", rel)
        return report, {}
    text = docs.read_text(feature.path("analysis.md"))
    _legacy_approval(text, report, rel)
    outcome, _readiness = _outcome(text, ANALYSIS_OUTCOMES, report, rel)
    open_blockers = _single(text, "Open blockers", report, rel)
    entries, _body = af_entries(text)
    _check_entries(entries, report, rel, {"requirements", "design", "verification", "tasks"}, severity=True)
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
        if open_blockers is not None and not _is_none(open_blockers):
            report.error("UNRESOLVED", "the record's Open blockers says %r" % open_blockers[:80], rel)
    return report, {"outcome": outcome, "open_material": [(e["id"], e["title"], e["stage"]) for e in material],
                    "open_advisory": [(e["id"], e["title"], e["stage"]) for e in advisory]}


def earliest_stage(entries):
    """The earliest affected stage among (id, title, stage) tuples: requirements, then design/verification (planning), then tasks."""
    ranked = [(STAGE_RANK[stage], stage) for _i, _t, stage in entries if stage in STAGE_RANK]
    return min(ranked)[1] if ranked else None


def spec_ids_of(feature):
    """Requirement ids the spec defines (`**FR-001**`, `**NFR-002a**`), for the advisory traceability warning only."""
    if not os.path.isfile(feature.path("spec.md")):
        return set()
    return set(re.findall(r"\*\*(N?FR-\d{3}[a-z]*)\*\*", docs.clean(docs.read_text(feature.path("spec.md")))))
