"""Checkpoint commits and approval tags. Native git only: no registry, no fingerprint store beyond blob ids in the tag."""
from __future__ import annotations

import json
import os
import subprocess
import time

from . import policy as pol
from .common import Fail, git, git_path, current_branch

PROTECTED_BRANCHES = ("main", "master")
SCHEMA = "riff-approval v1"


def utc_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def gate_config(policy, gate, feature):
    if gate not in policy["gates"]:
        raise Fail("unknown gate", "no gate %r in policy.json" % gate)
    cfg = policy["gates"][gate]
    return {"artifacts": pol.expand(cfg["artifacts"], feature.rel), "watch": pol.expand(cfg["watch"], feature.rel), "requires": cfg.get("requires")}


def list_files(root, feature):
    """All tracked and untracked (not ignored) files under the feature directory, repo-relative."""
    out = git(root, "ls-files", "-co", "--exclude-standard", "-z", "--", feature.rel).stdout
    return sorted(p for p in out.split("\0") if p and os.path.isfile(os.path.join(root, p)))


def blob(root, rel):
    return git(root, "hash-object", "--", rel).stdout.strip()


def artifact_blobs(root, feature, cfg):
    return {rel: blob(root, rel) for rel in list_files(root, feature) if pol.matches(rel, cfg["artifacts"])}


def watched(root, feature, cfg):
    return [rel for rel in list_files(root, feature) if pol.matches(rel, cfg["watch"])]


def tag_name(feature, gate, kind="approval"):
    return "riff/%s/%s/%s" % (kind, feature.id, gate)


def tag_object(root, name):
    proc = git(root, "rev-parse", "-q", "--verify", "refs/tags/" + name, check=False)
    return proc.stdout.strip() or None


def parse_tag(root, name):
    if tag_object(root, name) is None:
        return None
    body = git(root, "tag", "-l", "--format=%(contents)", name).stdout
    data, arts = {}, {}
    for line in body.split("\n"):
        if line.startswith("artifact="):
            path, _sp, sha = line[len("artifact="):].rpartition(" ")
            arts[path] = sha
        elif "=" in line:
            key, _eq, value = line.partition("=")
            data[key.strip()] = value.strip()
    data["artifacts"] = arts
    return data


def checkpoint_record_path(root, feature, gate):
    d = os.path.join(git_path(root, "riff"), "checkpoints", feature.id)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, gate + ".json")


def read_checkpoint(root, feature, gate):
    path = checkpoint_record_path(root, feature, gate)
    if not os.path.isfile(path):
        return None
    with open(path) as handle:
        return json.load(handle)


def gate_order(policy):
    """Gates in dependency order, as listed in policy.json (each gate requires the one before it)."""
    return list(policy["gates"].keys())


def reentry_hint(feature, gate):
    return "specify workflow run riff-%s --input feature=%s" % (gate, feature.id)


def verify(root, feature, gate, policy):
    """Raise Fail unless the gate has a valid approval whose artifacts still match. Returns the tag data."""
    cfg = gate_config(policy, gate, feature)
    name = tag_name(feature, gate)
    data = parse_tag(root, name)
    if data is None:
        raise Fail("%s is not approved" % gate.upper(), "no approval tag %s exists for %s" % (name, feature.id),
                   [feature.rel], "Run: " + reentry_hint(feature, gate))
    problems = []
    if data.get("schema") != SCHEMA:
        problems.append("tag %s is not a Riff approval record" % name)
    recorded = data["artifacts"]
    for rel, sha in sorted(recorded.items()):
        if not os.path.isfile(os.path.join(root, rel)):
            problems.append("%s was approved but is now deleted" % rel)
        elif blob(root, rel) != sha:
            problems.append("%s changed after approval" % rel)
    current = set(watched(root, feature, cfg))
    new = sorted(current - set(recorded))
    if new:
        problems.append("new file(s) in the %s watch set since approval: %s" % (gate.upper(), ", ".join(new)))
    if cfg["requires"]:
        verify(root, feature, cfg["requires"], policy)  # the whole upstream chain must still match its own approval
        upstream = tag_object(root, tag_name(feature, cfg["requires"]))
        if upstream is None:
            problems.append("%s approval is missing, so this %s approval is no longer valid" % (cfg["requires"].upper(), gate.upper()))
        elif data.get("upstream") != upstream:
            problems.append("%s approval was replaced after this %s approval was recorded" % (cfg["requires"].upper(), gate.upper()))
    if problems:
        raise Fail("%s approval is not valid" % gate.upper(), "; ".join(problems), sorted(recorded) or [feature.rel],
                   "Nothing was changed or restored. Review the difference with git diff. To keep the change, re-enter the stage: "
                   + reentry_hint(feature, gate) + " (it supersedes the old approval). To undo the change, restore the file yourself.")
    return data


