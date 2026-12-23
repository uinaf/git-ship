![git-ship — every commit needs a captain.](https://uinaf.dev/og/banner/git-ship.png)

# git-ship

Find out how a change can land on GitHub or GitLab, then follow it until it does.

```console
$ git ship watch https://github.com/acme/tool/pull/7
attention  acme/tool#7
https://github.com/acme/tool/pull/7
head      a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1
  - check failed: verify
    https://github.com/acme/tool/actions/runs/1
```

```console
$ git ship plan
verified fast forward
from  b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2  (1 commit)
to    acme/tool main  a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1
as    you, through origin

routes
  no   direct
       - checks required
  yes  verified fast forward
  no   queue
       - no queue
  yes  request

checks
  reuse  verify: passed on this revision
      https://github.com/acme/tool/actions/runs/1

after landing, watch
  Release: passed on the current base
      https://github.com/acme/tool/actions/runs/2

next
  git push origin b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2:refs/heads/main
  git ship watch https://github.com/acme/tool/commit/b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2b2 --branch main
```

`git ship plan` explains which routes the forge allows for the current commit,
and why it rules out the others:

| Route | Meaning |
|---|---|
| direct | Push it. No check is required. |
| verified fast forward | Push it. The required checks passed on this exact commit. |
| queue | Open a request. When it is ready, add it to the merge queue or train. |
| request | Open a pull or merge request. |
| nothing to land | The branch already has this work. |

For each check it says `reuse`, `wait`, `run` or `fix`. `next` stops at a watched
request. Queueing or merging it is your call.

`git ship watch` returns when a check fails, someone gives feedback, the head
moves, the change is ready, or it closes. After a merge it follows the runs on
the landed commit. If they pass, it lists the branches and worktrees that are left
over. Resume it with the cursor it prints, and it stays quiet about blockers it
already named. A change that is still ready answers `ready` again.

git-ship only reads. It works with GitHub and GitLab, including self-hosted
instances.

There is no service or daemon, and nothing to configure. git-ship runs
[`gh`](https://cli.github.com) and [`glab`](https://docs.gitlab.com/cli/) as you
set them up. It never asks for a token.

## Install

git-ship has no release yet. Build it with
[Blood](https://github.com/anomalyco/blood) 0.0.19 and Clang 19 or newer:

```sh
git clone https://github.com/uinaf/git-ship && cd git-ship
blood pkg fetch
mkdir -p ~/.local/bin ~/.local/share/man/man1
blood build -o ~/.local/bin/git-ship
cp man/man1/git-ship.1 ~/.local/share/man/man1/
```

With `git-ship` on your `PATH`, `git ship` works in any directory, and
`git ship --help` opens the manual page. Blood supports macOS 15 on Apple silicon
and Linux with glibc.

## Use

```sh
git ship plan                           # how can this commit land?
git ship plan --base <branch>           # on another branch
git ship watch                          # wait until this branch's request needs you
git ship watch <url>                    # any request or commit
git ship watch <url> --since <cursor>   # continue from the last report
git ship watch <url> --head <sha>       # you just pushed this commit
git ship status                         # read it once
git ship watch <url> --json             # one JSON object on stdout
```

| Exit | Outcomes |
|---|---|
| 0 | `ready`, `runs_passed`, `no_runs_observed`, `nothing_to_land`, or a plan with a route |
| 1 | `attention`, `head_changed`, `closed`, `runs_failed`, or a `blocked` plan |
| 2 | Usage, setup, sign-in or client error, explained on stderr |
| 3 | `timeout`, or `pending` from `status` |
| 130 | `interrupted` |

`git ship help` lists every option. The [skill](skills/git-ship/SKILL.md#reasons)
explains every reason code.

**For agents:** `git ship skill` prints a skill you can save, or copy
[`skills/git-ship`](skills/git-ship/SKILL.md).

## Several accounts

Name the command to run for a host, an owner or one project:

```sh
git config --global ship.https://github.com/acme.command 'env GH_CONFIG_DIR=/Users/you/.config/gh-work gh'
```

The longest matching URL wins. git-ship splits the command at spaces and doesn't
use a shell, so put anything longer in a script.

git-ship only contacts `github.com`, `gitlab.com` and hosts you signed in to with
`gh` or `glab`, or named in `GH_HOST`, `GITLAB_HOST` or a `command`. A link to
another host stops with an error.

## Quiet a noisy bot

A review bot that is working gets five minutes before `ready`. git-ship notices
a requested review or an eyes reaction. If your bot says so in a comment
instead, or posts comments nobody needs, name the text once:

```sh
git config --global --add ship.bot.review-bot.pending 'Review in progress'
git config --global --add ship.bot.review-bot.ignore 'No issues found'
```

The bot's comments and reviews that contain the text don't wake `watch`. Inline
review comments always do. Case doesn't matter.

## What `ready` means

The change is open, its required checks passed on the current head, nothing
blocks the merge, and the checks stayed unchanged for a minute. `ready` is not
permission to merge.

- A check counts only for the current head and, where the rule names one, the
  right app.
- A required check that never starts stays pending. It never becomes a pass.
- Checks with the same name in one run all count. Only a newer run replaces them.
- An unresolved thread or a requested review holds `ready`, even if the
  repository doesn't require it.
- If GitLab made no pipeline for a new head, `ready` says `pipeline_outdated`.
- A workflow that a maintainer must approve is reported as `workflow_approval`. A
  skipped GitLab pipeline is never a pass.
- If the forge hides the rules, you get `requirements_unknown`. GitHub's free plan
  has no rules for private repositories, so none count there.
- On GitHub, a required review needs an approval that names the current head, even
  if GitHub still accepts an older one.
- An approval without a comment doesn't wake `watch`.
- An outage doesn't end a watch that has read the change once. It keeps trying
  until the timeout.
- A change in a merge queue, or set to merge by itself, keeps `watch` waiting. If
  the queue drops it, you get `queue_removed`.
- `status` looks once. It can't tell "no checks" from "not started yet", so it
  answers `pending`.
- `runs_passed` says nothing about whether a deployment works.

## What a plan promises

- A push route needs proof. If the forge hides a rule, or shows one git-ship
  doesn't know, the plan falls back to a request.
- Your power to bypass a rule never counts.
- A check is reused only if it passed on this exact commit. The same files under
  another commit don't count, and neither does a merge queue's own rerun.
  GitHub wants a pass from the last seven days.
- git-ship compares with the base the forge reports now. It doesn't fetch, so it
  may ask you to.
- Access is that of your `gh` or `glab` account. `git push` may use another one.
- Signed commits are recognised but not verified.
- In a fork, the plan is about the fork. If the branch's request goes to the parent
  project, a note says so.

Two optional Git settings make plans stricter. Scope them by URL:

```sh
git config --global ship.https://github.com/acme.route request        # never push
git config --global ship.https://github.com/acme/tool.keep Scan,Deploy # always watch these
```

`ship.<url>.forge` names the forge, `github` or `gitlab`, if `gh` and `glab` can't
tell. A repository's own Git config can make a plan stricter. It can't loosen
your settings, choose a command or silence a bot.

## Limits

- On GitHub, owners, members, collaborators, reviewers who can push and bots wake
  it. GitHub hides private membership, so a comment from a member who never
  reviewed the change can count as an outsider's. On GitLab, it's members who can push and the project's bots.
  Comments from everyone else are listed by link under `unread`. git-ship never
  prints comment text.
- Editing an old comment doesn't wake it.
- Comments from the account you use are listed as `own_feedback`. Add `--own` to
  wake for them.
- On GitHub it reads the last 100 comments and reviews, and the last 50 comments
  of each thread.
- On GitLab, a child pipeline in another project counts by its trigger job. Use
  `strategy: mirror` or `depend` so the job fails with it.
- Rules are read again every five minutes, so a changed rule can take that long.
- `gh` and `glab` don't accept a host with a port, so git-ship doesn't either.
  GitLab under a subfolder, such as `example.com/gitlab`, isn't supported.
- `plan` skips the check for uncommitted changes in a checkout that sets its own
  content filters, because looking would run them.

## Develop

```sh
blood check && blood test
blood build -o dist/git-ship
python3 -I tests/lab.py dist/git-ship             # fake gh and glab
python3 -I tests/lab.py dist/git-ship --clients   # real ones, Linux, binds port 443
python3 -I tests/mutants.py                       # the tests must catch each bug
```

No test needs an account or the network. To prove a checkout from scratch, run
[`tests/guest.sh`](tests/guest.sh) on a throwaway machine. It builds and tests
offline, and refuses to start if it finds a way out or a credential.

[`tests/blood.sh`](tests/blood.sh) pins the hash of each Blood archive. Update it
when `toolchain` in `package.blood` changes.

To release, set the version in `src/main.blood`, `package.blood` and
`tests/lab.py`, and land it on `main`. Run the
[Release](.github/workflows/release.yml) workflow by hand to rehearse. Then push
the tag `v<version>` on that commit. A pushed tag can't be moved.
