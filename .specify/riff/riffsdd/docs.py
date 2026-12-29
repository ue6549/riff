"""Structural parsing of the SDD markdown artifacts. No semantic judgement: only what a script can measure."""
from __future__ import annotations

import re

FENCE_RE = re.compile(r"^```.*?^```", re.S | re.M)


def read_text(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def strip_comments(text):
    """Remove HTML comments but keep line numbers stable."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def strip_code(text):
    text = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return re.sub(r"`[^`\n]*`", "``", text)


def clean(text):
    return strip_code(strip_comments(text))


def headings(text):
    out = []
    for number, line in enumerate(text.split("\n"), 1):
        match = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if match:
            out.append((len(match.group(1)), match.group(2), number))
    return out


def _norm(title):
    return re.sub(r"\s*\*\(.*?\)\*", "", title).strip().lower()


def sections(text, prefix):
    """All bodies of headings whose title starts with `prefix` (case-insensitive)."""
    lines = text.split("\n")
    found = []
    marks = headings(text)
    for index, (level, title, number) in enumerate(marks):
        if _norm(title).startswith(prefix.lower()):
            end = len(lines)
            for later_level, _t, later_number in marks[index + 1:]:
                if later_level <= level:
                    end = later_number - 1
                    break
            found.append("\n".join(lines[number:end]))
    return found


def section(text, prefix):
    found = sections(text, prefix)
    return found[0] if found else None


def record_fields(body):
    """`- **Name**: value` items. Returns {name: [values...]} so duplicates are visible."""
    fields = {}
    for line in body.split("\n"):
        match = re.match(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*:\s*(.*?)\s*$", line)
        if match:
            fields.setdefault(match.group(1).strip(), []).append(match.group(2))
    return fields


def split_row(line):
    line = re.sub(r"`[^`\n]*`", lambda m: m.group(0).replace("\\|", "|").replace("|", "\\|"), line.strip())  # a pipe inside `code` is text
    cells = re.split(r"(?<!\\)\|", line)
    if cells and cells[0].strip() == "":
        cells = cells[1:]
    if cells and cells[-1].strip() == "":
        cells = cells[:-1]
    return [c.strip().replace("\\|", "|") for c in cells]


def tables(body):
    """Markdown tables in `body`: [{'header': [...], 'rows': [[...], ...]}]."""
    out, current = [], None
    for line in body.split("\n"):
        if line.strip().startswith("|"):
            cells = split_row(line)
            if current is None:
                current = {"header": cells, "rows": [], "sep": False}
            elif not current["sep"] and all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
                current["sep"] = True
            elif current["sep"]:
                current["rows"].append(cells)
        else:
            if current is not None:
                out.append(current)
            current = None
    if current is not None:
        out.append(current)
    return out


def table_with_header(body, first_header):
    for table in tables(body):
        if table["header"] and table["header"][0].strip().lower().startswith(first_header.lower()):
            return table
    return None


TEMPLATE_SENTINELS = ("# Feature Specification: [FEATURE NAME]", "[Actor] MUST [observable behavior]")


def is_untouched_spec(text):
    """True only for an unwritten template: empty, or the template's own sentinel text is present and there is no readiness result.
    A written specification that still has some placeholder is not untouched."""
    if not text.strip():
        return True
    body = clean(text)
    return (all(s in body for s in TEMPLATE_SENTINELS)
            and not re.search(r"\*\*Readiness result\*\*\s*:\s*(READY FOR G1 REVIEW|NOT READY)", body))


FORM_TITLES = {"plan.md": "# Implementation Plan: [FEATURE", "tasks.md": "# Tasks: [FEATURE", "analysis.md": "# Analysis: [FEATURE"}


def is_untouched_form(name, text):
    """True for a plan.md, tasks.md or analysis.md nobody has written in yet (the workflow makes each from its form before the session starts):
    empty, or the form's own title is still there and there is no result."""
    body = clean(text)
    return (not text.strip()) or (FORM_TITLES[name] in body and not re.search(r"\*\*Readiness result\*\*\s*:\s*(BLOCKED|DRAFT|READY)", body))


def record_field(text, name):
    """Values of `- **name**: value` lines anywhere in the document (a list, so a duplicate is visible)."""
    return record_fields(clean(text)).get(name, [])


def uncomment(text):
    """Comments and fenced code blanked, line numbers kept. Inline code stays: an ID or a status written as `X` must still be read."""
    return FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), strip_comments(text))


def plain(value):
    """A cell, heading or field value without its Markdown decoration."""
    value = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", value or "")
    return re.sub(r"\*|`|~~|__", "", value).strip().strip("_").strip()


