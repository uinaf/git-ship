"""Break git-ship on purpose and require the tests to notice: tests/mutants.py"""
import os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUTANTS = [
    ("ignore the check's SHA on GitLab", "gitlab.blood", "ours = made.parent_ids.contains(head)", "ours = true", "gl_old_pipeline_never_readies_new_head"),
    ("miss a moved head", "decide.blood", "if m.head != snap.head { return", "if false { return", "gh_late_pass_on_old_head_never_readies_new_head"),
    ("ignore the expected head", "watch.blood", ".Some(want) => snap.life is .Open && snap.head != want", ".Some(_) => false", "gh_expected_head"),
    ("accept any app", "decide.blood", "=> want == got", "=> want == got || true", "gh_wrong_app_does_not_count"),
    ("trust hidden rules", "decide.blood", "if snap.required is .None { blockers", "if false { blockers", "gh_hidden_rules_are_unknown"),
    ("swallow feedback on push", "watch.blood", ".Some(encode_cursor(s.q.target, Memory { head: snap.head.clone(), ..m.clone() }))", ".Some(seen)", "gh_push_does_not_swallow_feedback"),
    ("wake for strangers", "decide.blood", "if a.trusted && is_news", "if is_news", "gh_outsider_never_wakes"),
    ("skip settling", "decide.blood", "quiet < p.settle || ", "", "gh_ready"),
    ("leave the process group", "process.blood", "{ stdin: .Null,", "{ stdin: .Null, own_group: false,", "gh_interrupt_keeps_cursor"),
    ("keep foreign tokens", "process.blood", ".Some(name) => name != host, .None => host != \"gitlab.com\"", ".Some(_) => false, .None => false", "gl_self_hosted_tokens"),
    ("accept a foreign cursor", "cursor.blood", " || wire.target != t.key()", "", "cursors_are_scoped"),
    ("read one page", "client.blood", "if n < PAGE_SIZE { return all }", "if n < PAGE_SIZE || true { return all }", "gl_long_lists"),
    ("print escapes", "process.blood", "if c >= 32 && ", "if ", "text_output"),
]
alive = []
for name, file, old, new, want in MUTANTS:
    d = tempfile.mkdtemp(prefix="git-ship-mutant-")
    try:
        for part in ("src", "tests", "skills"):
            shutil.copytree(f"{ROOT}/{part}", f"{d}/{part}")
        for part in ("package.blood", "package.lock"):
            shutil.copy(f"{ROOT}/{part}", d)
        path = f"{d}/src/{file}"
        text = open(path).read()
        if text.count(old) != 1:
            sys.exit(f"{name}: found {text.count(old)} matches in {file}")
        open(path, "w").write(text.replace(old, new))
        built = subprocess.run(["blood", "build", "-o", "git-ship"], cwd=d, capture_output=True, text=True)
        if built.returncode:
            sys.exit(f"{name}: does not build\n{built.stdout}{built.stderr}")
        got = subprocess.run([sys.executable, "-I", "tests/lab.py", "git-ship", want], cwd=d, capture_output=True, text=True)
        caught = f"FAIL {want}" in got.stdout
        print("caught " if caught else "ALIVE  ", name, flush=True)
        if not caught:
            alive.append(name)
    finally:
        shutil.rmtree(d)
sys.exit(bool(alive))
