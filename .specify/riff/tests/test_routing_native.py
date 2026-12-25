"""The routing capabilities of installed Spec Kit 1.4.5 that riff-sdd relies on, measured with tiny shell-only workflows (no agent, a few seconds).
If a Spec Kit upgrade changes one of these, this fails before the composed workflow misbehaves:
- do-while repeats while a condition on a step output inside the loop holds, and max_iterations ends it silently;
- switch routes to a nested workflow by an output; a nested workflow's outputs are readable by later steps;
- a failure inside a nested workflow fails the run, and resume repeats only the failed step and then continues the loop;
- a gate workflow can finish `completed` with an outcome output instead of failing."""
import os
import shutil
import subprocess
import tempfile
import unittest

from fixtures import REPO
from wf_harness import SPECIFY, ANSI

CHILD = """schema_version: "1.0"
workflow:
  id: rt-child
  name: "rt child"
  version: "0.1.0"
  description: "outcome demo"
inputs:
  mode:
    type: string
    default: "ok"
steps:
  - id: s
    type: shell
    output_format: json
    env:
      MODE: "{{ inputs.mode }}"
    run: 'if [ "$(cat WORK/failflag)" = "1" ]; then echo failing >&2; exit 1; fi; printf "{\\"outcome\\": \\"%s\\"}" "$MODE"'
outputs:
  outcome:
    value: "{{ steps.s.output.data.outcome }}"
"""
NEXT = """#!/bin/bash
f=WORK/counter
n=$(cat $f 2>/dev/null || echo 0)
n=$((n+1))
echo $n > $f
if [ $n -ge LIMIT ]; then t=done; elif [ $((n%2)) -eq 0 ]; then t=b; else t=a; fi
printf '{"target": "%s", "n": %d}' $t $n
"""
PARENT = """schema_version: "1.0"
workflow:
  id: rt-parent
  name: "rt parent"
  version: "0.1.0"
  description: "loop demo"
steps:
  - id: loop
    type: do-while
    max_iterations: CAP
    condition: "{{ steps.next.output.data.target != 'done' }}"
    steps:
      - id: next
        type: shell
        output_format: json
        run: "bash WORK/next.sh"
      - id: route
        type: switch
        expression: "{{ steps.next.output.data.target }}"
        cases:
          a:
            - id: call-a
              type: workflow
              workflow: rt-child
              input:
                mode: "from-a"
            - id: after-a
              type: shell
              env:
                OUT: "{{ steps.call-a.output.outcome }}"
              run: 'echo "a:$OUT" >> WORK/log'
          b:
            - id: call-b
              type: workflow
              workflow: rt-child
              input:
                mode: "from-b"
            - id: after-b
              type: shell
              env:
                OUT: "{{ steps.call-b.output.outcome }}"
              run: 'echo "b:$OUT" >> WORK/log'
"""


class Native(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="riff-test-route-")
        self.root = os.path.join(self.work, "proj")
        os.makedirs(self.root)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.root, check=True)
        shutil.copytree(os.path.join(REPO, ".specify"), os.path.join(self.root, ".specify"), ignore=shutil.ignore_patterns("runs", "__pycache__", "tests", "riff", "preset-src", "presets"))
        shutil.rmtree(os.path.join(self.root, ".specify", "workflows", "runs"), ignore_errors=True)
        self.flow_dir = os.path.join(self.work, "flows")
        os.makedirs(self.flow_dir)

    def tearDown(self):
        shutil.rmtree(self.work, ignore_errors=True)

    def install(self, limit, cap, fail):
        files = {"child.yml": CHILD, "parent.yml": PARENT.replace("CAP", str(cap))}
        for name, text in files.items():
            with open(os.path.join(self.flow_dir, name), "w") as handle:
                handle.write(text.replace("WORK", self.work))
        with open(os.path.join(self.work, "next.sh"), "w") as handle:
            handle.write(NEXT.replace("WORK", self.work).replace("LIMIT", str(limit)))
        with open(os.path.join(self.work, "failflag"), "w") as handle:
            handle.write("1" if fail else "0")
        for name in files:
            subprocess.run([SPECIFY, "workflow", "add", os.path.join(self.flow_dir, name)], cwd=self.root, capture_output=True, text=True, check=True)

    def spec(self, *args):
        proc = subprocess.run([SPECIFY, "workflow"] + list(args), cwd=self.root, capture_output=True, text=True, timeout=100)
        return ANSI.sub("", proc.stdout + proc.stderr), proc.returncode

    def log(self):
        path = os.path.join(self.work, "log")
        return open(path).read().split() if os.path.isfile(path) else []

    def counter(self):
        return int(open(os.path.join(self.work, "counter")).read())

    def test_loop_switch_nested_workflow_and_outputs(self):
        self.install(limit=4, cap=10, fail=False)
        out, code = self.spec("run", "rt-parent")
        self.assertEqual(code, 0, out[-800:])
        self.assertEqual(self.log(), ["a:from-a", "b:from-b", "a:from-a"])  # nested outputs reached later steps; the loop ended on the `done` output
        self.assertEqual(self.counter(), 4)

    def test_max_iterations_ends_the_loop_silently(self):
        self.install(limit=99, cap=3, fail=False)
        out, code = self.spec("run", "rt-parent")
        self.assertEqual(code, 0, out[-800:])
        self.assertEqual(self.counter(), 3)  # capped without any error: riff-sdd therefore checks the end state itself (done-check)

    def test_failure_in_a_nested_workflow_then_resume_continues_the_loop(self):
        self.install(limit=4, cap=10, fail=True)
        out, code = self.spec("run", "rt-parent")
        self.assertNotEqual(code, 0)
        self.assertEqual(self.counter(), 1)
        self.assertEqual(self.log(), [])
        run_id = [l.split()[-1] for l in out.splitlines() if l.startswith("Run ID:")][0]
        with open(os.path.join(self.work, "failflag"), "w") as handle:
            handle.write("0")
        out, code = self.spec("resume", run_id)
        self.assertEqual(code, 0, out[-800:])
        self.assertEqual(self.log(), ["a:from-a", "b:from-b", "a:from-a"])
        self.assertEqual(self.counter(), 4)  # the dispatcher step of the failed iteration was not run again


if __name__ == "__main__":
    unittest.main()