def section_lines(text, prefix):
    """[(line_number, line)] of every section whose title starts with `prefix`. `text` is already uncommented."""
    lines = text.split("\n")
    marks = headings(text)
    found = []
    for index, (level, title, number) in enumerate(marks):
        if plain(_norm(title)).startswith(prefix.lower()):
            end = next((n - 1 for later, _t, n in marks[index + 1:] if later <= level), len(lines))
            found.extend((i + 1, lines[i]) for i in range(number, end))
    return found


def table_blocks(numbered):
    """Runs of consecutive lines that start with `|`: [[(line_number, line), ...]]."""
    blocks, current = [], []
    for number, line in numbered:
        if line.strip().startswith("|"):
            current.append((number, line))
        elif current:
            blocks.append(current)
            current = []
    return blocks + ([current] if current else [])


def _is_separator(line):
    return all(re.match(r"^:?-{2,}:?$", c) for c in split_row(line) if c)


def numbered_rows(numbered):
    """(header, [(line_number, cells)], orphans): every table row of these lines. A row that is not under a header and separator is an orphan."""
    out, orphans = [], []
    for block in table_blocks(numbered):
        if len(block) < 2 or not _is_separator(block[1][1]):
            orphans.extend(block)
            continue
        header = split_row(block[0][1])
        out.append((header, [(n, split_row(line)) for n, line in block[2:]]))
    return out, orphans


_EMPTY_CELL = re.compile(r"^(|-+|—|–|none|none found|n/a)\.?$", re.I)


def register_rows(numbered, prefix):
    """The rows of a control table (Open Decisions, Contract Conflicts, Human Decisions): (rows, problems).
    A row is {id, line, status (None: the table has no Status column), cells by header}. Nothing is skipped without a problem."""
    rows, problems = [], []
    written = "%s-%s" % (prefix, "01" if prefix == "HD" else "001")
    tables_found, orphans = numbered_rows(numbered)
    for number, line in orphans:
        problems.append((number, "this table row is not under a header line and a `|---|` line, so it cannot be read: %r. Move the %s row into the table."
                         % (line.strip()[:60], prefix)))
    for number, line in numbered:
        if not line.strip().startswith("|") and "|" in line and re.match(r"^%s-\d+\s*\|" % prefix, plain(line)):
            problems.append((number, "this %s row does not start with `|`, so it cannot be read. Start the row with `|`." % prefix))
    for header, body in tables_found:
        names = [plain(h).lower() for h in header]
        column = next((i for i, h in enumerate(names) if "status" in h), None)
        for number, cells in body:
            first = plain(cells[0]) if cells else ""
            if all(_EMPTY_CELL.match(plain(c)) for c in cells):
                continue
            if not re.match(r"^%s-\d+$" % prefix, first):
                problems.append((number, "cannot read the ID %r. Write only the ID, such as %s, in the first column." % (first[:40], written)))
                continue
            status = None if column is None else (cells[column] if len(cells) > column else "")
            if column is None:
                problems.append((number, "%s is in a table that has no Status column. Add a column headed `Status`." % first))
            rows.append({"id": first, "line": number, "status": None if status is None else plain(status), "cells": dict(zip(names, cells))})
    return rows, problems


ANSWER_RE = re.compile(r"^\s*[-*]\s+(?:\*\*)?((?:RF|TF|AF)-\d+) answered(?:\*\*)?\s*:\s*(\S.*)$", re.M)


def answered_feedback(spec_text):
    """RF ids with an explicit answer record (`- RF-nn answered: <answer>`) inside the spec's Clarifications section.
    Mentioning an RF id anywhere else does not count."""
    found = set()
    for body in sections(clean(spec_text), "Clarifications"):
        found |= {m.group(1) for m in ANSWER_RE.finditer(body)}
    return found


ASSUMPTION_RE = re.compile(r"^(?P<id>A-\d+)\s*\(\s*(?P<kind>ASSUMED|REC)\s*\)\s*:?\s*(?P<rest>.*)$", re.I)
BULLET_RE = re.compile(r"^\s{0,3}(?:[-*+]|\d+[.)])\s+")
NOTHING_LINE_RE = re.compile(r"^(none|none found|n/a)\.?$", re.I)


def entries(numbered):
    """[(line_number, text)] of a section: one entry per bullet or paragraph, with its continuation lines. Headings are not entries."""
    out, open_entry = [], False
    for number, line in numbered:
        if not line.strip() or line.lstrip().startswith("#"):
            open_entry = False
        elif open_entry and not BULLET_RE.match(line) and not line.lstrip().startswith("|"):
            out[-1] = (out[-1][0], out[-1][1] + " " + line.strip())
        else:
            out.append((number, BULLET_RE.sub("", line).strip()))
            open_entry = not line.lstrip().startswith("|")
    return out