def status(root, feature, policy):
    out = {}
    for gate in gate_order(policy):
        try:
            data = verify(root, feature, gate, policy)
            out[gate] = {"valid": True, "exists": True, "approver": data.get("approver"), "approved_at": data.get("approved_at")}
        except Fail as fail:
            exists = tag_object(root, tag_name(feature, gate)) is not None
            out[gate] = {"valid": False, "exists": exists, "reason": fail.reason}
    return out


def checkpoint_plan(root, feature, gate, policy):
    cfg = gate_config(policy, gate, feature)
    branch = current_branch(root)
    if not branch or branch in PROTECTED_BRANCHES:
        raise Fail("unsafe branch for a checkpoint commit", "current branch is %r; checkpoint commits are never made on a protected or detached branch" % (branch or "detached HEAD"),
                   next_action="Switch to a feature branch yourself (for example git switch -c <name>) and run the workflow again.")
    files = sorted(artifact_blobs(root, feature, cfg))
    if not files:
        raise Fail("nothing to check in", "no %s artifacts exist in %s" % (gate.upper(), feature.rel), [feature.rel])
    status_lines = git(root, "status", "--porcelain", "-z", "--untracked-files=all", "--", *files).stdout.split("\0")
    changes = [s for s in status_lines if s]
    states = {}
    for entry in changes:
        states[entry[3:]] = entry[:2].strip() or "?"
    others = git(root, "status", "--porcelain", "-z", "--untracked-files=all").stdout.split("\0")
    unrelated = sorted(e[3:] for e in others if e and e[3:] not in files and not e[3:].startswith(".specify/workflows/runs/"))
    message = "checkpoint(%s): %s artifacts for review [%s]" % (gate, gate.upper(), feature.id)
    return {"branch": branch, "files": files, "changed": states, "unrelated": unrelated, "message": message, "nothing_to_commit": not states}


def render_plan(plan, gate, feature):
    lines = ["Checkpoint commit for %s of %s" % (gate.upper(), feature.id), "  Branch: " + plan["branch"], "  Commit message: " + plan["message"], "  Files that will be committed:"]
    for rel in plan["files"]:
        lines.append("    %s  (%s)" % (rel, {"M": "modified", "A": "added", "?": "new", "??": "new"}.get(plan["changed"].get(rel, ""), "unchanged" if rel not in plan["changed"] else "changed")))
    if plan["nothing_to_commit"]:
        lines.append("  These files are already committed and unchanged: no new commit will be made; the existing commit is reviewed.")
    if plan["unrelated"]:
        lines.append("  Not included (%d other local change(s) stay as they are): %s%s" % (len(plan["unrelated"]), ", ".join(plan["unrelated"][:5]), " ..." if len(plan["unrelated"]) > 5 else ""))
    lines.append("  Nothing is pushed.")
    return "\n".join(lines)


def make_checkpoint(root, feature, gate, policy, run_id):
    plan = checkpoint_plan(root, feature, gate, policy)
    files = plan["files"]
    if not plan["nothing_to_commit"]:
        git(root, "add", "--", *files)
        git(root, "commit", "-q", "-m", plan["message"], "--only", "--", *files)
    commit = git(root, "log", "-1", "--format=%H", "--", *files).stdout.strip()
    cfg = gate_config(policy, gate, feature)
    record = {"gate": gate, "feature": feature.id, "commit": commit, "run_id": run_id, "created_at": utc_now(),
              "artifacts": artifact_blobs(root, feature, cfg), "branch": plan["branch"]}
    # working tree must equal the commit for these files, otherwise the reviewed revision is ambiguous
    dirty = git(root, "diff", "--name-only", "HEAD", "--", *files).stdout.split()
    if dirty:
        raise Fail("checkpoint is not clean", "artifacts differ from the commit just made: " + ", ".join(dirty), dirty)
    with open(checkpoint_record_path(root, feature, gate), "w") as handle:
        json.dump(record, handle, indent=1, sort_keys=True)
    return record


