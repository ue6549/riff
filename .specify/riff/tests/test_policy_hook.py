import io
import json
import os
import unittest

from fixtures import *  # noqa
from riffsdd import hook, launch, policy as pol, scope
from riffsdd.common import Fail

FID = "001-cache-count"


class Policy(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.g1_files()
        self.r.g2_files()
        self.p = pol.load_policy()

    def tearDown(self):
        self.r.cleanup()

    def sp(self, stage):
        return pol.StagePolicy(self.p, stage, "specs/" + FID)

    def test_matrix(self):
        spec, plan = "specs/%s/spec.md" % FID, "specs/%s/plan.md" % FID
        self.assertTrue(self.sp("specify").write_allowed(spec))
        self.assertTrue(self.sp("clarify").write_allowed("specs/%s/checklists/requirements.md" % FID))
        self.assertFalse(self.sp("specify").write_allowed(plan))
        self.assertFalse(self.sp("clarify").write_allowed("specs/%s/research.md" % FID))
        for name in ("plan.md", "test-plan.md", "research.md", "data-model.md", "contracts/api.md"):
            self.assertTrue(self.sp("plan").write_allowed("specs/%s/%s" % (FID, name)), name)
        self.assertFalse(self.sp("plan").write_allowed(spec))
        self.assertFalse(self.sp("plan").write_allowed("specs/%s/checklists/requirements.md" % FID))
        self.assertFalse(self.sp("plan").write_allowed("specs/%s/quickstart.md" % FID))
        self.assertFalse(self.sp("plan").write_allowed("specs/002-other/plan.md"))
        for stage in ("specify", "clarify", "plan"):
            for rel in ("packages/lib/src/a.ts", "docs/readme.md", "AGENTS.md", ".claude/skills/x", ".specify/riff/policy.json", ".git/refs/tags/x", ".specify/workflows/runs/1/state.json"):
                self.assertFalse(self.sp(stage).write_allowed(rel), (stage, rel))

    def test_normalization_blocks_traversal_and_symlinks(self):
        sp = self.sp("plan")
        root = self.r.root
        self.assertFalse(sp.decide_write(root, root + "/specs/%s/../%s/spec.md" % (FID, FID))[0])
        os.symlink(root + "/docs", root + "/specs/%s/contracts-link" % FID)
        self.assertFalse(sp.decide_write(root, root + "/specs/%s/contracts-link/readme.md" % FID)[0])

    def test_every_write_outside_the_repository_is_refused(self):
        root = self.r.root
        outside = (os.path.expanduser("~/.zshenv"), os.path.expanduser("~/.aws/credentials"), os.path.expanduser("~/.claude/settings.json"),
                   os.path.join(os.path.dirname(root), "other-project", "src", "a.ts"), root + "-other/specs/%s/spec.md" % FID,
                   "../other-project/a.ts", "/tmp/scratch.txt")
        os.symlink(os.path.dirname(root), root + "/specs/%s/checklists/out-link" % FID)
        outside += (root + "/specs/%s/checklists/out-link/other-project/a.ts" % FID,)
        for stage in self.p["stages"]:
            for path in outside:
                ok, why = self.sp(stage).decide_write(root, path)
                self.assertFalse(ok, (stage, path))
                self.assertIn("outside the repository", why)
                reason = hook.decide(root, stage, "specs/" + FID, self.p, "Write", {"file_path": path}, root)
                self.assertTrue(reason, (stage, path))

    def test_session_command_loads_no_mcp_server(self):
        args = launch.session_args("claude", "/s.json", self.r.root, "plan", self.r.feature(), self.p, "SID", "RUN", "", "")
        self.assertIn("--strict-mcp-config", args)
        self.assertNotIn("--mcp-config", args)
        denied = [a for a in args if a.startswith("--disallowedTools=")]
        self.assertEqual(len(denied), 1)
        self.assertIn("mcp__*", denied[0].split("=", 1)[1].split(","))
        self.assertTrue(args[-1].startswith("/speckit-plan"), "the prompt stays the last argument")

    def session_command(self, stage):
        return launch.session_args("claude", "s.json", self.r.root, stage, self.r.feature(), self.p, "sid", "run", "a change", "")

    def test_the_command_offers_exactly_the_allowed_tools_for_each_stage(self):
        base = ["Read", "Write", "Edit", "Bash", "Glob", "Grep", "AskUserQuestion"]
        expected = {"specify": base, "clarify": base, "plan": base + ["WebSearch", "WebFetch"], "tasks": base, "analyze": base}
        self.assertEqual(set(expected), set(self.p["stages"]))
        for stage, tools in expected.items():
            args = self.session_command(stage)
            self.assertEqual([a for a in args if a.startswith("--tools")], ["--tools=" + ",".join(tools)], stage)
            self.assertTrue(args[[a.startswith("--tools=") for a in args].index(True) + 1].startswith("--"), "a flag, not the prompt, follows --tools")

    def test_the_policy_names_tools_generically_and_unknown_or_missing_lists_fail(self):
        for stage, cfg in self.p["stages"].items():
            self.assertLessEqual(set(cfg["tools"]), {"read", "write", "shell", "search", "ask", "web"}, stage)
        for tools in (["read", "telepathy"], [], None):
            bad = json.loads(json.dumps(self.p))
            bad["stages"]["tasks"]["tools"] = tools
            with self.assertRaises(Fail, msg=repr(tools)):
                launch.claude_tools(bad, "tasks")

    def test_session_settings_turn_off_artifacts_easel_the_advisor_and_memory(self):
        for stage in self.p["stages"]:
            settings = launch.build_settings(self.r.root, stage, self.r.feature(), self.p)
            self.assertIs(settings.get("enableArtifact"), False, stage)
            self.assertEqual(settings.get("enabledPlugins"), {"cc-plugin-easel@builtin": False}, stage)
            self.assertEqual(settings.get("env"), {"CLAUDE_CODE_DISABLE_ADVISOR_TOOL": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}, stage)

    def test_session_settings_turn_off_claude_ai_connectors(self):
        for stage in self.p["stages"]:
            settings = launch.build_settings(self.r.root, stage, self.r.feature(), self.p)
            self.assertIs(settings.get("disableClaudeAiConnectors"), True, stage)

    def test_sandbox_deny_list_matches_stage(self):
        root = self.r.root
        plan_deny = set(self.sp("plan").sandbox_deny_paths(root))
        specify_deny = set(self.sp("specify").sandbox_deny_paths(root))
        self.assertIn(root + "/specs/%s/spec.md" % FID, plan_deny)
        self.assertNotIn(root + "/specs/%s/plan.md" % FID, plan_deny)
        self.assertIn(root + "/specs/%s/plan.md" % FID, specify_deny)
        self.assertNotIn(root + "/specs/%s/spec.md" % FID, specify_deny)
        self.assertIn(root + "/docs", plan_deny)
        self.assertIn(root + "/.specify", plan_deny)
        self.assertIn(root + "/.claude", plan_deny)
        self.assertIn(root + "/.git/refs", plan_deny)
        self.assertNotIn(root + "/.git/index", plan_deny)

    def test_settings_come_from_the_policy_and_are_session_scoped(self):
        root = self.r.root
        settings = launch.build_settings(root, "plan", self.r.feature(), self.p)
        self.assertEqual(set(settings), {"hooks", "sandbox", "disableClaudeAiConnectors", "enableArtifact", "enabledPlugins", "env"})  # permissions are never touched
        self.assertFalse(settings["sandbox"]["allowUnsandboxedCommands"])
        self.assertEqual(settings["hooks"]["PreToolUse"][0]["matcher"], "Write|Edit|MultiEdit|NotebookEdit")  # no Bash parsing
        self.assertNotIn("autoAllowBashIfSandboxed", settings["sandbox"])
        self.assertEqual(settings["sandbox"]["filesystem"]["denyWrite"], self.sp("plan").sandbox_deny_paths(root))

    def test_command_line_deny_rules_come_from_the_same_policy(self):
        rules = launch.disallowed_tools(self.r.root, "plan", self.r.feature(), self.p)
        self.assertIn("Edit(specs/%s/spec.md)" % FID, rules)
        self.assertNotIn("Edit(specs/%s/plan.md)" % FID, rules)
        self.assertIn("Edit(docs/**)", rules)
        self.assertIn("Edit(.specify/**)", rules)
        self.assertTrue(all(r.startswith("Edit(") for r in rules))
        specify = launch.disallowed_tools(self.r.root, "specify", self.r.feature(), self.p)
        self.assertIn("Edit(specs/%s/plan.md)" % FID, specify)
        self.assertNotIn("Edit(specs/%s/spec.md)" % FID, specify)


class Hook(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.g1_files()
        self.root = self.r.root
        self.policy = pol.load_policy()

    def tearDown(self):
        self.r.cleanup()

    def d(self, tool, stage="plan", **inp):
        return hook.decide(self.root, stage, "specs/" + FID, self.policy, tool, inp, self.root)

    def test_write_tools(self):
        self.assertIsNone(self.d("Write", file_path=self.root + "/specs/%s/plan.md" % FID))
        self.assertIsNone(self.d("Edit", file_path=self.root + "/specs/%s/test-plan.md" % FID))
        for path in ("/specs/%s/spec.md" % FID, "/docs/readme.md", "/.claude/settings.json", "/.specify/riff/policy.json", "/.specify/workflows/riff-g1/workflow.yml",
                     "/AGENTS.md", "/packages/lib/src/a.ts", "/NEWROOT.md", "/specs/%s/extra.md" % FID):
            self.assertIsNotNone(self.d("Write", file_path=self.root + path), path)
        self.assertIsNotNone(self.d("NotebookEdit", notebook_path=self.root + "/docs/n.ipynb"))
        self.assertIsNotNone(self.d("Write"))

    def test_specify_cannot_write_planning_artifacts_and_plan_cannot_write_requirements(self):
        self.assertIsNone(self.d("Write", stage="specify", file_path=self.root + "/specs/%s/spec.md" % FID))
        self.assertIsNone(self.d("Write", stage="clarify", file_path=self.root + "/specs/%s/checklists/requirements.md" % FID))
        for stage in ("specify", "clarify"):
            for name in ("plan.md", "test-plan.md", "research.md", "data-model.md"):
                self.assertIsNotNone(self.d("Write", stage=stage, file_path=self.root + "/specs/%s/%s" % (FID, name)), (stage, name))
        self.assertIsNotNone(self.d("Write", stage="plan", file_path=self.root + "/specs/%s/checklists/requirements.md" % FID))

    def test_shell_commands_are_not_inspected_by_the_hook(self):
        # Shell isolation is the native sandbox's job; the hook must not pretend to parse commands.
        self.assertIsNone(self.d("Bash", command="rm -rf docs"))
        self.assertIsNone(hook.decide(self.root, "plan", "specs/" + FID, self.policy, "Read", {}, self.root))

    def test_main_fails_closed_on_bad_input_and_missing_context(self):
        env = {"RIFF_ROOT": self.root, "RIFF_STAGE": "plan", "RIFF_FEATURE": FID, "RIFF_SESSION": "s2"}
        out = io.StringIO()
        hook.main(io.StringIO("not json"), out, env)
        self.assertEqual(json.loads(out.getvalue())["hookSpecificOutput"]["permissionDecision"], "deny")
        out = io.StringIO()
        hook.main(io.StringIO(json.dumps({"tool_name": "Write", "tool_input": {"file_path": self.root + "/specs/%s/plan.md" % FID}, "cwd": self.root})), out, {"RIFF_SESSION": "s2"})
        self.assertEqual(json.loads(out.getvalue())["hookSpecificOutput"]["permissionDecision"], "deny")
        out = io.StringIO()
        hook.main(io.StringIO(json.dumps({"tool_name": "Write", "tool_input": {"file_path": self.root + "/specs/%s/plan.md" % FID}, "cwd": self.root})), out, env)
        self.assertEqual(out.getvalue(), "")  # allowed: no output

    def test_hook_log_records_calls(self):
        env = {"RIFF_ROOT": self.root, "RIFF_STAGE": "plan", "RIFF_FEATURE": FID, "RIFF_SESSION": "s3"}
        for path in ("/docs/a.md", "/specs/%s/plan.md" % FID):
            hook.main(io.StringIO(json.dumps({"tool_name": "Write", "tool_input": {"file_path": self.root + path}, "cwd": self.root})), io.StringIO(), env)
        lines = [json.loads(l) for l in read(os.path.join(scope.sessions_dir(self.root), "s3.hooklog")).splitlines()]
        self.assertEqual([l["decision"] for l in lines], ["deny", "allow"])

    def test_sandbox_absence_fails_closed(self):
        real = launch.sandbox_available
        launch.sandbox_available = lambda: False
        try:
            with self.assertRaises(Exception) as cm:
                launch.static_checks()
        finally:
            launch.sandbox_available = real
        self.assertIn("sandbox", str(cm.exception).lower())

    def test_selftest_passes_and_detects_broken_hook(self):
        settings = launch.build_settings(self.root, "plan", self.r.feature(), pol.load_policy())
        launch.selftest_hook(self.root, settings, "plan", self.r.feature(), "sid")
        settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"] = "true"
        with self.assertRaises(Exception) as cm:
            launch.selftest_hook(self.root, settings, "plan", self.r.feature(), "sid")
        self.assertIn("self-test", str(cm.exception))


class Scope(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.g1_files()
        self.r.commit("g1")

    def tearDown(self):
        self.r.cleanup()

    def test_changes_and_git_violations(self):
        before = scope.snapshot(self.r.root)
        self.r.write("docs/readme.md", "changed\n")
        self.r.write("specs/%s/plan.md" % FID, "p\n")
        os.remove(self.r.path("AGENTS.md"))
        after = scope.snapshot(self.r.root)
        self.assertEqual(scope.changes(before, after), [("AGENTS.md", "deleted"), ("docs/readme.md", "modified"), ("specs/%s/plan.md" % FID, "added")])
        self.assertEqual(scope.git_violations(before, after), [])
        self.r.git("tag", "sneaky")
        self.r.commit("sneaky")
        after = scope.snapshot(self.r.root)
        problems = " ".join(scope.git_violations(before, after))
        self.assertIn("HEAD moved", problems)
        self.assertIn("refs changed", problems)

    def test_pre_existing_dirty_files_are_not_violations(self):
        self.r.write("docs/readme.md", "developer edit before the session\n")
        before = scope.snapshot(self.r.root)
        self.r.write("specs/%s/spec.md" % FID, spec() + "\nagent\n")
        after = scope.snapshot(self.r.root)
        self.assertEqual([p for p, _k in scope.changes(before, after)], ["specs/%s/spec.md" % FID])


if __name__ == "__main__":
    unittest.main()
