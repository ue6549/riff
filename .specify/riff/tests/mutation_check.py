#!/usr/bin/env python3
"""Test the tests: break one important safeguard at a time in a COPY of the tooling and confirm that the test meant to protect it fails.
First every selected test must pass on an unbroken copy, so that a test that fails anyway is never counted as catching a breakage.

    python3 .specify/riff/tests/mutation_check.py          # all mutations, 4 at a time
    python3 .specify/riff/tests/mutation_check.py -k stale

Your working tree is never modified. A test that fails unbroken, or a mutation that is not caught, makes the script exit 1."""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SPECIFY_DIR = os.path.dirname(os.path.dirname(HERE))

# (name, file under riffsdd/, original text, mutated text, tests expected to fail)
MUTATIONS = [
    ("a settled entry needs no date, who or what", "validate.py", "    if lacking:\n        form =", "    if False:\n        form =",
     ["test_planning.ReadyPlan", "test_planning.LaterStages"]),
    ("an agent may be named as the person who decided", "docs.py", "or (person and _MACHINE_RE.search(who)):", ":",
     ["test_planning.SettledEntries"]),
    ("a decided conflict needs no date or person", "validate.py", "lacking = docs.settled_lacks(choice, person=True)", "lacking = []",
     ["test_readiness.Settled"]),
    ("Verified counts with nothing that proves it", "validate.py", "if proof_at is None or len(cells) <= proof_at or not docs.proof_written(cells[proof_at]):",
     "if False:", ["test_planning.ReadyPlan.test_verified_with_nothing_that_proves_it"]),
    ("a knowledge base entry proves a claim", "docs.py", "(E|ADR)-?", "(E|KB|CF|ADR)-?",
     ["test_planning.SettledEntries.test_knowledge_and_documents_are_not_proof", "test_planning.ReadyPlan.test_verified_with_nothing_that_proves_it"]),
    ("a Markdown file proves a claim", "docs.py", "|mm|m|json|", "|mm|m|md|json|",
     ["test_planning.SettledEntries.test_knowledge_and_documents_are_not_proof", "test_planning.ReadyPlan.test_verified_with_nothing_that_proves_it"]),
    ("an answered decision needs no date or person", "validate.py", "lacking = docs.settled_lacks(_cell(row[\"cells\"], \"answer\"), person=True)", "lacking = []",
     ["test_readiness.Settled.test_an_answered_decision_says_the_date_the_person_and_the_answer"]),
    ("the G2 screen hides an unproven Verified assumption", "assumptions.py", "if proof_at is not None and docs.proof_written(cells[proof_at]):", "if True:",
     ["test_planning.Screen"]),
    ("a requirement the plan or the task list never writes only warns", "validate.py", 'report.error("TRACEABILITY", said % ", ".join(missing), artifact)',
     'report.warn("TRACEABILITY", said % ", ".join(missing), artifact)', ["test_planning.ReadyPlan", "test_validate.G2", "test_g3.TasksValidation"]),
    ("the task list is not checked for requirement IDs", "validate.py", "        _traceability(report, rel, spec_ids_of(feature), [text],",
     "        (lambda *a: None)(report, rel, spec_ids_of(feature), [text],", ["test_g3.TasksValidation"]),
    ("an unfilled task or analysis form is read as a document", "validate.py", "    if not docs.is_untouched_form(name, text):\n        return False\n",
     "    if True:\n        return False\n", ["test_attention.TaskAndAnalysisForms"]),
    ("routing reads an unfilled form as a task list", "stages.py", "    if unwritten(feature, \"tasks.md\"):", "    if not os.path.isfile(feature.path(\"tasks.md\")):",
     ["test_attention.TaskAndAnalysisForms"]),
    ("human decisions are left off the G2 screen", "assumptions.py", "(decision_lines, plan_lines)", "(plan_lines,)", ["test_planning.Screen"]),
    ("an assumption line the screen cannot read does not stop", "validate.py", "        _assumption_problems(body, report, spec_rel)\n", "",
     ["test_readiness.AssumptionLines"]),
    ("decided conflicts are left off the G1 screen", "assumptions.py", "(deferral_lines, conflict_lines, spec_lines)",
     "(deferral_lines, spec_lines)", ["test_readiness.Screen.test_the_whole_screen_has_the_decided_conflicts_and_what_needs_attention_first"]),
    ("what needs attention is left off the approval screen", "assumptions.py", "        listed += attention_lines(text, rel)\n", "        pass\n",
     ["test_readiness.Screen.test_the_whole_screen_has_the_decided_conflicts_and_what_needs_attention_first", "test_attention.Screen"]),
    ("a stopped session is left off the approval screen", "assumptions.py", "    listed += stopped_lines(feature.root, feature.id, gate)\n", "",
     ["test_attention.Screen"]),
    ("the next session is not told that one was stopped", "launch.py", "    stopped = stopped_note(root, feature.id)", "    stopped = \"\"",
     ["test_attention.Sessions"]),
    ("no document is made from its form before the session", "stages.py",
     "    if stage in (\"plan\", \"tasks\", \"analyze\"):\n        make_form(root, feature, stage)\n", "",
     ["test_attention.PlanForm", "test_attention.TaskAndAnalysisForms"]),
    ("an unfilled form counts as a written document", "stages.py", "if name == \"spec.md\" else docs.is_untouched_form(name, text)",
     "if name == \"spec.md\" else False", ["test_attention.PlanForm", "test_attention.TaskAndAnalysisForms"]),
    ("sessions are not told to read files with the file tool", "launch.py", "\"Read files with your file-reading tool, not with shell commands such as sed. \"",
     "\"\"", ["test_attention.Sessions"]),
    ("sessions are not told to write things down before they ask", "launch.py", "STAGE_PERSONA[stage], ATTENTION_RULE, WRITING_RULE)",
     "STAGE_PERSONA[stage], \"\", WRITING_RULE)", ["test_attention.Sessions"]),
    ("pipeline sessions keep Claude Code's memory", "launch.py", ", \"CLAUDE_CODE_DISABLE_AUTO_MEMORY\": \"1\"", "",
     ["test_policy_hook.Policy"]),
    ("a run starts without a git user name", "stages.py", "    approval.approver_name(root)  #", "    None  #",
     ["test_readiness.Start.test_an_empty_git_user_name_stops_the_run_at_the_start"]),
    ("Clarify and Plan get the short session limit", "launch.py", "STAGE_TIMEOUT.get(stage, DEFAULT_TIMEOUT)", "DEFAULT_TIMEOUT",
     ["test_readiness.Start.test_clarify_and_plan_get_longer_than_the_other_stages_and_the_setting_replaces_all"]),
    ("writes outside the repository are allowed", "policy.py", "return False, \"%s is outside the repository;", "return True, \"%s is outside the repository;",
     ["test_policy_hook.Policy.test_every_write_outside_the_repository_is_refused"]),
    ("MCP tools are not denied", "launch.py", " + [\"mcp__*\"]", "",
     ["test_policy_hook.Policy.test_session_command_loads_no_mcp_server"]),
    ("MCP servers from the user's configuration are loaded", "launch.py", "\"--strict-mcp-config\", ", "",
     ["test_policy_hook.Policy.test_session_command_loads_no_mcp_server"]),
    ("claude.ai connectors are left on", "launch.py", "\"disableClaudeAiConnectors\": True,", "",
     ["test_policy_hook.Policy.test_session_settings_turn_off_claude_ai_connectors"]),
    ("every built-in tool is offered", "launch.py", "\"--tools=\" + \",\".join(claude_tools(policy, stage)),", "",
     ["test_policy_hook.Policy.test_the_command_offers_exactly_the_allowed_tools_for_each_stage"]),
    ("artifacts, easel and the advisor are left on", "launch.py",
     "\"enableArtifact\": False,\n            \"enabledPlugins\": {\"cc-plugin-easel@builtin\": False},\n            \"env\": {\"CLAUDE_CODE_DISABLE_ADVISOR_TOOL\": \"1\", ", "\"env\": {",
     ["test_policy_hook.Policy.test_session_settings_turn_off_artifacts_easel_the_advisor_and_memory"]),
    ("scope check disabled after a session", "stages.py", "bad = [(p, k) for p, k in scope.changes(ev[\"before\"], ev[\"after\"]) if not sp.write_allowed(p)]", "bad = []",
     ["test_pipeline.G3Workflow.test_writes_outside_the_stage_scope_are_caught_after_the_session"]),
    ("write hook allows everything", "hook.py", "    key = WRITE_TOOLS.get(tool)\n    if key is None:\n        return None", "    return None\n    key = WRITE_TOOLS.get(tool)\n    if key is None:\n        return None",
     ["test_policy_hook.Hook"]),
    ("sandbox deny list forgets analysis.md", "policy.py", "\"tasks.md\", \"analysis.md\"):", "\"tasks.md\"):",
     ["test_g3.Policy.test_sandbox_denies_analysis_even_before_it_exists"]),
    ("stale analysis is accepted at the G3 gate", "stages.py", "    stale = records.problems(root, feature, policy, \"analyze\")\n    if stale:\n        raise Fail(\"the analysis is stale\"", "    stale = []\n    if stale:\n        raise Fail(\"the analysis is stale\"",
     ["test_g3.Gate.test_stale_analysis_cannot_reach_a_checkpoint_or_approval"]),
    ("stale tasks are accepted at the G3 gate", "stages.py", "    stale = records.problems(root, feature, policy, \"tasks\")\n    if stale:\n        raise Fail(\"the task list is stale\"", "    stale = []\n    if stale:\n        raise Fail(\"the task list is stale\"",
     ["test_g3.Gate.test_tasks_nobody_produced_cannot_reach_a_checkpoint"]),
    ("G2 approval not verified for G3", "stages.py", "    approval.verify(root, feature, \"g2\", policy)\n    hint =", "    hint =",
     ["test_g3.Gate.test_g3_needs_a_valid_g2_approval"]),
    ("material finding does not block approval", "validate.py", "        if material:\n            report.error(\"OPEN_FINDING\"", "        if False:\n            report.error(\"OPEN_FINDING\"",
     ["test_g3.AnalysisValidation.test_material_finding_blocks_approval_whatever_the_record_says"]),
    ("open upstream feedback does not block the task list", "validate.py", "        if open_tf:\n            report.error(\"OPEN_FEEDBACK\", \"upstream feedback is OPEN", "        if False:\n            report.error(\"OPEN_FEEDBACK\", \"upstream feedback is OPEN",
     ["test_g3.TasksValidation.test_strict_requires_task_items_and_no_open_feedback"]),
    ("supersession does not cascade", "approval.py", "    for g in order[order.index(gate):]:", "    for g in [gate]:",
     ["test_g3.Gate.test_supersession_cascade_per_gate"]),
    ("earliest stage rule reversed", "validate.py", "return min(ranked)[1] if ranked else None", "return max(ranked)[1] if ranked else None",
     ["test_g3.AnalysisValidation.test_earliest_stage_rule", "test_g3.Outcomes.test_multiple_findings_go_to_the_earliest_stage"]),
    ("a mention counts as an answer to feedback", "docs.py", "found |= {m.group(1) for m in ANSWER_RE.finditer(body)}", "found |= set(re.findall(r\"(?:RF|TF|AF)-\\d+\", body))",
     ["test_validate.Feedback"]),
    ("empty requirements checklist does not block G1", "validate.py", "        if not items and os.path.isfile(feature.path(\"checklists/requirements.md\")):", "        if False:",
     ["test_validate.G1.test_strict_requires_checklist_items"]),
    ("no-progress detection removed", "pipeline.py", "    if count >= 2:", "    if False:",
     ["test_g3.Dispatcher.test_no_progress_is_detected_within_a_run_only"]),
    ("backward hops need no confirmation", "pipeline.py", "target, confirm, feedback = \"g1\", True,", "target, confirm, feedback = \"g1\", False,",
     ["test_g3.Dispatcher.test_feedback_routes_backward_with_confirmation_and_text"]),
    ("design feedback never counts as addressed", "stages.py", "records.saved_at(root, feature, receiver) < records.saved_at(root, feature, raiser[e[\"source\"]])", "True",
     ["test_g3.Dispatcher.test_design_feedback_is_addressed_once_planning_ran_after_it_was_raised"]),
    ("analysis record not written after an Analyze session", "stages.py", "        records_save(root, feature, policy, \"analyze\", run_id, sid, ev)", "        pass",
     ["test_pipeline.G3Workflow.test_standalone_success_creates_tasks_analysis_and_the_g3_approval"]),
    ("unanswered feedback does not block G1", "stages.py", "        rf = open_feedback(root, feature, unaddressed_only=True)\n        if rf:\n            raise Fail(\"planning feedback is still unanswered\"", "        rf = []\n        if rf:\n            raise Fail(\"planning feedback is still unanswered\"",
     ["test_g3.Gate.test_g1_approval_is_blocked_until_each_requirements_feedback_has_an_answer_record"]),
    ("answered feedback may stay open", "stages.py", "    if reopened:\n        sentence, source, prefix = reopened", "    if False:\n        sentence, source, prefix = reopened",
     ["test_g3.Reviewed.test_an_answered_entry_cannot_stay_open_or_be_reused"]),
    ("record saved although files changed after the session", "stages.py", "    if changed:\n        raise Fail(\"files changed after the %s session ended\"", "    if False:\n        raise Fail(\"files changed after the %s session ended\"",
     ["test_g3.Reviewed.test_a_record_is_refused_when_a_file_changed_after_the_session_ended"]),
    ("template sample counted as feedback", "validate.py", '        if match.group(2).startswith("["):', "        if False:",
     ["test_g3.Reviewed.test_template_samples_are_not_live_entries"]),
    ("outcome line decides routing, not open entries", "stages.py", "    if tinfo[\"open_feedback\"]:  # decided", "    if tinfo[\"outcome\"] == validate.TASKS_OUTCOMES[0]:  # decided",
     ["test_g3.Reviewed.test_an_outcome_line_cannot_hide_open_feedback_from_routing"]),
    ("revise flag ignored by the dispatcher", "pipeline.py", "    revise_pending = bool(revise) and", "    revise_pending = False and",
     ["test_g3.Dispatcher.test_revise_reopens_requirements_once"]),
    ("blocked planning is a failure again", "stages.py", "        if info[\"open_rf\"]:\n            return {\"ready\": False, \"outcome\": \"blocked\"", "        if info[\"open_rf\"]:\n            raise Fail(\"blocked\", \"x\")\n            return {\"ready\": False, \"outcome\": \"blocked\"",
     ["test_g3.Outcomes.test_g2_outcomes"]),
    ("an unknown conflict status passes", "validate.py", "        if not match:\n            report.error(\"CONFLICT_STATUS\"", "        if False:\n            report.error(\"CONFLICT_STATUS\"",
     ["test_unreadable.Status"]),
    ("a row with an unreadable ID is skipped", "docs.py", "                problems.append((number, \"cannot read the ID", "                (lambda *_: None)((number, \"cannot read the ID",
     ["test_unreadable.Identifier"]),
    ("a missing register section passes", "validate.py", "    if not found and required:", "    if False:",
     ["test_unreadable.Section"]),
    ("`none except X` counts as none", "validate.py", "r\"^none\\.?$\"", "r\"^none\"",
     ["test_unreadable.OpenBlockers"]),
    ("an unreadable feedback heading is skipped", "validate.py", "            if number in inside and", "            if False and",
     ["test_unreadable.FeedbackHeading"]),
    ("a decision is withdrawn without a reason", "validate.py", "            if re.search(r\"\\w\", status[len(\"WITHDRAWN\"):]):", "            if True:",
     ["test_unreadable.WithdrawnDecision"]),
    ("an open readiness area passes", "validate.py", "            if not named or any(n not in accepted for n in named):", "            if False:",
     ["test_unreadable.OpenArea"]),
    ("the next session is not told the problem", "launch.py", "    if problems:\n        extra +=", "    if False:\n        extra +=",
     ["test_fix_now.FixNow.test_fix_it_now_gives_the_new_session_the_exact_problem"]),
    ("the same problem may repeat without end", "stages.py", "        if now == seen:", "        if False:",
     ["test_fix_now.FixNow.test_the_same_problem_twice_with_nothing_changed_stops"]),
    ("document text can redraw the approval screen", "assumptions.py", "    text = \" \".join(_CONTROL.sub(\" \", text).split())", "    text = \" \".join(text.split())",
     ["test_assumptions.Screens"]),
    ("confirmed assumptions are hidden from the approval screen", "assumptions.py", "        out.extend(confirmed)\n", "",
     ["test_assumptions.Screens"]),
    ("a ready claim is not checked until approval", "validate.py", "    if ready or strict:  # unfinished work may have gaps", "    if strict:",
     ["test_readiness.Areas"]),
    ("readiness areas are not checked", "validate.py", "        _area_problems(body, report, spec_rel)\n", "",
     ["test_readiness.Areas"]),
    ("an empty last column of an area passes", "validate.py", "            elif len(cells) < len(header) or not written(cells[-1]):", "            elif False:",
     ["test_readiness.Areas"]),
    ("`covered` needs no requirement", "validate.py", "            elif status == \"covered\" and not re.search", "            elif False and not re.search",
     ["test_readiness.Areas"]),
    ("a decision is answered with a status word alone", "validate.py", "        if word and not written(", "        if False and not written(",
     ["test_readiness.Settled"]),
    ("a conflict is decided with a status word alone", "validate.py", "        if not written(choice):", "        if False:",
     ["test_readiness.Settled"]),
    ("a postponed decision needs no row", "validate.py", "        if key not in rows:", "        if False:",
     ["test_readiness.Postponed"]),
    ("a postponed decision needs none of its five facts", "validate.py", "            if lacking:\n                report.error(\"DEFERRAL_INCOMPLETE\"",
     "            if False:\n                report.error(\"DEFERRAL_INCOMPLETE\"",
     ["test_readiness.Postponed"]),
    ("the agent may accept a postponed decision", "validate.py", "NOT_A_PERSON = (\"agent\", \"the agent\")", "NOT_A_PERSON = ()",
     ["test_readiness.Postponed"]),
    ("postponed decisions are hidden from the approval screen", "assumptions.py", "(deferral_lines, conflict_lines,", "(conflict_lines,",
     ["test_readiness.Screen"]),
    ("sessions are not told the writing and approval rules", "launch.py", "% (stage, feature.id, feature.rel, sid, run_id, APPROVAL_RULE, STAGE_PERSONA[stage], ATTENTION_RULE, WRITING_RULE)",
     "% (stage, feature.id, feature.rel, sid, run_id, \"\", STAGE_PERSONA[stage], ATTENTION_RULE, \"\")",
     ["test_readiness.Launcher"]),
    ("the question hides that there are more problems", "stages.py", "    if len(reasons) > 6:", "    if False:",
     ["test_readiness.Question"]),
    ("a new spec with nothing open is never reviewed", "stages.py", "        reasons.append(NOT_REVIEWED)", "        pass",
     ["test_review.Records"]),
    ("a session that ended badly counts as a review", "launch.py", "e.get(\"stage\") == \"clarify\" and ended_normally(e) and", "e.get(\"stage\") == \"clarify\" and",
     ["test_review.Records"]),
    ("a spec written again keeps its old review", "launch.py", " and e.get(\"started_at\", 0) > written for e in mine)", " for e in mine)",
     ["test_review.Records"]),
    ("the missing review is passed on as a fault to fix", "stages.py", "        return [r for r in route[\"reasons\"] if r != NOT_REVIEWED]", "        return route[\"reasons\"]",
     ["test_review.Records"]),
    ("the developer is not told why Clarify starts", "stages.py", "        note = \"Clarify runs because %s.\" % NOT_REVIEWED", "        note = \"\"",
     ["test_review.Once.test_nothing_open_still_gets_one_clarify_and_no_second_one"]),
    ("a session of another stage is offered to be continued", "launch.py", 'if e.get("feature") == feature_id and e.get("stage") == stage), key',
     'if e.get("feature") == feature_id), key', ["test_attention.ContinueQuestion"]),
    ("a session that ended normally is offered to be continued", "launch.py", "return mine[-1] if mine and not ended_normally(mine[-1]) else None",
     "return mine[-1] if mine else None", ["test_attention.ContinueQuestion"]),
    ("continuing writes into the stopped chat instead of a copy", "launch.py", '"--resume", old_sid, "--fork-session", ', '"--resume", old_sid, ',
     ["test_attention.ContinueQuestion", "test_pipeline.G3Workflow.test_a_stopped_session_can_be_continued_and_only_in_its_own_stage"]),
    ("a continued chat keeps its old session rules", "launch.py", ', "--system-prompt-snapshot", "off"]', "]", ["test_attention.ContinueQuestion"]),
    ("a chat that cannot be opened ends the stage", "launch.py", "if old and code != 0 and not state", "if False and code != 0 and not state",
     ["test_pipeline.G3Workflow.test_a_chat_that_cannot_be_opened_is_said_and_the_session_starts_fresh"]),
    ("a continued session is not told to read its documents again", "launch.py", "continue_note(old) if old else stopped)", "stopped)",
     ["test_pipeline.G3Workflow.test_a_stopped_session_can_be_continued_and_only_in_its_own_stage"]),
]


