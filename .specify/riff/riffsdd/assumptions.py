"""What an approval screen shows before the developer approves. First the `Needs your attention` list of each document of that approval, plus
every stopped session, which the script adds itself. Then which part of the file to read, postponed decisions, rule conflicts that were decided,
assumptions and agent suggestions, unconfirmed and confirmed (G1), and the plan's assumptions that are not proven and its decisions recorded as
made by a person (G2). A line that cannot be read is shown as written, never dropped."""
from __future__ import annotations

import os
import re
import textwrap

from . import docs, launch, validate

WIDTH = 110
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")  # document text must not be able to redraw the approval screen
# "Confirmed by" counts only where a sentence starts, so "the order is confirmed by the server" is not a confirmation
_STATUS = re.compile(r"\bUNCONFIRMED\b|(?:^|(?<=[.;!?]\s)|(?<=[.;!?]\)\s))Confirmed by\b")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_NONE = docs.NOTHING_LINE_RE


def _short(text, where):
    text = " ".join(_CONTROL.sub(" ", text).split())
    return text if len(text) <= WIDTH else "%s ... (rest: %s)" % (text[:WIDTH].rsplit(" ", 1)[0], where)


def _confirmed_line(match, claim, confirmation):
    """One short line: what was confirmed, by whom and when. The name and date are never the part that is cut off."""
    claim = " ".join(_CONTROL.sub(" ", re.split(r"(?i)\b(?:why|if false)\s*:", claim)[0]).split())
    said = _CONTROL.sub(" ", confirmation[len("Confirmed by"):])
    date = _DATE.search(said)
    name = re.sub(r"\s+on$", "", " ".join(_DATE.sub(" ", said).split()).strip(" ,;:.()|-"))
    label = match.group("id") + (" (suggestion)" if match.group("kind").upper() == "REC" else "")
    if len(claim) > 60:
        claim = claim[:60].rsplit(" ", 1)[0] + " ..."
    return "    %s: %s [%s, %s]" % (label, claim, name[:30] or "no name written", date.group(0) if date else "no date written")


def deferral_lines(text):
    """One line for each postponed decision the approval accepts: the question, who accepted it and when."""
    body = docs.uncomment(text)
    rows, out = validate.deferrals(body), []
    for decision in docs.register_rows(docs.section_lines(body, "Open Decisions"), "OD")[0]:
        if not (decision["status"] or "").upper().startswith("ACCEPTED"):
            continue
        question = " ".join(_CONTROL.sub(" ", next((v for k, v in decision["cells"].items() if k.startswith("question")), "")).split())
        if len(question) > 80:
            question = question[:80].rsplit(" ", 1)[0] + " ..."
        for _number, cells in rows.get(decision["id"], []):
            who, when = [" ".join(_CONTROL.sub(" ", docs.plain(validate._cell(cells, name))).split()) for name in ("accepted by", "date")]
            out.append("    %s: %s [accepted by %s, %s]" % (decision["id"], question, who[:30], when[:30]))
    if out:
        out.insert(0, "POSTPONED. Approving the specification accepts that these stay unanswered:")
    return out


