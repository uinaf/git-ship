"""Break git-ship on purpose and require the tests to notice: tests/mutants.py [part/parts]"""
import concurrent.futures, os, queue, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUTANTS = [
    ("ignore the check's SHA on GitLab", "gitlab.blood", "ours = made.parent_ids.contains(head)", "ours = true", "gl_later_commit_is_not_a_merged_result"),
    ("take any later commit for a merged result", "gitlab.blood", "if !ours && (place == \"${merged}merge\" || place == \"${merged}train\") {", "if !ours {", "gl_later_commit_is_not_a_merged_result"),
    ("pass hidden reviewers", "gitlab.blood", "if asked { snap.blockers.push(hidden) }", "if asked { snap.notes.push(hidden) }", "gl_hidden_reviewers_hold_ready"),
    ("hide a skipped child", "gitlab.blood", "if child.status == \"skipped\" { notes.push(reason(.PipelineSkipped, \"pipeline ${child.id}\", b.web_url)) }", "if child.status == \"skipped\" {}", "gl_skipped_child_is_told"),
    ("lose late comments", "cursor.blood", "900_000_000_000", "60_000_000_000", "late_comments_are_not_lost"),
    ("lose the place while a push is on its way", "watch.blood", "            s.last.cursor = .Some(encode_cursor(s.q.target, Memory { head: want, awaited: true, told, ..m.clone() }))", "", "waiting_for_a_push_keeps_a_cursor"),
    ("report another head's merge as yours", "watch.blood", "if s.q.head.is_some() && s.q.head != .Some(snap.head.clone()) {", "if false {", "gh_merge_of_another_head_is_not_yours"),
    ("hide a blocker that the old head had too", "watch.blood", "if m.head == want { m.told.clone() } else { [] }", "m.told.clone()", "waiting_for_a_push_keeps_a_cursor"),
    ("forget which push a cursor waits for", "watch.blood", "if m.awaited && head is .None {", "if false {", "waiting_for_a_push_keeps_a_cursor"),
    ("print a raw usage error", "main.blood", "${plain(why, 400)} (see", "$why (see", "usage_errors_are_plain"),
    ("ignore a check named only by context", "github.blood", "if !pins.contains(name) {", "if false {", "gh_partial_check_rules_count"),
    ("call an undated pass recent", "plan.blood", "if f.landing.dated && c.at is .None {", "if false {", "plan_undated_pass_is_not_recent"),
    ("hide a failed follow-up behind its twin", "plan.blood", "if told.contains(\"$word ${c.name}\") {", "if named.contains(c.name) {", "plan_keeps_work_after_landing"),
    ("miss a moved head", "decide.blood", "if m.head != snap.head { return", "if false { return", "gh_late_pass_on_old_head_never_readies_new_head"),
    ("ignore the expected head", "watch.blood", ".Some(want) => snap.life is .Open && snap.head != want", ".Some(_) => false", "gh_expected_head"),
    ("accept any app", "decide.blood", "=> want == got", "=> want == got || true", "gh_wrong_app_does_not_count"),
    ("trust hidden rules", "decide.blood", "if snap.required is .None { blockers", "if false { blockers", "gh_hidden_rules_are_unknown"),
    ("swallow feedback on push", "watch.blood", ".Some(encode_cursor(s.q.target, Memory { head: snap.head.clone(), told: [], ..m.clone() }))", ".Some(encode_cursor(s.q.target, next))", "gh_push_does_not_swallow_feedback"),
    ("wake for strangers", "decide.blood", "else { a.trusted })]", "else { true })]", "gh_outsider_never_wakes"),
    ("skip settling", "decide.blood", "quiet < p.settle || ", "", "gh_ready"),
    ("leave the process group", "process.blood", "{ stdin: .Null,", "{ stdin: .Null, own_group: false,", "gh_interrupt_keeps_cursor"),
    ("talk to any host in a link", "client.blood", "if !known { fail Stopped", "if false { fail Stopped", "a_link_never_reaches_a_new_host"),
    ("run a command the checkout chose", "settings.blood", "nearest(all, \"command\", host, project, true)", "nearest(all, \"command\", host, project, false)", "custom_command"),
    ("run a filter the checkout chose", "checkout.blood", "if !is_own(line.split(\"\\t\")[0]) { return .None }", "", "plan_checkout_states"),
    ("let the checkout silence a bot", "settings.blood", "if !s.own || !s.place.starts_with(\"bot.\")", "if !s.place.starts_with(\"bot.\")", "gh_bot_rules"),
    ("let the checkout allow a push", "settings.blood", "for own in [true, false] {", "for own in [false] {", "plan_preferences_only_tighten"),
    ("trust the landed SHA", "gitlab.blood", ".Some(known_sha(landed)?)", ".Some(landed)", "gl_hostile_shas"),
    ("offer a fork's branch for deletion", "github.blood", "{ ours && o.oid == r.head }", "{ o.oid == r.head }", "leftovers_after_a_merge"),
    ("accept a foreign cursor", "cursor.blood", " || wire.target != t.key()", "", "cursors_are_scoped"),
    ("read one page", "client.blood", "if !more { return all }", "return all", "gl_long_lists"),
    ("count triage runs as landing runs", "github.blood", "if landed { from_landing(r, branch) }", "if landed { true }", "gh_merge_follows_landed_commit"),
    ("push past hidden protection", "github.blood", "        .Err(.Denied(_)) => { out.barriers.push(reason(.ProtectionHidden, \"the forge did not show how the branch is protected\", .None)) }", "        .Err(.Denied(_)) => {}", "plan_hidden_protection_never_allows_a_push"),
    ("push past hidden rules", "github.blood", "        .Err(.Denied(_)) => { out.barriers.push(reason(.RulesHidden, \"the forge did not show the branch rules\", .None)) }", "        .Err(.Denied(_)) => { out.required = .Some([]) }", "plan_hidden_protection_never_allows_a_push"),
    ("push through an unknown rule", "github.blood", "other => { out.barriers.push(reason(.RuleNotChecked, other, .None)) }", "_ => {}", "plan_ignores_an_admin_bypass"),
    ("push over a moved base", "plan.blood", "if !f.distance.fast_forward {", "if false {", "plan_moved_base"),
    ("guess an ambiguous remote", "checkout.blood", "if before.host != d.host || before.project != d.project { fail unsure }", "", "plan_ambiguous_remote"),
    ("reuse a check from another app", "plan.blood", ".Some(got) => got == want", ".Some(_) => true", "plan_verified_fast_forward"),
    ("reuse a check because the files match", "plan.blood", "if result(rule, old.checks, old.sha) is .Some(c) {", "if result(rule, old.checks, old.sha) is .Some(c) {\n            out.action = .Reuse", "plan_same_files_are_not_proof"),
    ("reuse a check the queue repeats", "plan.blood", "if f.landing.retests {", "if false {", "plan_queue_retests"),
    ("ignore the GitLab push rule", "gitlab.blood", "if !granted {", "if false {", "plan_gitlab_routes"),
    ("ignore hidden GitLab push rules", "gitlab.blood", "if !absent {", "if false {", "plan_gitlab_push_rules"),
    ("wake for silenced bots", "decide.blood", "if !a.quiet && is_news(m, a)", "if is_news(m, a)", "gh_bot_rules"),
    ("forget an edited bot comment", "cursor.blood", "for a in snap.activity { if !a.quiet && a.at + OVERLAP_NS", "for a in snap.activity { if a.at + OVERLAP_NS", "gh_bot_rules"),
    ("call a queued change ready", "github.blood", "if p.is_in_merge_queue ?? false {", "if false {", "gh_queue_and_auto_merge"),
    ("offer to delete unmerged work", "checkout.blood", "?? \"\") != change.head {", "?? \"\") == \"\" {", "leftovers_after_a_merge"),
    ("miss workflows that wait for approval", "decide.blood", "for u in snap.urgent { failed.push(u.clone()) }", "", "gh_workflow_waits_for_approval"),
    ("pass a skipped pipeline", "gitlab.blood", "if p.status == \"skipped\" { snap.notes", "if false { snap.notes", "gl_skipped_pipeline_is_not_a_pass"),
    ("ignore push rulesets", "github.blood", "if s.target == \"push\" && ", "if false && ", "plan_hidden_protection_never_allows_a_push"),
    ("hide one of two same-named checks", "forge.blood", "f.key != next.key || f.run == next.run", "f.key != next.key", "gh_same_name_in_one_run_is_not_a_rerun"),
    ("hide a conflict behind a missing check", "github.blood", "snap.urgent.push(reason(.Conflicts", "snap.blockers.push(reason(.Conflicts", "gh_conflict_wakes_at_once"),
    ("drop a comment made before the merge", "watch.blood", "s.news = feedback(m, snap, s.q.own)", "", "feedback_survives_the_end"),
    ("reuse an old check", "plan.blood", "if age > REUSE_NS {", "if false {", "plan_verified_fast_forward"),
    ("forget why the queue let go", "github.blood", "if last.kind == \"RemovedFromMergeQueueEvent\"", "if false", "gh_removed_from_the_queue"),
    ("miss a failed child pipeline", "gitlab.blood", "state = combine(state, gitlab_state(child.status, false))", "", "gl_child_pipelines"),
    ("push past GitLab approvals", "gitlab.blood", "if here && r.approvals_required > 0 {", "if false {", "plan_gitlab_push_rules"),
    ("queue without the right to merge", "plan.blood", "if f.landing.queue && !f.landing.can_merge {", "if false {", "plan_queue_retests"),
    ("read comments as old while the head lags", "watch.blood", "        start_memory(mut s, snap)?\n        if s.memory", "        if s.memory", "gh_expected_head"),
    ("repeat what the last report said", "watch.blood", "if !told.contains(f) { return false }", "return false", "resume_waits_for_news"),
    ("stay quiet about a new blocker", "watch.blood", "if !told.contains(f) { return false }", "", "resume_waits_for_news"),
    ("stay quiet when a check fails again", "watch.blood", "m.told = [t.clone() for t in m.told if now.contains(t)]", "", "resume_waits_for_news"),
    ("hide a failed optional check", "decide.blood", "if c.state is .Failed { out.push(reason(.OptionalCheckFailed, c.name, c.url)) }", "", "gh_optional_failure_is_ignored_only_with_rules"),
    ("follow a stranger's request from a like-named branch", "gitlab.blood", "if p.id.is_some() && m.source_project_id != p.id { continue }", "", "watch_finds_the_change_for_this_branch"),
    ("suggest a command with a hostile branch name", "survey.blood", "let .Some(word) = shell_word(here) else { return [] }", "let word = here.clone()", "plan_says_what_comes_next"),
    ("take a bot's eyes for a person's", "github.blood", '(u.kind == "Bot" || u.login.ends_with("[bot]"))', 'u.kind == "Bot"', "gh_eyes_mean_a_bot_is_working"),
    ("never call a private repository on the free plan ready", "github.blood", "if is_unoffered(why) { [] } else { fail .Denied(why.clone()) }", "fail .Denied(why.clone())", "gh_free_plan_has_no_rules"),
    ("take every refusal for a missing feature", "client.blood", 'text.contains("upgrade to github") && ', "", "gh_hidden_rules_are_unknown"),
    ("hide that an outsider wrote in a thread", "github.blood", "if !trusted(post) && !r.pushers.contains(login(post.author)) && login(post.author) != viewer { open.trusted = false }", "", "gh_lists_every_open_thread"),
    ("hide blockers behind a failed check", "decide.blood", "if b.code != .RulesUnmet || !explained { failed.push(b.clone()) }", "", "gh_lists_every_open_thread"),
    ("miss a deployment started by a dispatch", "github.blood", ' | "merge_group" | "repository_dispatch" => true', ' | "merge_group" => true', "gh_landed_dispatch_counts"),
    ("miss comments at the end of a merge request", "gitlab.blood", "    let notes = add_talk(talk, people, mut snap)?\n    if !(life is .Open) { return snap }", "    if !(life is .Open) { return snap }\n    let notes = add_talk(talk, people, mut snap)?", "gl_feedback_survives_the_end"),
    ("miss a conflict behind a running pipeline", "gitlab.blood", " || (!computing && (mr.has_conflicts ?? false))", "", "gl_names_the_real_blocker"),
    ("print escapes", "process.blood", "if c >= 32 && ", "if ", "text_output"),
    ("follow another branch's runs", "github.blood", "let here = branch is .None || r.head_branch == branch", "let here = true", "landing_ignores_other_branches"),
    ("follow a coding agent's runs", "github.blood", " && !path.starts_with(\"dynamic/copilot\")", "", "landing_skips_agents_and_names_cancelled_runs"),
    ("hide a landed failure behind running jobs", "decide.blood", "if pending.len() > 0 && !has_failure(failed) {", "if pending.len() > 0 {", "landed_failure_is_not_hidden"),
    ("take a private member for an outsider", "github.blood", "(p.author_can_push_to_repository ?? false) || ", "", "gh_who_can_push_is_trusted"),
    ("stop early at child pipelines", "gitlab.blood", "if at == CHILD_LIMIT { fail .Fatal(\"there are more child pipelines than git-ship reads\") }", "if at == CHILD_LIMIT { return out }", "gl_child_pipelines_have_an_end"),
    ("take a request to another branch", "forge.blood", "if base is .None || base == .Some(c.base.clone())]", "]", "plan_matches_the_base"),
    ("give up on an outage", "watch.blood", "if s.failures == ATTEMPTS && !s.started_well {", "if s.failures == ATTEMPTS {", "an_outage_is_waited_out"),
    ("believe the first line of an error", "process.blood", "if text.ascii_lower_str().contains(\"http 4\") || text.ascii_lower_str().contains(\"http 5\") { return text }", "", "warnings_do_not_hide_the_error"),
    ("wake for a silent approval", "github.blood", " || ((p.state is .Some(\"APPROVED\") || p.state is .Some(\"DISMISSED\")) && is_silent(p.body))", "", "approvals_do_not_wake"),
    ("call a running required workflow a blocker", "decide.blood", "unexplained && running", "false", "gh_required_workflow_is_waited_for"),
    ("print a link its cursor does not fit", "watch.blood", ".Some(address(s.q.target, snap.url))", ".Some(snap.url.clone())", "a_renamed_project_keeps_its_cursor"),
    ("land a merged change again", "survey.blood", "if found.merged && found.head == c.head {", "if false {", "plan_knows_a_merged_request"),
    ("let the checkout choose the forge", "settings.blood", "if out.forge.is_none() { if nearest", "if true { if nearest", "plan_knows_a_merged_request"),
    ("wake for a dismissed approval", "github.blood", ' || p.state is .Some("DISMISSED")', "", "approvals_do_not_wake"),
    ("answer before the forge looked for conflicts", "watch.blood", "!s.read_twice && !s.q.once", "false", "conflicts_are_told_with_a_failure"),
    ("let the second read miss the deadline", "watch.blood", " && now + soon < s.deadline", "", "conflicts_are_told_with_a_failure"),
    ("announce a known conflict again", "watch.blood", "if computing.is_empty() { forget_solved(mut s, mut next, reasons) }", "forget_solved(mut s, mut next, reasons)", "conflicts_are_told_with_a_failure"),
    ("remember the landed commit as the head", "watch.blood", "    if s.merged.is_some() { return }\n", "", "a_followed_merge_keeps_the_head"),
    ("trust a partial list of workflows", "github.blood", "if all.page_info.has_next_page { return .None }", "", "gh_partial_suites_ask_for_the_runs"),
    ("ignore a held run without a name", "github.blood", "if held { return .None }", "", "gh_partial_suites_ask_for_the_runs"),
    ("ask for the runs on every read", "github.blood", "if shown_unapproved(suites, head) is .Some(held) { return .Some(held.clone()) }", "", "gh_waiting_costs_one_request"),
    ("sleep through an event", "listen.blood", "if attached || !out.is_empty() { return .News }", "if attached { return .News }", "events_end_a_pause"),
    ("trust the stream before it is read", "listen.blood", "if attached || !out.is_empty() { return .News }", "if !out.is_empty() { return .News }", "events_end_a_pause"),
    ("trust silence after the stream broke", "listen.blood", "            ear.open = false\n            attached = false\n", "", "silence_counts_only_while_the_stream_is_open"),
    ("poll as often with events", "watch.blood", "if ear.open { calm(s) } else { time }", "time", "silence_counts_only_while_the_stream_is_open"),
    ("trust silence without a stream", "watch.blood", "if ear.open { calm(s) } else { time }", "calm(s)", "silence_counts_only_while_the_stream_is_open"),
    ("stop when GitLab hides the jobs", "gitlab.blood", "                    snap.notes.push(hidden_jobs(p.id, p.web_url))\n", "                    fail .Denied(why.clone())\n", "gl_hidden_jobs_are_a_note"),
    ("hide that GitLab hides the jobs", "gitlab.blood", "                    snap.notes.push(hidden_jobs(p.id, p.web_url))\n", "", "gl_hidden_jobs_are_a_note"),
    ("take a deleted pipeline for a hidden one", "gitlab.blood", "                    if is_absent(why) { fail .Transient(\"a pipeline went away while reading\") }\n                    snap", "                    snap", "gl_hidden_jobs_are_a_note"),
    ("forget that a trigger is optional", "gitlab.blood", "from.optional || b.allow_failure", "b.allow_failure", "gl_an_optional_trigger_covers_what_it_starts"),
    ("replace a skill its user edited", "install.blood", "if state != .Absent && state != .Outdated { return state }", "", "skill_installs_without_overwriting"),
]