_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_SEPARATOR_RE = re.compile(r":|;| [-—–] ")
_NOT_A_NAME_RE = re.compile(r"(?i)^(who|name|tbd|none|n/a|unknown|someone|somebody|nobody|pending)$")
_MACHINE_RE = re.compile(r"(?i)\b(agent|assistant|claude|ai|llm|bot|session|stage|workflow|script)\b")
_SAYS_NOTHING_RE = re.compile(r"(?i)^(ok|okay|done|fixed|resolved|decided|closed|settled|approved|agreed|tbd|none|n/a|what|see above)\.?$|^(<[^<>]*>|\[[^\]]*\])$")
_PROOF_RE = re.compile(r"\b(E|ADR)-?\d+\b"
                       r"|[\w./-]+\.(ts|tsx|js|jsx|cpp|cc|cxx|c|h|hpp|mm|m|json|yaml|yml|swift|kt|java|py|rb|sh|podspec|txt|xml|gradle|lock)\b")


def _enclosing_parentheses(text, at):
    """(open, close) of the innermost parentheses around position `at`, or None."""
    depth = 0
    for start in range(at - 1, -1, -1):
        if text[start] == ")":
            depth += 1
        elif text[start] == "(":
            if depth:
                depth -= 1
                continue
            for end in range(at, len(text)):
                if text[end] == "(":
                    depth += 1
                elif text[end] == ")":
                    if not depth:
                        return start, end
                    depth -= 1
            return None
    return None


def _split_who(part):
    """(who, what) at the first separator of `part`; (None, None) without one."""
    found = _SEPARATOR_RE.search(part)
    return (part[:found.start()], part[found.end():]) if found else (None, None)


def settled_lacks(text, person=False, what_elsewhere=False):
    """What a settled entry does not say, of the date, who and what. `text` is what follows the status word. `person`: who must be a person, not
    a tool or a stage. `what_elsewhere`: what was decided is in another column. Read, among others: `(2026-01-31, Dana: what)`,
    `(Dana, 2026-01-31): what`, `(2026-01-31) Dana: what`, `by Dana on 2026-01-31: what`, `what (Dana, 2026-01-31)`."""
    text = plain(text)
    date = _DATE_RE.search(text)
    who, what = "", text
    if date:
        around = _enclosing_parentheses(text, date.start())
        if around:
            inside, outside = text[around[0] + 1:around[1]], (text[:around[0]] + " " + text[around[1] + 1:]).strip(" :;,.-—–")
            head, tail = _split_who(inside)
            if head is not None:
                who, what = (head, tail + " " + outside) if _DATE_RE.search(head) or not _DATE_RE.search(tail) else (head, _DATE_RE.sub("", tail))
            else:
                who, what = inside, outside
                if not _DATE_RE.sub("", inside).strip(" ,.-—–") and _split_who(outside)[0] is not None:
                    who, what = _split_who(outside)
        else:
            head, tail = _split_who(text)
            if head is None:
                who, what = text[:date.end()], text[date.end():]
            elif _DATE_RE.search(head):
                who, what = head, tail
    who = re.sub(r"(?i)\b(by|on|at|dated|date)\b", " ", _DATE_RE.sub(" ", who)).strip(" ,.;:-—–()")
    what = what.strip(" ,.;:-—–")
    lacking = [] if date else ["the date"]
    if not re.search(r"[^\W\d_]", who) or len(who.split()) > 6 or _NOT_A_NAME_RE.match(who) or "<" in who or (person and _MACHINE_RE.search(who)):
        lacking.append("who (a person)" if person else "who")
    if not what_elsewhere and (not re.search(r"\w", what) or _SAYS_NOTHING_RE.match(what)):
        lacking.append("what was decided or changed")
    return lacking


def proof_written(cell):
    """Whether an evidence cell names something that can prove a claim: a research row, an ADR, or a source or test file.
    A knowledge base entry or a Markdown document does not: it says what someone understood, not what the code does."""
    return bool(_PROOF_RE.search(plain(cell)))


def checkbox_items(text):
    """(checked, id) for every checklist line, however indented or bulleted."""
    return [(m.group(1).lower() == "x", m.group(2)) for m in re.finditer(r"^\s*[-*]\s+\[( |x|X)\]\s+(CHK\d+)", clean(text), re.M)]