def spec_lines(text):
    """The G1 list."""
    numbered = docs.section_lines(docs.uncomment(text), "Assumptions")
    if not numbered and not any(docs.plain(t).lower().startswith("assumptions") for _l, t, _n in docs.headings(docs.uncomment(text))):
        return ["The specification has no Assumptions section."]
    groups, confirmed = {"ASSUMED": [], "REC": [], None: []}, []
    for number, raw in docs.entries(numbered):
        plain = docs.plain(raw)
        if _NONE.match(plain):
            continue
        where = "spec.md line %d" % number
        match = docs.ASSUMPTION_RE.match(plain)
        if not match:
            groups[None].append(["    " + _short(raw, where)])
            continue
        rest = match.group("rest")
        status = _STATUS.search(rest)
        if status and status.group(0) != "UNCONFIRMED" and not re.search(r"\bUNCONFIRMED\b|\[who", rest):
            confirmed.append(_confirmed_line(match, rest[:status.start()], rest[status.start():]))
            continue
        claim = rest[:status.start()] if status else rest
        said, _sep, false = re.split(r"(?i)(\bif false\s*:)", claim, maxsplit=1) if re.search(r"(?i)\bif false\s*:", claim) else (claim, "", "")
        said, _sep, why = re.split(r"(?i)(\bwhy\s*:)", said, maxsplit=1) if re.search(r"(?i)\bwhy\s*:", said) else (said, "", "")
        shown = ["    %s: %s" % (match.group("id"), _short(said.strip(), where))]
        if why.strip():
            shown.append("      Why: " + _short(why.strip(), where))
        shown.append("      If false: " + (_short(false.strip(), where) if false.strip() else "not written"))
        groups[match.group("kind").upper()].append(shown)
    titles = (("ASSUMED", "Assumptions:"), ("REC", "Suggestions from the agent that the specification relies on:"),
              (None, "Lines the script could not read, shown as written:"))
    out = []
    for kind, title in titles:
        if groups[kind]:
            out.append("  " + title)
            out.extend(line for entry in groups[kind] for line in entry)
    if out:
        out.insert(0, "NOT CONFIRMED BY ANYONE. Approving the specification accepts these:")
    else:
        out = ["Assumptions and agent suggestions waiting for confirmation: none."]
    if confirmed:
        out.append("MARKED AS CONFIRMED in the specification. Check that each one is true:")
        out.extend(confirmed)
    return out


def plan_lines(text):
    """The G2 list."""
    body = docs.uncomment(text)
    numbered = docs.section_lines(body, "Assumptions Relied On")
    if not any(docs.plain(t).lower().startswith("assumptions relied on") for _l, t, _n in docs.headings(body)):
        return ["The plan has no `Assumptions Relied On` section."]
    tables_found, orphans = docs.numbered_rows(numbered)
    found, unread, proven = [], [(n, line.strip()) for n, line in orphans], 0
    for header, rows in tables_found:
        names = [docs.plain(h).lower() for h in header]
        status_at = next((i for i, h in enumerate(names) if "status" in h), None)
        text_at = next((i for i, h in enumerate(names) if h.startswith("assumption")), None)
        proof_at = next((i for i, h in enumerate(names) if h.startswith("evidence")), None)
        for number, cells in rows:
            if all(not docs.plain(c) or _NONE.match(docs.plain(c)) or docs.plain(c) == "-" for c in cells):
                continue
            if status_at is None or text_at is None or len(cells) != len(names):
                unread.append((number, " | ".join(cells)))
                continue
            status = docs.plain(cells[status_at])
            if re.match(r"verified(?![\w-])", status, re.I):
                if proof_at is not None and docs.proof_written(cells[proof_at]):
                    proven += 1
                    continue
                status = "marked Verified, but nothing is written that proves it"
            where = "plan.md line %d" % number
            found.append("    %s: %s [%s]" % (docs.plain(cells[0]), _short(cells[text_at], where), _short(status or "no status", where)))
            rest = " ".join(c for i, c in enumerate(cells) if i not in (0, text_at, status_at)).strip()
            if rest:
                found.append("      %s" % _short(rest, where))
    in_table = {n for n, _line in numbered if _line.strip().startswith("|")}
    unread += [(n, t) for n, t in docs.entries([(n, line) for n, line in numbered if n not in in_table and docs.BULLET_RE.match(line)])
               if not _NONE.match(docs.plain(t))]
    out = []
    if found or unread:
        out.append("NOT PROVEN. Approving the plan accepts these:")
        out.extend(found)
        if unread:
            out.append("  Lines the script could not read, shown as written:")
            out.extend("    " + _short(t, "plan.md line %d" % n) for n, t in sorted(unread))
    else:
        out.append("Plan assumptions that are not proven: none.")
    if proven:
        out.append("  (%d assumption(s) marked Verified are not listed.)" % proven)
    return out


