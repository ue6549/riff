"""Claude Code PreToolUse hook for the Write/Edit tools only.

Why it exists: Claude's native permission rules can deny named paths but cannot say "allow only these files, deny every other file",
and the sandbox covers shell commands, not the Write/Edit tools. This hook is that allowlist: a write is allowed only when the stage policy
lists the path. Shell commands are NOT inspected here; the native sandbox and command rules handle them (see launch.build_settings).
Any malfunction denies the call (fail closed)."""
from __future__ import annotations

import json
import os
import sys
import time

from . import policy as pol

WRITE_TOOLS = {"Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path", "NotebookEdit": "notebook_path"}


def decide(root, stage, feature_rel, policy, tool, tool_input, cwd):
    """Return a denial reason, or None to allow."""
    key = WRITE_TOOLS.get(tool)
    if key is None:
        return None
    path = tool_input.get(key)
    if not path:
        return "%s call without a path" % tool
    ok, why = pol.StagePolicy(policy, stage, feature_rel).decide_write(root, path, cwd)
    return None if ok else why


def deny_output(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": "RIFF GUARD: %s. This stage may write only its own artifacts; do not look for another way. "
                                   "If the change is needed, say so in your report and let the developer re-enter the right stage." % reason}}


def _log(env, entry):
    root, session = env.get("RIFF_ROOT"), env.get("RIFF_SESSION", "")
    if not (root and session):
        return
    try:
        directory = os.path.join(root, ".git", "riff", "sessions")
        os.makedirs(directory, exist_ok=True)
        with open(os.path.join(directory, session + ".hooklog"), "a") as handle:
            handle.write(json.dumps(entry) + "\n")
    except OSError:
        pass


def main(stdin=None, stdout=None, env=None):
    stdin, stdout, env = stdin or sys.stdin, stdout or sys.stdout, env or os.environ
    try:
        data = json.load(stdin)
        tool, tinput = data.get("tool_name", ""), data.get("tool_input") or {}
        root, stage, feature = env.get("RIFF_ROOT"), env.get("RIFF_STAGE"), env.get("RIFF_FEATURE")
        if not (root and stage and feature):
            raise RuntimeError("RIFF_ROOT, RIFF_STAGE or RIFF_FEATURE is not set")
        reason = decide(os.path.realpath(root), stage, "specs/" + feature, pol.load_policy(), tool, tinput, data.get("cwd") or os.getcwd())
        _log(env, {"t": time.time(), "tool": tool, "decision": "deny" if reason else "allow", "reason": reason,
                       "target": tinput.get("file_path") or tinput.get("notebook_path")})
        if reason:
            stdout.write(json.dumps(deny_output(reason)))
    except Exception as exc:  # fail closed
        _log(env, {"t": time.time(), "tool": "?", "decision": "deny", "reason": "guard error: %s" % exc})
        stdout.write(json.dumps(deny_output("the guard could not evaluate this call (%s); denied by default" % exc)))
    return 0
