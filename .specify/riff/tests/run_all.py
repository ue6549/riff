#!/usr/bin/env python3
"""The complete fast automated regression suite, one command:

    python3 .specify/riff/tests/run_all.py            # everything, 6 work units in parallel
    python3 .specify/riff/tests/run_all.py --workers 8
    python3 .specify/riff/tests/run_all.py --quick    # deterministic checks only (no workflow engine; about 90 seconds)
    python3 .specify/riff/tests/run_all.py -k Composed   # only work units whose id contains the text

Needs `specify` (Spec Kit 1.5.1) on PATH or in ~/.local/bin, git, python3 and bash. It never calls the real `claude`: agent sessions are simulated by tests/stub_claude.py.
Each test class runs in its own process in a disposable repository; nothing touches your working tree. Exit code 0 only if every test passed."""
import argparse
import os
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
QUICK_MODULES = ("test_validate", "test_planning", "test_explain", "test_unreadable", "test_assumptions", "test_readiness", "test_policy_hook", "test_approval", "test_g3", "test_routing_native", "test_runtime_setup")


HEAVY = ("test_fix_now", "test_pipeline", "test_review", "test_workflows")


def units():
    """Work units: one per test class, except the slow workflow modules, where every test is its own unit so the workers stay busy."""
    sys.path.insert(0, HERE)
    out = []
    for name in sorted(os.listdir(HERE)):
        if name.startswith("test_") and name.endswith(".py"):
            module = name[:-3]
            loaded = unittest.defaultTestLoader.loadTestsFromName(module)
            seen = []
            for suite in loaded:
                for case in suite:
                    cls = type(case).__name__
                    if module in HEAVY:
                        out.append((module, "%s.%s" % (cls, case._testMethodName)))
                    elif cls not in seen:
                        seen.append(cls)
                        out.append((module, cls))
    return out


def run_one(item):
    module, cls = item
    start = time.time()
    proc = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", "%s.%s" % (module, cls)], cwd=HERE, capture_output=True, text=True)
    tail = proc.stderr.strip().splitlines()
    summary = next((l for l in reversed(tail) if l.startswith(("OK", "FAILED"))), "no result")
    ran = next((l for l in reversed(tail) if l.startswith("Ran ")), "Ran ? tests")
    return item, proc.returncode, time.time() - start, ran, summary, proc.stderr


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("-k", dest="match", default="")
    args = ap.parse_args()
    items = units()
    if args.quick:
        items = [i for i in items if i[0] in QUICK_MODULES]
    if args.match:
        items = [i for i in items if args.match in "%s.%s" % i]
    # slowest first keeps the workers busy
    items.sort(key=lambda i: (i[0] not in HEAVY, i[0], i[1]))
    start = time.time()
    failed, tests = [], 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for item, code, seconds, ran, summary, stderr in pool.map(run_one, items):
            print("%-4s %-86s %5.0fs  %s" % ("ok" if code == 0 else "FAIL", "%s.%s" % item, seconds, summary), flush=True)
            tests += int(ran.split()[1]) if ran.split()[1].isdigit() else 0
            if code != 0:
                failed.append((item, stderr))
    total = len(items)
    print("\n%d tests in %d work units, %d work units failed, %.0fs" % (tests, total, len(failed), time.time() - start))
    for item, stderr in failed:
        print("\n===== %s.%s =====" % item)
        print("\n".join(l for l in stderr.splitlines() if "ResourceWarning" not in l)[-4000:])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
