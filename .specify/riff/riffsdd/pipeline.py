"""The dispatcher of the composed workflow: from the feature's current state, which gate workflow runs next.

It reads only state that already exists (approval tags, feedback entries, stage records) and decides nothing about engineering quality.
Earliest affected stage first: requirements (G1), then design and verification (G2), then tasks (G3).
Backward hops caused by feedback are marked `confirm` so the workflow asks the developer before leaving the stage they just approved."""
from __future__ import annotations

import hashlib
import json
import os

from . import approval, stages
from . import policy as pol
from .common import git_path

GATE_ARTIFACTS = {"g1": ("spec.md", "checklists/requirements.md"), "g2": ("plan.md", "test-plan.md", "research.md", "data-model.md"), "g3": ("tasks.md", "analysis.md")}


def _state_path(root, feature):
    return os.path.join(git_path(root, "riff"), "pipeline", feature.id + ".json")


def _load(root, feature):
    path = _state_path(root, feature)
    if os.path.isfile(path):
        with open(path) as handle:
            return json.load(handle)
    return {}


def _save(root, feature, data):
    path = _state_path(root, feature)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as handle:
        json.dump(data, handle, indent=1, sort_keys=True)


def _fingerprint(root, feature, target, feedback_ids):
    parts = [target] + sorted(feedback_ids)
    for name in GATE_ARTIFACTS.get(target, ()):
        path = feature.path(name)
        parts.append(name + ":" + (approval.blob(root, feature.relpath(name)) if os.path.isfile(path) else "-"))
    return hashlib.sha1("|".join(parts).encode()).hexdigest()


def _lines(entries):
    return "; ".join("%s: %s (in %s)" % (e["id"], e["title"], e["source"]) for e in entries)


def next_action(root, feature, run_id, revise=False):
    """Returns {target: g1|g2|g3|done|stop, again: bool, confirm: bool, revise: str, reason, feedback, message}."""
    policy = pol.load_policy()
    status = approval.status(root, feature, policy)
    valid = {g: status[g]["valid"] for g in status}
    req = stages.open_feedback(root, feature, unaddressed_only=True, stage="requirements")
    design = stages.open_feedback(root, feature, stage="design")
    tasks = stages.open_feedback(root, feature, stage="tasks")
    state = _load(root, feature)
    same_run = state.get("run_id") == run_id
    revise_pending = bool(revise) and not (same_run and state.get("revise_used"))
    confirm, reason, feedback = False, "", ""
    if revise_pending:
        target, reason = "g1", "the developer asked to revise the requirements"
    elif req:
        target, confirm, feedback = "g1", True, stages.feedback_text(req)
        reason = "requirements feedback needs answers: " + _lines(req)
    elif not valid["g1"]:
        target, reason = "g1", "G1 (requirements) is not approved"
    elif design:
        target, confirm, feedback = "g2", True, stages.feedback_text(design)
        reason = "design or verification feedback: " + _lines(design)
    elif not valid["g2"]:
        target, reason = "g2", "G2 (plan and test plan) is not approved"
    elif tasks:
        target, confirm, feedback = "g3", True, stages.feedback_text(tasks)
        reason = "analysis findings assigned to the task list: " + _lines(tasks)
    elif not valid["g3"]:
        target, reason = "g3", "G3 (tasks and analysis) is not approved"
    else:
        return {"target": "done", "again": False, "confirm": False, "revise": "false", "reason": "G1, G2 and G3 are approved", "feedback": "",
                "message": "All three gates are approved for %s." % feature.id}
    fingerprint = _fingerprint(root, feature, target, [e["id"] for e in req + design + tasks])
    seen = dict(state.get("seen", {})) if same_run else {}
    count = 1 if revise_pending else seen.get(fingerprint, 0) + 1  # the same stage with the same artifacts and the same open feedback, twice in one run: nothing changed, whatever ran in between
    seen[fingerprint] = count
    _save(root, feature, {"run_id": run_id, "revise_used": revise_pending or bool(same_run and state.get("revise_used")), "seen": seen})
    if count >= 2:
        return {"target": "stop", "again": False, "confirm": False, "revise": "false", "reason": reason, "feedback": feedback,
                "message": "No progress: %s ran again with no change to its artifacts or to the open feedback (%s). Stopping so the loop cannot repeat unattended. "
                           "Look at the stage output above, resolve the cause, then run this workflow again." % (target.upper(), reason)}
    return {"target": target, "again": True, "confirm": confirm, "revise": "true" if revise_pending else "false", "reason": reason, "feedback": feedback,
            "message": reason}