def copy_tooling(tmp):
    project = os.path.join(tmp, "p")
    shutil.copytree(SPECIFY_DIR, os.path.join(project, ".specify"), ignore=shutil.ignore_patterns("runs", "__pycache__", "feature.json"))
    return project


def passes(project, test):
    proc = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", test], cwd=os.path.join(project, ".specify", "riff", "tests"), capture_output=True, text=True, timeout=600)
    return proc.returncode == 0


def failing_unbroken(tests, pool):
    """The tests that do not pass on an untouched copy."""
    tmp = tempfile.mkdtemp(prefix="riff-mutation-")
    try:
        project = copy_tooling(tmp)
        return [t for t, ok in zip(tests, pool.map(lambda t: passes(project, t), tests)) if not ok]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run(mutation):
    name, rel, old, new, tests = mutation
    tmp = tempfile.mkdtemp(prefix="riff-mutation-")
    try:
        project = copy_tooling(tmp)
        path = os.path.join(project, ".specify", "riff", "riffsdd", rel)
        text = open(path).read()
        if old not in text:
            return name, "BROKEN MUTATION (text not found)", False
        open(path, "w").write(text.replace(old, new, 1))
        results = [not passes(project, test) for test in tests]
        return name, "CAUGHT by %d of %d test selector(s)" % (sum(results), len(results)), all(results)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-k", dest="match", default="")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    selected = [m for m in MUTATIONS if args.match in m[0]]
    missed = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        tests = sorted({t for m in selected for t in m[4]})
        broken = failing_unbroken(tests, pool)
        if broken:
            print("These tests fail on unbroken code, so they prove nothing:\n  %s" % "\n  ".join(broken))
            return 1
        print("%d test selector(s) pass unbroken\n" % len(tests))
        for name, verdict, ok in pool.map(run, selected):
            print("%-62s -> %s" % (name, verdict if ok else "NOT CAUGHT: " + verdict), flush=True)
            missed += 0 if ok else 1
    print("\n%d mutations, %d not caught" % (len(selected), missed))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
