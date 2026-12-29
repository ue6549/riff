"""Builders for valid (and deliberately broken) SDD artifacts, plus a disposable git repository."""
import os
import uuid
import time
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RIFF_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(RIFF_DIR))
sys.path.insert(0, RIFF_DIR)

from riffsdd import questions  # noqa: E402

READINESS_ROWS = "\n".join("| %s | %s | %s |" % (a["id"], "covered" if a["id"] in ("purpose", "behaviour") else "not applicable",
                           "FR-001, AC-001" if a["id"] in ("purpose", "behaviour") else
                           "no speed limit applies to this read" if a["id"] == "performance" else "not part of this read") for a in questions.areas())


def spec(ready=True, od_status="ANSWERED", extra_fr="", marker=False, approval_line="", passing="3/3"):
    state = "READY FOR G1 REVIEW. Reasons: all checks pass" if ready else "NOT READY. Reasons: OD-001 is open"
    blockers = "none" if ready else "OD-001"
    mark = " [NEEDS CLARIFICATION: which default?]" if marker else ""
    return """# Feature Specification: Cached item count

**Feature Branch**: `001-cache-count`

## Needs your attention

None

## Problem and Intent

Diagnostics code cannot read how many items a section caches.

## Scope

- **In scope**: read-only count for one section.
- **Out of scope**: Android.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Read the count (Priority: P1)

1. **AC-001** (covers FR-001): **Given** 3 cached items **When** the count is read **Then** it is 3.
2. **AC-002** (covers FR-002): **Given** an empty section **When** the count is read **Then** it is 0.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A consumer MUST be able to read the cached item count of a section.%s
- **FR-002**: An empty section MUST report 0.
%s
## Requirements Readiness Assessment *(mandatory, G1 input)*

| Area | Status | Requirements, open decision or reason |
|---|---|---|
%s

## Contract Conflicts

none found

## Open Decisions

| ID | Question | Why it matters | Options and consequences | Status | Answer, answerer, date |
|---|---|---|---|---|---|
| OD-001 | Which default? | acceptance | a or b | %s | 2026-12-22, maintainer: a |

## Success Criteria *(mandatory)*

- **SC-001**: Count matches the cache.

## Assumptions

- A-001 (`ASSUMED`): The cache is not resized during a read. Why: a read is short. If false: the count can be stale. Confirmed by maintainer, 2026-12-22

## G1 Record

- **Readiness result**: %s
- **Requirements checklist**: %s items passing
- **Open blockers**: %s
- **Awaiting G1 confirmation**: none
%s
""" % (mark, extra_fr, READINESS_ROWS, od_status, state, passing, blockers, approval_line)


def form(name):
    """A form as it is in the repository."""
    return read(os.path.join(REPO, ".specify", "templates", "overrides", name))


def read(path):
    with open(path) as handle:
        return handle.read()


def checklist(passing=3, total=3):
    items = "\n".join("- [%s] CHK%03d Condition %d holds. (FR-001, purpose)" % ("x" if i < passing else " ", i + 1, i + 1) for i in range(total))
    return """# Requirements Checklist: Cached item count

**Spec**: [spec.md](../spec.md)

## Checks
%s

## Summary
- **Passing**: %d/%d | **Readiness**: READY
""" % (items, passing, total)


def plan(outcome="READY FOR G2 REVIEW", rf=None, hd=None, blockers="none", extra=""):
    rf_text = "None found"
    if rf:
        rf_text = "\n".join("### %s: Empty section behavior\n- **Status**: %s\n- **Affects**: FR-002\n- **Finding**: unclear\n- **Question or decision needed**: what does an empty section return?" % (i, s) for i, s in rf)
    hd_rows = "".join("| %s | Which lock? | a / b | latency | %s |\n" % (i, s) for i, s in (hd or []))
    return """# Implementation Plan: Cached item count

## Needs your attention

None

## Summary

Add a read-only count method.

## Requirements Traceability

| Requirement | Design element | Test IDs | Notes |
|---|---|---|---|
| FR-001, AC-001 | LayoutCache::itemCount | TP-001 | |
| FR-002, AC-002 | empty section returns 0 | TP-002 | |

## Design Decisions

| ID | Decision | Rationale | Status | Requirements |
|---|---|---|---|---|
| D-01 | read under the existing lock | SRC cache.cpp:10 | PROPOSED | FR-001 |

## Human Decisions Required

| ID | Question | Options | Impact | Status |
|---|---|---|---|---|
%s
## Requirements Feedback

%s

## G2 Record

- **Readiness result**: %s. Reasons: test
- **Verification plan**: test-plan.md maps 2/2 requirements: yes
- **Open blockers**: %s
- **Awaiting G2 decision**: D-01

## Revision History

| Date | Change |
|---|---|
| 2026-12-22 | first plan |
%s
""" % (hd_rows, rf_text, outcome, blockers, extra)


