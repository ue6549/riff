"""Script-owned records of what a Tasks or Analyze session worked from (git blob ids of its inputs), kept outside the agent's write scope.

Purpose: a stale analysis (or tasks list) must never be taken for a current one. The agent cannot write these records, so it cannot forge them:
`.git/riff/records/<feature>/<stage>.json` is written by the launcher side after a session that passed its post-session checks."""
from __future__ import annotations

import hashlib
import json
import os
import time

from . import approval
from . import policy as pol
from .common import git_path

OWN = {"plan": "plan.md", "tasks": "tasks.md", "analyze": "analysis.md"}
CHECK_OUTPUT = {"plan": False, "tasks": False, "analyze": True}  # a hand edit of analysis.md makes it stale; plan and tasks may be edited by hand


def record_path(root, feature, stage):
    return os.path.join(git_path(root, "riff"), "records", feature.id, stage + ".json")


EXTRA_INPUTS = {"analyze": ("docs/engineering/constraints.md", ".specify/memory/constitution.md")}  # cited by the Analyze skill; product source is not bound (a documented limit)


def input_files(root, feature, policy, stage):
    """Feature files a stage works from: every artifact of the gates before its own gate, plus tasks.md for Analyze."""
    order = approval.gate_order(policy)
    gate = policy["stages"][stage]["approval_gate"]
    patterns = []
    for g in order[:order.index(gate)]:
        patterns += pol.expand(policy["gates"][g]["artifacts"], feature.rel)
    if stage == "analyze":
        patterns.append(feature.rel + "/tasks.md")
    found = [rel for rel in approval.list_files(root, feature) if pol.matches(rel, patterns)]
    found += [rel for rel in EXTRA_INPUTS.get(stage, ()) if os.path.isfile(os.path.join(root, rel))]
    return found


def _raw(root, rel):
    try:
        with open(os.path.join(root, rel), "rb") as handle:
            return hashlib.sha1(handle.read()).hexdigest()
    except OSError:
        return None


def drift(root, feature, policy, stage, snapshot):
    """Files the record would claim the session examined that differ from what the session ended with (`snapshot` = the launcher's end-of-session snapshot).
    A record must describe what the agent saw, not what a developer changed afterwards (for example before a resume)."""
    files = snapshot["files"]
    extra = EXTRA_INPUTS.get(stage, ())
    watched = list(input_files(root, feature, policy, stage))
    if CHECK_OUTPUT[stage]:
        watched.append(feature.relpath(OWN[stage]))
    return [rel for rel in watched if (rel in files or rel not in extra) and files.get(rel) != _raw(root, rel)]


def save(root, feature, policy, stage, run_id, session):
    data = {"stage": stage, "feature": feature.id, "run_id": run_id, "session": session, "saved_at": time.time(),
            "inputs": {rel: approval.blob(root, rel) for rel in input_files(root, feature, policy, stage)},
            "output": {feature.relpath(OWN[stage]): approval.blob(root, feature.relpath(OWN[stage]))}}
    path = record_path(root, feature, stage)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as handle:
        json.dump(data, handle, indent=1, sort_keys=True)
    return data


def load(root, feature, stage):
    path = record_path(root, feature, stage)
    if not os.path.isfile(path):
        return None
    with open(path) as handle:
        return json.load(handle)


def problems(root, feature, policy, stage):
    """Why the stage's output is not current. Empty list = current."""
    data = load(root, feature, stage)
    own = feature.relpath(OWN[stage])
    if data is None:
        return ["no record shows that the %s stage produced the current %s" % (stage, OWN[stage])]
    out = []
    if not os.path.isfile(os.path.join(root, own)):
        return ["%s is missing" % OWN[stage]]
    if CHECK_OUTPUT[stage] and approval.blob(root, own) != data["output"].get(own):
        out.append("%s changed after the %s session ended" % (OWN[stage], stage))
    current = {rel: approval.blob(root, rel) for rel in input_files(root, feature, policy, stage)}
    for rel in sorted(set(current) | set(data["inputs"])):
        if rel not in current:
            out.append("%s was removed after the %s session" % (rel, stage))
        elif rel not in data["inputs"]:
            out.append("%s appeared after the %s session" % (rel, stage))
        elif current[rel] != data["inputs"][rel]:
            out.append("%s changed after the %s session" % (rel, stage))
    return out


def saved_at(root, feature, stage):
    """When the stage's last session record was written (0 when there is none)."""
    data = load(root, feature, stage)
    return data.get("saved_at", 0) if data else 0
