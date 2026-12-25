"""One policy for every writer: the runtime hook, the sandbox settings generator and the post-session scope check."""
from __future__ import annotations

import json
import os
import re

from .common import Fail

POLICY_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "policy.json")


def load_policy(path=None):
    try:
        with open(path or POLICY_PATH) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise Fail("policy unreadable", "%s: %s" % (path or POLICY_PATH, exc), [path or POLICY_PATH],
                   "Restore .specify/riff/policy.json from version control.")
    if data.get("version") != 1:
        raise Fail("policy version", "unsupported policy version %r" % data.get("version"), [POLICY_PATH])
    return data


def glob_to_regex(pattern):
    out, i = [], 0
    while i < len(pattern):
        ch = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif ch == "*":
            out.append("[^/]*")
            i += 1
        elif ch == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(ch))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def expand(patterns, feature_rel):
    return [p.replace("{feature}", feature_rel) for p in patterns]


def matches(relpath, patterns):
    return any(glob_to_regex(p).match(relpath) for p in patterns)


def to_repo_relative(root, path, cwd=None):
    """Normalized path relative to the repo root, resolving symlinks and '..'. None when outside the repo."""
    root = os.path.realpath(root)
    if not os.path.isabs(path):
        path = os.path.join(cwd or root, path)
    # Resolve symlinks in the longest existing prefix so a link cannot hide a protected target.
    path = os.path.normpath(path)
    probe, tail = path, []
    while probe and not os.path.exists(probe) and probe != os.path.dirname(probe):
        tail.insert(0, os.path.basename(probe))
        probe = os.path.dirname(probe)
    resolved = os.path.join(os.path.realpath(probe), *tail) if tail else os.path.realpath(probe)
    if resolved == root:
        return ""
    if resolved.startswith(root + os.sep):
        return resolved[len(root) + 1:]
    return None


def edit_rule(root, path):
    """Native deny rule for the Edit/Write tools on one path inside the repository (project-relative; directories: everything below)."""
    rel = os.path.relpath(path, root)
    return "Edit(%s%s)" % (rel, "/**" if os.path.isdir(path) else "")


class StagePolicy(object):
    def __init__(self, policy, stage, feature_rel):
        if stage not in policy["stages"]:
            raise Fail("unknown stage", "no policy for stage %r" % stage)
        self.policy = policy
        self.stage = stage
        self.feature_rel = feature_rel
        self.write = expand(policy["stages"][stage]["write"], feature_rel)

    def write_allowed(self, relpath):
        return matches(relpath, self.write)

    def decide_write(self, root, path, cwd=None):
        """Return (allowed, reason) for a write to `path`."""
        rel = to_repo_relative(root, path, cwd)
        if rel is None:
            resolved = os.path.realpath(path if os.path.isabs(path) else os.path.join(cwd or root, path))
            for suffix in self.policy.get("outside_repo_protected_suffixes", []):
                if (resolved + "/").find(suffix + "/") != -1:
                    return False, "outside-repo path %s is protected" % resolved
            return True, "outside the repository"
        if self.write_allowed(rel):
            return True, "permitted for stage %s" % self.stage
        return False, "%s is not writable in stage %s (allowed: %s)" % (rel or ".", self.stage, ", ".join(self.write))

    def sandbox_deny_paths(self, root):
        """Absolute paths for sandbox.filesystem.denyWrite: everything in the repo the stage may not write."""
        root = os.path.realpath(root)
        deny = []
        specs = os.path.join(root, "specs")
        for name in sorted(os.listdir(root)):
            if name in ("specs", ".git"):
                continue
            deny.append(os.path.join(root, name))
        git_dir = os.path.join(root, ".git")
        if os.path.isdir(git_dir):
            for name in self.policy.get("git_sandbox_deny", []):
                deny.append(os.path.join(git_dir, name))
        if os.path.isdir(specs):
            for name in sorted(os.listdir(specs)):
                feature_dir = os.path.join(specs, name)
                if "specs/" + name != self.feature_rel:
                    deny.append(feature_dir)
        # Inside the active feature directory: deny what the stage may not touch.
        fdir = os.path.join(root, self.feature_rel)
        if os.path.isdir(fdir):
            for dirpath, dirnames, filenames in os.walk(fdir):
                for entry in list(dirnames) + filenames:
                    absolute = os.path.join(dirpath, entry)
                    rel = os.path.relpath(absolute, root)
                    if entry in dirnames:
                        probe = rel + "/x"
                        if self.write_allowed(probe) or any(p.startswith(rel + "/") for p in self.write):
                            continue
                        deny.append(absolute)
                        dirnames.remove(entry)
                    elif not self.write_allowed(rel):
                        deny.append(absolute)
        # Known single files that may not exist yet but are not writable in this stage.
        for fixed in ("spec.md", "plan.md", "test-plan.md", "research.md", "data-model.md", "quickstart.md", "tasks.md", "analysis.md"):
            rel = self.feature_rel + "/" + fixed
            if not self.write_allowed(rel):
                candidate = os.path.join(root, rel)
                if candidate not in deny:
                    deny.append(candidate)
        for sub in ("checklists", "contracts"):
            rel = self.feature_rel + "/" + sub + "/x"
            if not self.write_allowed(rel):
                candidate = os.path.join(root, self.feature_rel, sub)
                if candidate not in deny:
                    deny.append(candidate)
        return deny