def decision_lines(text):
    """One line for each decision the plan records as made by a person."""
    body = docs.uncomment(text)
    out = []
    for section, wanted, label in (("Human Decisions Required", "DECIDED", "question"), ("Design Decisions", "HUMAN-DECIDED", "decision")):
        for header, rows in docs.numbered_rows(docs.section_lines(body, section))[0]:
            names = [docs.plain(h).lower() for h in header]
            said_at = next((i for i, h in enumerate(names) if h.startswith(label)), 1)
            for number, cells in rows:
                status = next((docs.plain(c) for c in cells if re.match(r"%s(?![\w-])" % wanted, docs.plain(c), re.I)), None)
                if status and len(cells) > said_at:
                    where = "plan.md line %d" % number
                    out.append("    %s: %s -> %s" % (docs.plain(cells[0]), _short(cells[said_at], where), _short(status, where)))
    if not out:
        return ["Decisions recorded as made by a person: none."]
    return ["DECISIONS RECORDED AS MADE BY A PERSON. Check that each one is yours:"] + out


def reading_lines(text, rel):
    """Which part of the file the developer reads before approving."""
    second = next((n for _level, title, n in docs.headings(docs.uncomment(text)) if docs.plain(title).lower().startswith("part 2")), None)
    if second is None:
        return ["READ %s before you approve." % rel]
    rest = "is the full task list" if os.path.basename(rel) == "tasks.md" else "is the record behind it"
    return ["READ Part 1 of %s before you approve (lines 1 to %d). Part 2 %s." % (rel, second - 1, rest)]


def conflict_lines(text):
    """One entry for each rule conflict the developer decided: approving confirms it."""
    body = docs.uncomment(text)
    out = []
    for row in docs.register_rows(docs.section_lines(body, "Contract Conflicts"), "CON")[0]:
        match = validate.CONFLICT_STATUS_RE.match(row["status"] or "")
        if not match or match.group(1).upper() not in ("DECIDED", "G1-CONFIRMED"):
            continue
        where = "spec.md line %d" % row["line"]
        said = lambda start: docs.plain(next((v for k, v in row["cells"].items() if start in k), ""))
        out.append("    %s: %s" % (row["id"], _short(said("conflict"), where)))
        out.append("      Chosen: " + _short(said("choice"), where))
    if out:
        out.insert(0, "RULE CONFLICTS YOU DECIDED. Approving the specification confirms these:")
    return out


GATE_DOCUMENTS = {"g1": ("spec.md",), "g2": ("plan.md",), "g3": ("tasks.md", "analysis.md")}
GATE_SESSIONS = {"g1": ("specify", "clarify"), "g2": ("plan",), "g3": ("tasks", "analyze")}


def attention_lines(text, rel):
    """The items of one document's `Needs your attention` list, whole: each one ends with what the developer can do."""
    body = docs.uncomment(text)
    if not any(docs.plain(title).lower().startswith("needs your attention") for _level, title, _n in docs.headings(body)):
        return ["    %s has no `Needs your attention` section." % rel]
    out = []
    for _number, raw in docs.entries(docs.section_lines(body, "Needs your attention")):
        said = " ".join(_CONTROL.sub(" ", docs.plain(raw)).split())
        if said and not _NONE.match(said):
            out.extend(textwrap.wrap(said, WIDTH, initial_indent="    - ", subsequent_indent="      "))
    return out


def stopped_lines(root, feature_id, gate):
    """Sessions of this approval's stages that were stopped."""
    return ["    - The %s session started %s was stopped: %s. What was said only in its chat is not in the files. Check that nothing you agreed "
            "there is missing." % (ev.get("stage"), launch.when(ev), launch.why_stopped(ev))
            for ev in launch.stopped_sessions(root, feature_id, GATE_SESSIONS[gate])]


def for_gate(feature, gate):
    if gate not in GATE_DOCUMENTS:
        return ""
    texts = [(feature.relpath(name), docs.read_text(feature.path(name))) for name in GATE_DOCUMENTS[gate]]
    listed = []
    for rel, text in texts:
        listed += attention_lines(text, rel)
    listed += stopped_lines(feature.root, feature.id, gate)
    lines = ["NEEDS YOUR ATTENTION:"] + listed if listed else ["Needs your attention: nothing is listed."]
    for rel, text in texts:
        lines += reading_lines(text, rel)
    if gate == "g2" and os.path.isfile(feature.path("test-plan.md")):
        lines += reading_lines(docs.read_text(feature.path("test-plan.md")), feature.relpath("test-plan.md"))
    for part in {"g1": (deferral_lines, conflict_lines, spec_lines), "g2": (decision_lines, plan_lines), "g3": ()}[gate]:
        lines += part(texts[0][1])
    return "\n".join(lines)
