"""Shared helpers: failure reporting, git access, feature paths. Standard library only (Python 3.9+)."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

FEATURE_ID_RE = re.compile(r"^[0-9]{3,}-[a-z0-9][a-z0-9-]*$")


class Fail(Exception):
    """A failed check. Carries what a developer needs: reason, affected artifacts, next action."""

    def __init__(self, title, reason, affected=None, next_action=None):
        super().__init__(title)
        self.title = title
        self.reason = reason
        self.affected = list(affected or [])
        self.next_action = next_action
        self.problems = []  # set when the cause is what a document says: a new session can be told exactly this

    def render(self):
        lines = ["RIFF CHECK FAILED: " + self.title, "  Reason: " + self.reason]
        if self.affected:
            lines.append("  Affected: " + ", ".join(self.affected))
        if self.next_action:
            lines.append("  Next: " + self.next_action)
        return "\n".join(lines)


def notify(text):
    """Show text to the developer. Workflow shell steps capture stdout and stderr, so also try the terminal."""
    sys.stderr.write(text + "\n")
    sys.stderr.flush()
    try:
        with open("/dev/tty", "w") as tty:
            tty.write(text + "\n")
    except OSError:
        pass  # no controlling terminal (CI, tests): stderr and the run record still hold the text


def report_failure(fail, say=str):
    notify(say(fail.render()))
    return 1


def run(cmd, cwd=None, env=None, check=True, input_text=None):
    proc = subprocess.run(cmd, cwd=cwd, env=env, input=input_text, capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise Fail("command failed", "%s exited %d: %s" % (" ".join(cmd), proc.returncode, proc.stderr.strip() or proc.stdout.strip()))
    return proc


def git(root, *args, check=True, input_text=None):
    return run(["git", "-C", root] + list(args), check=check, input_text=input_text)


def repo_root(start=None):
    proc = subprocess.run(["git", "-C", start or os.getcwd(), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if proc.returncode != 0:
        raise Fail("not a git repository", "git rev-parse --show-toplevel failed in " + (start or os.getcwd()),
                   next_action="Run the workflow from inside the repository.")
    return os.path.realpath(proc.stdout.strip())


def current_branch(root):
    proc = git(root, "symbolic-ref", "--quiet", "--short", "HEAD", check=False)
    return proc.stdout.strip()


def git_path(root, name):
    return os.path.realpath(os.path.join(root, git(root, "rev-parse", "--git-path", name).stdout.strip()))


class Feature(object):
    """Paths of one feature directory under specs/."""

    def __init__(self, root, feature_id):
        if not FEATURE_ID_RE.match(feature_id or ""):
            raise Fail("invalid feature id", "%r is not of the form NNN-short-name" % feature_id,
                       next_action="Pass the exact directory name under specs/, for example 001-layoutcache-count.")
        self.root = root
        self.id = feature_id
        self.rel = "specs/" + feature_id
        self.dir = os.path.join(root, "specs", feature_id)

    def path(self, name):
        return os.path.join(self.dir, name)

    def relpath(self, name):
        return self.rel + "/" + name

    @property
    def exists(self):
        return os.path.isdir(self.dir)


def dumps(obj):
    return json.dumps(obj, sort_keys=True)