def test_plan(status="PLANNED", log_rows=""):
    return """# Test Plan: Cached item count

## Verification Matrix

| Test ID | Covers | Layer | Oracle | Existing test to reuse, or NEW | Setup | Expected | Env | Status | Owner |
|---|---|---|---|---|---|---|---|---|---|
| TP-001 | AC-001, FR-001 | Unit | count equals 3 | NEW | 3 items | 3 | host | %s | dev |
| TP-002 | AC-002, FR-002 | Unit | count equals 0 | NEW | empty | 0 | host | PLANNED | dev |

## Layer Coverage Summary

| Layer | Status | Reason | Risk | Owner |
|---|---|---|---|---|
| Unit | PLANNED | | | dev |

## Requirement to Test Traceability

| Requirement | Test IDs | Gap |
|---|---|---|
| FR-001 | TP-001 | none |

## Known-Red Baseline and Verification Limits

None relevant.

## Coverage Gaps and Risks

| Gap | Requirement | Risk | Owner | Disposition |
|---|---|---|---|---|
| none | | | | |

## Baseline runs

| Test ID | Command | SHA | Env | Result | Outcome |
|---|---|---|---|---|---|
%s
""" % (status, log_rows)


def tasks(outcome="READY FOR ANALYSIS", tf=None, blockers="none", items=2, extra=""):
    """tf: [(id, status, stage)]"""
    tf_text = "None found"
    if tf:
        tf_text = "\n".join("### %s: Missing decision\n- **Status**: %s\n- **Responsible stage**: %s\n- **Affects**: FR-002\n- **Finding**: unclear\n- **Question or decision needed**: what now?" % t for t in tf)
    lines = "\n".join("- [ ] T%03d [US1] Do step %d in packages/lib/src/a.ts\n  - Outcome: step %d done\n  - Covers: FR-001, FR-002, AC-001 | Design: D-01 | Test-plan: TP-001" % (i + 1, i + 1, i + 1) for i in range(items))
    return """# Tasks: Cached item count

## Needs your attention

None

## Phase 1: Implementation

%s

## Upstream Feedback

%s

## Tasks Record

- **Readiness result**: %s. Reasons: test
- **Open blockers**: %s
%s
""" % (lines, tf_text, outcome, blockers, extra)


def analysis(outcome="READY FOR G3 REVIEW", af=None, blockers="none", extra=""):
    """af: [(id, status, severity, stage)]"""
    af_text = "None found"
    if af:
        af_text = "\n".join("### %s: Something to fix\n- **Status**: %s\n- **Severity**: %s\n- **Responsible stage**: %s\n- **Affects**: plan.md D-01\n- **Finding**: wrong\n- **Evidence**: src/a.ts:1\n- **Question or decision needed**: fix it" % t for t in af)
    return """# Analysis: Cached item count

## Needs your attention

None

## What was examined

Everything.

## Assessment

| Area | Result | Basis |
|---|---|---|
| Requirements | sound | read |

## Findings

%s

## Analysis Record

- **Readiness result**: %s. Reasons: test
- **Open blockers**: %s
%s
""" % (af_text, outcome, blockers, extra)


class Repo(object):
    """A disposable git repo with the Riff tooling copied in (policy + package), on a feature branch."""

    def __init__(self, full=False):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="riff-test-"))
        self.git("init", "-q", "-b", "feature-test")
        self.git("config", "user.name", "Test Approver")
        self.git("config", "user.email", "t@example.invalid")
        shutil.copytree(RIFF_DIR, os.path.join(self.root, ".specify", "riff"), ignore=shutil.ignore_patterns("__pycache__", "tests"))
        for rel in ((".specify/scripts", ".specify/templates", ".specify/memory") if full else (".specify/templates",)):
            src = os.path.join(REPO, rel)
            if os.path.isdir(src):
                shutil.copytree(src, os.path.join(self.root, rel))
        for stage in ("specify", "clarify", "plan", "tasks", "analyze"):
            self.write(".claude/skills/speckit-%s/SKILL.md" % stage, "stub skill\n")
        self.write("AGENTS.md", "agents\n")
        self.write("docs/readme.md", "docs\n")
        self.write("packages/lib/src/a.ts", "export const a = 1;\n")
        self.commit("baseline")

    def git(self, *args, check=True):
        return subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True, check=check)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def write(self, rel, text):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w") as handle:
            handle.write(text)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, "--allow-empty")

    def feature(self, fid="001-cache-count", **kw):
        from riffsdd.common import Feature
        return Feature(self.root, fid)

    def g1_files(self, fid="001-cache-count", reviewed=True, **kw):
        """A written specification and checklist. By default Clarify has already run for it, as for any spec that reached G1."""
        self.write("specs/%s/spec.md" % fid, spec(**kw))
        self.write("specs/%s/checklists/requirements.md" % fid, checklist())
        if reviewed:
            self.session(fid, "clarify")

    def session(self, fid, stage, **changed):
        """A session record as the launcher writes it; by default one that ended normally."""
        from riffsdd import scope
        record = dict({"feature": fid, "stage": stage, "status": "ended", "termination": "exited", "exit_code": 0, "started_at": time.time(),
                       "run_id": "fixture", "attempt": 1, "session": str(uuid.uuid4())}, **changed)
        scope.save(self.root, record["session"], record)

    def g2_files(self, fid="001-cache-count", **kw):
        self.write("specs/%s/plan.md" % fid, plan(**kw))
        self.write("specs/%s/test-plan.md" % fid, test_plan())

    def tags(self):
        return self.git("tag", "-l", "riff/*").stdout.split()

    def g3_files(self, fid="001-cache-count", tasks_kw=None, analysis_kw=None):
        self.write("specs/%s/tasks.md" % fid, tasks(**(tasks_kw or {})))
        self.write("specs/%s/analysis.md" % fid, analysis(**(analysis_kw or {})))

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)
