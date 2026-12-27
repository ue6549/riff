"""The general question list, one data file for every agent. Specify and Clarify get it in their system prompt."""
from __future__ import annotations

import json
import os

from .common import Fail

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "questions.json")
STAGES = ("specify", "clarify")


def areas():
    try:
        with open(PATH, encoding="utf-8") as handle:
            found = json.load(handle)["areas"]
        if not found or not all(a["id"] and a["question"] and "hints" in a for a in found):
            raise ValueError("an area lacks its id, question or hints")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise Fail("question list unreadable", str(exc), [".specify/riff/questions.json"], "Restore it from version control.")
    return found


def prompt_text():
    lines = ["QUESTION LIST. It only says where to look; specific questions come from the modules the feature touches.",
             "The spec's readiness table has one row for each area, by its ID, and each row says `covered` (with the requirement), "
             "`open` (with the open decision) or `not applicable` (with a reason for this feature)."]
    lines += ["- %s: %s (Riff hints: %s)" % (a["id"], a["question"], a["hints"]) for a in areas()]
    return "\n".join(lines)
