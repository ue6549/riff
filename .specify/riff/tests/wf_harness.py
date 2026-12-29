"""Run real `specify workflow` commands in a pseudo-terminal with scripted gate answers and a stub `claude` on PATH.
The scripted answers are an automated test of workflow mechanics, not human verification."""
import json
import os
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import time

from fixtures import *  # noqa

SPECIFY = shutil.which("specify") or os.path.expanduser("~/.local/bin/specify")
ANSI = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")


class WfRepo(Repo):
    def __init__(self):
        Repo.__init__(self, full=True)
        shutil.rmtree(self.path(".specify/riff"))
        shutil.copytree(os.path.join(REPO, ".specify"), self.path(".specify"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("runs", "__pycache__", "tests", "feature.json"))
        shutil.rmtree(self.path(".specify/workflows/runs"), ignore_errors=True)
        self.stubdir = self.path(".stub")
        os.makedirs(self.stubdir)
        stub = os.path.join(self.stubdir, "claude")
        shutil.copy(os.path.join(HERE, "stub_claude.py"), stub)
        os.chmod(stub, 0o755)
        self.modes = os.path.join(self.stubdir, "modes")
        self.log = os.path.join(self.stubdir, "log.jsonl")
        self.pids = os.path.join(self.stubdir, "pids")
        self.set_modes()
        self.git("add", "-f", "-A")
        self.git("commit", "-q", "-m", "workflow baseline")
        # keep the stub out of git status noise
        with open(self.path(".git/info/exclude"), "a") as handle:
            handle.write(".stub/\n")

    def set_modes(self, **modes):
        with open(self.modes, "w") as handle:
            handle.write("\n".join("%s=%s" % kv for kv in modes.items()) + "\n")

    def calls(self):
        if not os.path.isfile(self.log):
            return []
        return [json.loads(l) for l in open(self.log).read().splitlines() if l.strip()]

    def sessions(self):
        return [c for c in self.calls() if "stage" in c]

    def env(self, extra=None, path_prefix=None):
        env = dict(os.environ)
        env["PATH"] = (path_prefix if path_prefix is not None else self.stubdir) + os.pathsep + os.path.expanduser("~/.local/bin") + os.pathsep + env.get("PATH", "")
        env["CLAUDE_CONFIG_DIR"] = os.path.join(self.stubdir, "config")
        env.update({"STUB_MODES": self.modes, "STUB_LOG": self.log, "STUB_PIDS": self.pids, "TERM": "xterm", "STUB_TESTS_DIR": HERE})
        env.update(extra or {})
        return env

    def runs(self):
        d = self.path(".specify/workflows/runs")
        return sorted(os.listdir(d), key=lambda n: os.path.getmtime(os.path.join(d, n))) if os.path.isdir(d) else []

    def state(self, run_id=None):
        run_id = run_id or self.runs()[-1]
        return json.load(open(self.path(".specify/workflows/runs/%s/state.json" % run_id)))

    def step_status(self, run_id=None):
        """{step_id: status} flattened over the run, including steps inside if/workflow calls."""
        out = {}

        def walk(results):
            for key, value in (results or {}).items():
                if isinstance(value, dict) and "status" in value:
                    out[key] = value["status"]
                    walk(value.get("output", {}).get("steps") if isinstance(value.get("output"), dict) else None)
        walk(self.state(run_id)["step_results"])
        for event in self.log_events(run_id):  # steps of a nested workflow appear only in the log (with workflow_id and execution_path)
            if event.get("event") == "step_completed":
                out.setdefault(event["step_id"], event.get("status"))
        return out

    def step_text(self, step, run_id=None):
        """stderr of a step (the failure reason shown to the developer is the same text)."""
        text = []

        def walk(results):
            for key, value in (results or {}).items():
                if isinstance(value, dict):
                    if key == step:
                        text.append(json.dumps(value.get("output", {})))
        walk(self.state(run_id)["step_results"])
        return " ".join(text)

    def log_events(self, run_id=None):
        run_id = run_id or self.runs()[-1]
        return [json.loads(l) for l in open(self.path(".specify/workflows/runs/%s/log.jsonl" % run_id)).read().splitlines() if l.strip()]

    def step_order(self, run_id=None):
        return [e["step_id"] for e in self.log_events(run_id) if e.get("event") == "step_started"]

    def tags(self):
        return self.git("tag", "-l").stdout.split()

    def run(self, workflow_args, answers=(), timeout=120, actions=(), env=None, tty=True, cwd=None):
        return pty_run([SPECIFY, "workflow"] + list(workflow_args), cwd or self.root, self.env(env), answers, timeout, actions, tty)


def pty_run(cmd, cwd, env, answers=(), timeout=120, actions=(), tty=True):
    """Returns (text, exit_code). `actions`: list of (regex, fn(pid)) fired once when the regex appears in the output."""
    if not tty:
        proc = subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
        return ANSI.sub("", proc.stdout + proc.stderr), proc.returncode
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(cwd)
        os.execvpe(cmd[0], cmd, env)
    text, sent, fired, start = "", 0, set(), time.time()
    status, eof = None, False
    while time.time() - start < timeout:
        ready, _w, _x = select.select([fd], [], [], 0.3)
        if ready:
            try:
                data = os.read(fd, 65536)
            except OSError:
                data = b""
            if not data:
                eof = True
                break
            text += ANSI.sub("", data.decode("utf-8", "replace"))
        for index, (pattern, fn) in enumerate(actions):
            if index not in fired and re.search(pattern, text):
                fired.add(index)
                fn(pid)
        prompts = text.count("Choose [")
        while sent < prompts and sent < len(answers):
            time.sleep(0.3)
            os.write(fd, (answers[sent] + "\n").encode())
            sent += 1
        done, st = os.waitpid(pid, os.WNOHANG)
        if done:
            status = st
            break
    if status is None and eof:
        _p, status = os.waitpid(pid, 0)
    if status is None:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            _p, status = os.waitpid(pid, 0)
        except ChildProcessError:
            status = 0
        text += "\n[harness: timed out after %ds]" % timeout
    try:
        text += ANSI.sub("", os.read(fd, 65536).decode("utf-8", "replace"))
    except OSError:
        pass
    os.close(fd)
    return text, os.waitstatus_to_exitcode(status)


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    out = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return bool(out) and not out.startswith("Z")