def build(d):
    if os.path.exists(d + "/git-ship"):
        os.remove(d + "/git-ship")
    built = subprocess.run(["blood", "build", "--dev", "--opt", "0", "-o", "git-ship"], cwd=d, capture_output=True, text=True)
    return f"does not build\n{built.stdout}{built.stderr}" if built.returncode else None


def lab(d, *cases):
    return subprocess.run([sys.executable, "-I", "tests/lab.py", "git-ship", "--brief", *cases], cwd=d, capture_output=True, text=True).stdout


def survives(mutant):
    name, file, old, new, want = mutant
    d = desks.get()
    path = f"{d}/src/{file}"
    text = open(path).read()
    try:
        if text.count(old) != 1:
            return f"found {text.count(old)} matches in {file}"
        open(path, "w").write(text.replace(old, new))
        return build(d) or (None if f"FAIL {want}" in lab(d, want) else "alive")
    finally:
        open(path, "w").write(text)
        desks.put(d)


part, parts = map(int, (sys.argv[1] if len(sys.argv) > 1 else "1/1").split("/"))
if not 1 <= part <= parts:
    sys.exit("want a part from 1 to the number of parts")
MUTANTS = MUTANTS[part - 1::parts]
bad, workers, desks = 0, os.cpu_count(), queue.Queue()
with tempfile.TemporaryDirectory(prefix="git-ship-mutants-") as top, concurrent.futures.ThreadPoolExecutor(workers) as pool:
    healthy = top + "/healthy"
    for each in ("src", "tests", "skills"):
        shutil.copytree(f"{ROOT}/{each}", f"{healthy}/{each}")
    for each in ("package.blood", "package.lock"):
        shutil.copy(f"{ROOT}/{each}", healthy)
    broken = build(healthy)
    if broken:
        sys.exit(broken)
    for n in range(workers):
        desks.put(shutil.copytree(healthy, f"{top}/{n}", symlinks=True))
    cases = sorted({m[4] for m in MUTANTS})
    said = lab(healthy, *cases)
    if f"{len(cases)} passed, 0 failed" not in said:
        sys.exit(f"the tests fail without any bug, so they can't prove anything\n{said}")
    print(f"passed  {len(cases)} cases without a bug", flush=True)
    for mutant, why in zip(MUTANTS, pool.map(survives, MUTANTS)):
        print("caught " if why is None else "ALIVE  ", mutant[0], why or "", flush=True)
        bad += why is not None
sys.exit(bool(bad))
