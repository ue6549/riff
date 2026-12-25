"""Session snapshots: detect writes outside the stage policy and unauthorized git changes, independent of the runtime hook."""
from __future__ import annotations

import hashlib
import json
import os

from .common import git, git_path

IGNORED_PREFIXES = (".specify/workflows/runs/",)
IGNORED_FILES = (".specify/feature.json",)


def _hash_files(root, paths):
    out = {}
    for rel in paths:
        full = os.path.join(root, rel)
        try:
            with open(full, "rb") as handle:
                out[rel] = hashlib.sha1(handle.read()).hexdigest()
        except OSError:
            out[rel] = None
    return out


def snapshot(root):
    listing = git(root, "ls-files", "-co", "--exclude-standard", "-z").stdout.split("\0")
    paths = [p for p in listing if p and not p.startswith(IGNORED_PREFIXES) and p not in IGNORED_FILES]
    refs = git(root, "for-each-ref", "--format=%(refname) %(objectname)").stdout
    return {"head": git(root, "rev-parse", "HEAD", check=False).stdout.strip(),
            "branch": git(root, "symbolic-ref", "-q", "--short", "HEAD", check=False).stdout.strip(),
            "refs": hashlib.sha1(refs.encode()).hexdigest(), "ref_list": refs.split("\n"),
            "staged": hashlib.sha1(git(root, "diff", "--cached").stdout.encode()).hexdigest(),
            "files": _hash_files(root, paths)}


def changes(before, after):
    out = []
    for rel in sorted(set(before["files"]) | set(after["files"])):
        a, b = before["files"].get(rel, "ABSENT"), after["files"].get(rel, "ABSENT")
        if a != b:
            out.append((rel, "added" if a == "ABSENT" else "deleted" if b == "ABSENT" or b is None else "modified"))
    return out


def git_violations(before, after):
    problems = []
    if before["head"] != after["head"]:
        problems.append("HEAD moved from %s to %s (a commit, reset or checkout happened)" % (before["head"][:8], after["head"][:8]))
    if before["branch"] != after["branch"]:
        problems.append("branch changed from %r to %r" % (before["branch"], after["branch"]))
    if before["refs"] != after["refs"]:
        old, new = set(before["ref_list"]), set(after["ref_list"])
        problems.append("git refs changed: " + ", ".join(sorted(x.split(" ")[0] for x in (old ^ new) if x))[:200])
    if before["staged"] != after["staged"]:
        problems.append("the git index (staged changes) changed")
    return problems


def sessions_dir(root):
    d = os.path.join(git_path(root, "riff"), "sessions")
    os.makedirs(d, exist_ok=True)
    return d


def evidence_path(root, session):
    return os.path.join(sessions_dir(root), session + ".json")


def save(root, session, data):
    with open(evidence_path(root, session), "w") as handle:
        json.dump(data, handle, indent=1, sort_keys=True)


def load(root, session):
    path = evidence_path(root, session)
    if not os.path.isfile(path):
        return None
    with open(path) as handle:
        return json.load(handle)
