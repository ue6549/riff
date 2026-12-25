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
    cells = re.split(r"(?<!\\)\|", line.strip())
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


def record_field(text, name):
    """Values of `- **name**: value` lines anywhere in the document (a list, so a duplicate is visible)."""
    return record_fields(clean(text)).get(name, [])


def status_rows(body, id_prefix):
    """[(id, status)] for table rows whose first cell is `<id_prefix>-nn`. The status column is the one headed 'Status'."""
    out = []
    for table in tables(body):
        column = next((i for i, h in enumerate(table["header"]) if "status" in h.lower()), None)
        if column is None:
            continue
        for row in table["rows"]:
            if row and re.match(r"^%s-\d+$" % id_prefix, row[0]):
                out.append((row[0], row[column].strip() if len(row) > column else ""))
    return out


ANSWER_RE = re.compile(r"^\s*[-*]\s+(?:\*\*)?((?:RF|TF|AF)-\d+) answered(?:\*\*)?\s*:\s*(\S.*)$", re.M)


def answered_feedback(spec_text):
    """RF ids with an explicit answer record (`- RF-nn answered: <answer>`) inside the spec's Clarifications section.
    Mentioning an RF id anywhere else does not count."""
    found = set()
    for body in sections(clean(spec_text), "Clarifications"):
        found |= {m.group(1) for m in ANSWER_RE.finditer(body)}
    return found


def checkbox_items(text):
    """(checked, id) for every checklist line, however indented or bulleted."""
    return [(m.group(1).lower() == "x", m.group(2)) for m in re.finditer(r"^\s*[-*]\s+\[( |x|X)\]\s+(CHK\d+)", clean(text), re.M)]
