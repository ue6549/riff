"""Nothing important only in the chat: the `Needs your attention` list on the approval screens, stopped sessions, and the plan, task and
analysis forms made before their sessions."""
import os
import time
import io
import unittest
from unittest import mock

from fixtures import *  # noqa
from riffsdd import assumptions, launch, scope, stages, validate
from riffsdd.common import Fail

FID = "001-cache-count"
ITEM = ("A script failed: setup-plan.sh could not create a temporary file, so plan.md was written by hand. Why it matters: the form may "
        "differ from the current one. You can: compare it with the plan template before you approve.")


class Base(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()

    def tearDown(self):
        self.r.cleanup()

    def session(self, stage, started, termination="exited", code=0, status="ended", run_id="r1"):
        sid = "%s-%d" % (stage, started)
        data = {"session": sid, "stage": stage, "feature": FID, "run_id": run_id, "attempt": 1, "started_at": started, "status": status}
        if status == "ended":
            data.update(termination=termination, exit_code=code)
        scope.save(self.r.root, sid, data)


class Screen(Base):
    def test_every_approval_starts_with_the_lists_of_its_documents_and_shows_each_item_whole(self):
        self.r.g1_files()
        self.r.g2_files()
        self.r.g3_files()
        for gate, names in (("g1", ("spec.md",)), ("g2", ("plan.md",)), ("g3", ("tasks.md", "analysis.md"))):
            for name in names:
                rel = "specs/%s/%s" % (FID, name)
                text = read(self.r.path(rel))
                self.assertIn("## Needs your attention\n\nNone", text)
                self.r.write(rel, text.replace("## Needs your attention\n\nNone", "## Needs your attention\n\n- %s: %s" % (name, ITEM)))
            said = assumptions.for_gate(self.f, gate)
            self.assertTrue(said.startswith("NEEDS YOUR ATTENTION:\n    - %s: A script failed" % names[0]), said)
            for name in names:
                self.assertIn("%s: %s" % (name, ITEM), " ".join(said.split()))  # wrapped, never cut
                self.assertIn("specs/%s/%s" % (FID, name), said)

    def test_a_stopped_session_is_added_to_the_screen_of_its_approval_only(self):
        self.r.g1_files()
        self.r.g2_files()
        self.session("plan", 1000, termination="timeout", code=143)
        self.session("plan", 2000)
        said = " ".join(assumptions.for_gate(self.f, "g2").split())
        self.assertIn("NEEDS YOUR ATTENTION: - The plan session started", said)
        self.assertIn("was stopped: it reached its time limit.", said)
        self.assertEqual(said.count("was stopped"), 1)
        self.assertNotIn("was stopped", assumptions.for_gate(self.f, "g1"))


class Sessions(Base):
    def test_the_next_opening_message_says_the_last_session_was_stopped(self):
        self.assertEqual(launch.stopped_note(self.r.root, FID), "")
        self.session("clarify", 1000)
        self.assertEqual(launch.stopped_note(self.r.root, FID), "")
        self.session("plan", 2000, termination="timeout", code=143)
        note = launch.stopped_note(self.r.root, FID)
        self.assertIn("was stopped: it reached its time limit. Before anything else, look in the documents for questions that are still open", note)
        self.assertIn(note, launch.initial_prompt("plan", self.f, "", "", stopped=note))
        self.session("plan", 3000, status="started")
        self.assertIn("no end was recorded", launch.stopped_note(self.r.root, FID))
        self.session("plan", 4000, run_id="r2")
        self.assertEqual(launch.stopped_note(self.r.root, FID), "")

    def test_the_session_is_started_with_that_message(self):
        self.r.g1_files()
        self.session("plan", int(time.time()) + 60, termination="signal-SIGHUP", code=-1)
        seen = []

        real = launch.subprocess.Popen

        def stop_here(args, *more, **kw):
            if args[0] != "/bin/true":  # the git calls on the way there
                return real(args, *more, **kw)
            seen.append(args)
            raise KeyboardInterrupt

        with mock.patch.object(launch.sys.stdin, "isatty", return_value=True), mock.patch.object(launch.os, "ttyname", return_value=os.devnull), \
                mock.patch.object(launch.shutil, "which", return_value="/bin/true"), mock.patch.object(launch, "static_checks"), \
                mock.patch.object(launch, "selftest_hook"), mock.patch.object(launch.scope, "snapshot", return_value={}), \
                mock.patch.object(launch.subprocess, "Popen", side_effect=stop_here):
            with self.assertRaises(KeyboardInterrupt):
                launch.launch(self.r.root, "plan", self.f, "r2")
        self.assertIn("The session before this one (plan", seen[0][-1])
        self.assertIn("the terminal or the workflow was closed", seen[0][-1])

    def test_every_stage_is_told_to_write_before_it_asks_and_never_to_work_around_a_failure(self):
        for stage in launch.STAGE_PERSONA:
            said = launch.system_prompt(stage, self.f, "s", "r")
            self.assertIn("Before you ask me a question, write it in your document as open.", said)
            self.assertIn("When you change your mind about a decision, write that in the document before you tell or ask me.", said)
            self.assertIn("never work around it silently", said)
            self.assertIn("Read files with your file-reading tool, not with shell commands such as sed.", said)
            self.assertIn("goes there only if it changed the result or left something unchecked", said)


class ContinueQuestion(unittest.TestCase):
    """Which stopped session is offered, and what each answer does."""

    def setUp(self):
        self.r = Repo(full=True)
        self.said = []

    def tearDown(self):
        self.r.cleanup()

    def record(self, sid, stage, at, stopped=True, feature=FID):
        scope.save(self.r.root, sid, {"session": sid, "stage": stage, "feature": feature, "started_at": at, "status": "ended",
                                      "termination": "timeout" if stopped else "exited", "exit_code": 143 if stopped else 0})

    def choose(self, typed, stage="plan", chat="/a/chat"):
        with mock.patch.object(launch, "chat_file", return_value=chat):
            ev = launch.choose_continue(self.r.root, stage, FID, self.said.append, io.StringIO(typed))
        return ev and ev["session"]

    def test_only_the_last_session_of_the_same_stage_and_feature(self):
        self.record("old-plan", "plan", 1)
        self.record("tasks", "tasks", 3)
        self.record("other-feature", "plan", 4, feature="002-other")
        self.assertEqual(self.choose("1\n"), "old-plan")
        self.assertIsNone(self.choose("1\n", stage="analyze"))  # a new stage starts fresh, whatever stopped before it
        self.record("good-plan", "plan", 5, stopped=False)
        self.said = []
        self.assertIsNone(self.choose("1\n"))  # the last one ended normally: an earlier stopped one is not offered
        self.assertEqual(self.said, [])

    def test_the_answers(self):
        self.record("s", "plan", 1)
        self.assertEqual(self.choose("yes\n\n1\n"), "s")  # asked again until 1 or 2
        self.assertIsNone(self.choose("2\n"))
        self.assertIsNone(self.choose(""))
        self.said = []
        self.assertIsNone(self.choose("1\n", chat=None))
        self.assertIn("no longer exists", "".join(self.said))
        self.assertNotIn("Choose", "".join(self.said))

    def test_the_old_chat_gets_this_sessions_rules(self):
        self.assertEqual(launch.continue_args("OLD"), ["--resume", "OLD", "--fork-session", "--system-prompt-snapshot", "off"])


class PlanForm(unittest.TestCase):
    def setUp(self):
        self.r = Repo(full=True)
        self.r.g1_files()
        self.f = self.r.feature()
        self.plan = self.r.path("specs/%s/plan.md" % FID)

    def tearDown(self):
        self.r.cleanup()

    def test_plan_md_is_there_before_the_session_and_a_written_one_is_kept(self):
        seen = []
        with mock.patch.object(stages.launch, "launch", side_effect=lambda *a, **k: seen.append(os.path.isfile(self.plan) and read(self.plan))), \
                mock.patch.object(stages, "post_session"), mock.patch.object(stages, "document_problems", return_value=[]), \
                mock.patch.object(stages, "incomplete", return_value=[]):
            stages.run_sessions(self.r.root, self.f, "plan", "r1")
            self.assertIn("# Implementation Plan: [FEATURE]", seen[0])
            self.r.write("specs/%s/plan.md" % FID, plan())
            stages.run_sessions(self.r.root, self.f, "plan", "r1")
        self.assertEqual(seen[1], plan())

    def test_an_unfilled_form_counts_as_no_plan_yet(self):
        stages.make_form(self.r.root, self.f, "plan")
        self.assertEqual(stages.check_errors(self.f, "plan"), [])
        self.assertIn("there is no plan yet", stages.route_g2(self.r.root, self.f)["reasons"])
        self.r.write("specs/%s/plan.md" % FID, plan())
        self.assertNotIn("there is no plan yet", stages.route_g2(self.r.root, self.f)["reasons"])


class TaskAndAnalysisForms(unittest.TestCase):
    DOCS = (("tasks", "tasks.md", "tasks-template.md", validate.validate_tasks), ("analyze", "analysis.md", "analysis-template.md", validate.validate_analysis))

    def setUp(self):
        self.r = Repo(full=True)
        self.r.g1_files()
        self.r.g2_files()
        self.f = self.r.feature()

    def tearDown(self):
        self.r.cleanup()

    def rel(self, name):
        return "specs/%s/%s" % (FID, name)

    def test_the_document_is_there_before_the_session_and_a_written_one_is_kept(self):
        for stage, name, template, _check in self.DOCS:
            seen = []
            path = self.r.path(self.rel(name))
            with mock.patch.object(stages.launch, "launch", side_effect=lambda *a, **k: seen.append(os.path.isfile(path) and read(path))), \
                    mock.patch.object(stages, "post_session"), mock.patch.object(stages, "document_problems", return_value=[]), \
                    mock.patch.object(stages, "incomplete", return_value=[]):
                stages.run_sessions(self.r.root, self.f, stage, "r1")
                self.r.write(self.rel(name), "written\n")
                stages.run_sessions(self.r.root, self.f, stage, "r1")
            self.assertEqual(seen, [form(template), "written\n"], stage)

    def test_an_unfilled_form_is_never_an_existing_task_list_or_a_finished_analysis(self):
        for stage, name, _template, check in self.DOCS:
            stages.make_form(self.r.root, self.f, stage)
            for strict in (False, True):
                report = check(self.f, strict=strict)[0]
                self.assertEqual([c for c, _m, _a in report.errors], ["TEMPLATE_UNTOUCHED"], (name, report.errors))
            self.assertEqual(stages.check_errors(self.f, stage), [], "the next session is not told that the form has mistakes")
        route = stages.route_g3(self.r.root, self.f)
        self.assertEqual(route["tasks_reasons"], ["there is no task list yet"])
        self.r.write(self.rel("tasks.md"), tasks())
        with mock.patch.object(stages.records, "problems", return_value=[]):
            route = stages.route_g3(self.r.root, self.f)
        self.assertEqual((route["run_tasks"], route["analyze_reasons"]), (False, ["there is no analysis yet"]))

    def test_neither_unfilled_form_can_be_approved(self):
        with mock.patch.object(stages.approval, "verify"), mock.patch.object(stages.records, "problems", return_value=[]):
            stages.make_form(self.r.root, self.f, "tasks")
            with self.assertRaisesRegex(Fail, "the task list is not ready"):
                stages.gate_ready(self.r.root, self.f, "g3")
            self.r.write(self.rel("tasks.md"), tasks())
            stages.make_form(self.r.root, self.f, "analyze")
            with self.assertRaisesRegex(Fail, "the analysis does not allow G3 review"):
                stages.gate_ready(self.r.root, self.f, "g3")


if __name__ == "__main__":
    unittest.main()