def approver_name(root):
    name = git(root, "config", "user.name", check=False).stdout.strip()
    if not name:
        raise Fail("approver unknown", "git config user.name is empty, so the approval cannot name who approved",
                   next_action="Run: git config user.name \"Your Name\" and resume the workflow.")
    return name


def approve(root, feature, gate, policy, run_id):
    cfg = gate_config(policy, gate, feature)
    record = read_checkpoint(root, feature, gate)
    if record is None:
        raise Fail("no checkpoint to approve", "no checkpoint record exists for %s %s" % (gate.upper(), feature.id),
                   next_action="Run the %s workflow from the start: %s" % (gate.upper(), reentry_hint(feature, gate)))
    if record["run_id"] != run_id:
        raise Fail("stale checkpoint", "the checkpoint was made by run %s, not this run (%s)" % (record["run_id"], run_id),
                   next_action="Run the %s workflow again so the reviewed revision is created in this run." % gate.upper())
    name = tag_name(feature, gate)
    current = artifact_blobs(root, feature, cfg)
    changed = sorted(p for p in set(current) | set(record["artifacts"]) if current.get(p) != record["artifacts"].get(p))
    if changed:
        raise Fail("artifacts changed during review", "these files differ from the revision that was reviewed: " + ", ".join(changed), changed,
                   "Nothing was approved. Run the %s workflow again to create a new checkpoint of the current files." % gate.upper())
    extra = sorted(set(watched(root, feature, cfg)) - set(current))
    if extra:
        raise Fail("new files in the watch set", "files appeared that were not part of the review: " + ", ".join(extra), extra,
                   "Nothing was approved. Move or add the files deliberately, then run the %s workflow again." % gate.upper())
    upstream = None
    if cfg["requires"]:
        verify(root, feature, cfg["requires"], policy)
        upstream = tag_object(root, tag_name(feature, cfg["requires"]))
    existing = parse_tag(root, name)
    if existing is not None:
        if existing["artifacts"] == current and existing.get("upstream") == upstream:
            return existing, False
        raise Fail("an approval already exists", "%s exists with different artifacts" % name, [name],
                   "Re-enter the stage to supersede it: " + reentry_hint(feature, gate))
    who = approver_name(root)
    lines = [SCHEMA, "schema=" + SCHEMA, "gate=" + gate, "feature=" + feature.id, "approver=" + who + " (git config user.name; self-asserted)",
             "approved_at=" + utc_now(), "run_id=" + run_id, "checkpoint=" + record["commit"], "branch=" + record["branch"]]
    if upstream:
        lines.append("upstream=" + upstream)
    lines.append("watch=" + " ".join(cfg["watch"]))
    lines += ["artifact=%s %s" % (p, s) for p, s in sorted(current.items())]
    git(root, "tag", "-a", name, "-m", "\n".join(lines), record["commit"])
    return parse_tag(root, name), True


def invalidate(root, feature, gate, policy):
    """Supersede the approval of `gate` and of every gate that depends on it. Renames tags; nothing is deleted."""
    order = gate_order(policy)
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    superseded = []
    for g in order[order.index(gate):]:
        name = tag_name(feature, g)
        obj = tag_object(root, name)
        if obj:
            new = "riff/superseded/%s/%s/%s" % (feature.id, g, stamp)
            git(root, "update-ref", "refs/tags/" + new, obj)
            git(root, "update-ref", "-d", "refs/tags/" + name, obj)
            superseded.append((name, new))
        rec = checkpoint_record_path(root, feature, g)
        if os.path.isfile(rec):
            os.replace(rec, rec + "." + stamp + ".superseded")
    return superseded
