"""Every message the harness prints says what a short code is about: `OD-001 (Which default?) is OPEN`.
The meaning comes from the feature's own documents. A code that cannot be found there stays as it is."""
from __future__ import annotations

import os
import re

from . import docs, validate
from .common import Fail, Feature

LIMIT = 60
GATES = {"G1": "requirements", "G2": "design and test plan", "G3": "tasks and analysis"}
_CODE = re.compile(r"(?<![\w'\"`/.-])((?:OD|CON|HD|RF|TF|AF|A|CHK|FR|NFR|AC)-?\d+[a-z]?|G[123])(?![\w/.-]\w)(?![\w-])")


def _short(text):
    text = re.sub(r"\[NEEDS CLARIFICATION[^\]]*\]?", "", docs.plain(text))
    text = " ".join(re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text).split()).rstrip(".")
    return text if len(text) <= LIMIT else text[:LIMIT].rsplit(" ", 1)[0] + " ..."


def _text(feature, name):
    return docs.uncomment(docs.read_text(feature.path(name))) if os.path.isfile(feature.path(name)) else ""


def meanings(feature):
    """{code: short description} from the feature's documents."""
    found = dict(GATES)
    if feature is None:
        return found
    spec, checklist, plan = _text(feature, "spec.md"), _text(feature, "checklists/requirements.md"), _text(feature, "plan.md")
    for body, title, prefix, columns in ((spec, "Open Decisions", "OD", ("question",)), (spec, "Contract Conflicts", "CON", ("conflict", "new requirement")),
                                         (plan, "Human Decisions Required", "HD", ("question",))):
        for row in docs.register_rows(docs.section_lines(body, title), prefix)[0]:
            text = next((cell for wanted in columns for head, cell in row["cells"].items() if head.startswith(wanted) and docs.plain(cell)), "")
            found[row["id"]] = _short(text)
    for name, entries in (("plan.md", validate.rf_entries), ("tasks.md", validate.tf_entries), ("analysis.md", validate.af_entries)):
        for entry in entries(_text(feature, name))[0]:
            found[entry["id"]] = _short(entry["title"])
    for line in spec.split("\n"):
        match = re.match(r"^\s*(?:[-*+]|\d+\.)\s+\**(A-\d+|(?:FR|NFR|AC)-\d+[a-z]?)\**\s*(?:\([^)]*\))?\s*:?\**\s*(.*)$", line)
        if match:
            found.setdefault(match.group(1), _short(re.split(r"(?i)\bif false\s*:", match.group(2))[0]))
    for line in checklist.split("\n"):
        match = re.match(r"^\s*[-*]\s*\[[ xX]\]\s*(CHK\d+)\s+(.*?)(?:\s*\([^()]*\))?\s*$", line)
        if match:
            found[match.group(1)] = _short(match.group(2))
    return {code: text for code, text in found.items() if text}


def annotate(text, known):
    """Adds the meaning after the first mention of each code, unless the text already explains it there."""
    done = set()

    def add(match):
        code = match.group(1)
        rest = text[match.end():]
        if code in done or code not in known or rest.startswith((" (", ":", "'", '"')) or text[:match.start()].endswith("FOR "):
            if rest.startswith((" (", ":")):
                done.add(code)
            return code
        if text.count("`", 0, match.start()) % 2:  # inside `code`: a value to be typed exactly
            return code
        done.add(code)
        return "%s (%s)" % (code, known[code])

    return _CODE.sub(add, text)


def for_feature(root, feature_id):
    """A function that adds meanings to a message; it never fails, because it runs while a failure is being reported."""
    try:
        known = meanings(Feature(root, feature_id) if feature_id else None)
    except (Fail, OSError, ValueError):
        known = dict(GATES)
    return lambda text: annotate(text, known)
