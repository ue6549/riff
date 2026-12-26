#!/usr/bin/env python3
"""Prepare a tiny disposable feature for the SHORT real-Claude runtime checks (docs/adlc/workflows.md, "Focused runtime checks").

    python3 .specify/riff/tests/runtime_check_setup.py /path/to/new/scratch/dir

Builds a scratch git repository from this working tree (nothing is written to your repository), with feature `001-mini-count` whose G1 and G2 are already
approved. It holds a tiny module under packages/lib with a passing test, and a spec, plan and test plan written for that module (data/practice/), so
Tasks and Analyze have real code to point at. Real Claude then has almost nothing to think about, so the sessions test the mechanics (launch,
permissions, terminal interaction, gates, termination), not engineering quality. Needs Node 18 or later for the module's tests. Then, in the scratch directory:

    export PATH="$HOME/.local/bin:$PATH"
    specify workflow run riff-g3 --input feature=001-mini-count"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fixtures  # noqa: E402
from riffsdd import approval, policy as pol, records  # noqa: E402

FID = "001-mini-count"
PRACTICE = os.path.join(HERE, "data", "practice")
SOURCES = {"cache.js": "packages/lib/src/cache.js", "cache.test.js": "packages/lib/test/cache.test.js", "package.json": "packages/lib/package.json"}
DOCUMENTS = {"spec.md": "spec.md", "requirements.md": "checklists/requirements.md", "plan.md": "plan.md", "test-plan.md": "test-plan.md"}


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, check=True)


def main(dest):
    dest = os.path.abspath(dest)
    if os.path.exists(dest):
        raise SystemExit("%s already exists; choose a new directory" % dest)
    repo = fixtures.REPO
    os.makedirs(dest)
    git(dest, "init", "-q", "-b", "runtime-check")
    git(dest, "config", "user.name", "Runtime Checker")
    git(dest, "config", "user.email", "check@example.invalid")
    for rel in (".specify", ".claude", "AGENTS.md", "CLAUDE.md", "docs/adlc", "docs/engineering", "docs/architecture", "docs/BACKLOG.md"):
        src = os.path.join(repo, rel)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dest, rel), ignore=shutil.ignore_patterns("runs", "__pycache__", "feature.json", "tests", "node_modules", "settings.local.json"))
        elif os.path.isfile(src):
            os.makedirs(os.path.dirname(os.path.join(dest, rel)) or dest, exist_ok=True)
            shutil.copy(src, os.path.join(dest, rel))
    shutil.rmtree(os.path.join(dest, ".specify", "workflows", "runs"), ignore_errors=True)
    for name, rel in SOURCES.items():
        os.makedirs(os.path.dirname(os.path.join(dest, rel)), exist_ok=True)
        shutil.copy(os.path.join(PRACTICE, name), os.path.join(dest, rel))
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "practice source")
    sha = git(dest, "rev-parse", "--short", "HEAD").stdout.strip()
    feature_dir = os.path.join(dest, "specs", FID)
    os.makedirs(os.path.join(feature_dir, "checklists"))
    for name, rel in DOCUMENTS.items():
        with open(os.path.join(feature_dir, rel), "w") as handle:
            handle.write(fixtures.read(os.path.join(PRACTICE, name)).replace("@SHA@", sha))
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "scratch baseline")
    from riffsdd.common import Feature
    feature, policy = Feature(dest, FID), pol.load_policy()
    approval.make_checkpoint(dest, feature, "g1", policy, "setup")
    approval.approve(dest, feature, "g1", policy, "setup")
    records.save(dest, feature, policy, "plan", "setup", "setup")
    approval.make_checkpoint(dest, feature, "g2", policy, "setup")
    approval.approve(dest, feature, "g2", policy, "setup")
    print("Scratch repository ready: %s\nFeature: %s (G1 and G2 approved)\nNext:\n  cd %s\n  export PATH=\"$HOME/.local/bin:$PATH\"\n  specify workflow run riff-g3 --input feature=%s" % (dest, FID, dest, FID))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
