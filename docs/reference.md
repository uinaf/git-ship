# Reference

`git ship help` lists every option. The [skill](../skills/git-ship/SKILL.md#reasons)
explains every reason code.

## Exit codes

| Exit | Outcomes |
|---|---|
| 0 | `ready`, `runs_passed`, `no_runs_observed`, `nothing_to_land`, a plan with a route, or a list of branches |
| 1 | `attention`, `head_changed`, `closed`, `runs_failed`, or a `blocked` plan |
| 2 | Usage, setup, sign-in or client error, explained on stderr |
| 3 | `timeout`, or `pending` from `status` |
| 130 | `interrupted` |

## Continue a watch

```sh
git ship watch <url> --since <cursor>   # stay quiet about what it already told you
git ship watch <url> --head <sha>       # you just pushed this commit
```

If the merged request's head differs from the one you named or last saw,
`watch` reports `head_changed`. Resume with its cursor to follow the merge.
Use `--since` with the cursor from the report, or from stderr after exit 2.
Without a cursor, start a new watch. It treats existing comments as read.
A change that's still ready returns `ready` again.

## Settings

Settings live in your own Git config. A repository's config can make a plan
stricter. It can't loosen your settings, choose a command or silence a bot.

### Several accounts

Name the command to run for a host, an owner or one project:

```sh
git config --global ship.https://github.com/acme.command 'env GH_CONFIG_DIR=/Users/you/.config/gh-work gh'
```

The longest matching URL wins. git-ship splits the command at spaces and doesn't
use a shell, so put anything longer in a script. `plan` repeats the command in
`next`. If it sets a variable that isn't a folder or a host, such as a token,
`plan` stops after the push and leaves the request to you.

git-ship only contacts `github.com`, `gitlab.com` and hosts you signed in to with
`gh` or `glab`, or named in `GH_HOST`, `GITLAB_HOST` or a `command`. A link to
another host stops with an error. If `gh` and `glab` can't tell which forge a host
runs, set `ship.<url>.forge` to `github` or `gitlab`.

### Noisy bots

A review bot that is working gets five minutes before `ready`. git-ship notices
a requested review or an eyes reaction. If your bot says so in a comment
instead, or posts comments nobody needs, name the text once:

```sh
git config --global --add ship.bot.review-bot.pending 'Review in progress'
git config --global --add ship.bot.review-bot.ignore 'No issues found'
```

The bot's comments and reviews that contain the text don't wake `watch`. Inline
review comments always do. Case doesn't matter.

On GitHub, `watch` also recognizes Greptile's 5/5 summary with the standalone
verdict “This PR is safe to merge.” It skips that top-level report. A qualified
verdict, a separate review or a thread still gets through.

### Stricter plans

```sh
git config --global ship.https://github.com/acme.route request         # never push
git config --global ship.https://github.com/acme/tool.keep Scan,Deploy # list these after landing
```

## What `ready` means

The request is open and nothing blocks the merge. By default, `watch` waits
one minute for stable checks (`--settle`) and up to two minutes for a first
check (`--appear`). With `no_checks_observed`, `ready` gives no evidence
that any checks ran.

- Required checks must pass on the current head. A missing one stays pending.
  If a rule names an app, it must match when known. For statuses with no app
  information, git-ship relies on the forge's merge decision.
- Requested changes, unresolved threads and missing required approvals hold
  `ready`. `review_requested` lists pending invitations for information.
  GitHub decides whether earlier approvals still count after a push.
- If the forge hides the rules, you get `requirements_unknown`. GitHub's free plan
  has no rules for private repositories, so none count there.
- If GitLab hides reviewer details, `reviews_hidden` flags the gap. The merge
  status still determines whether an approval is missing.
- If GitLab made no pipeline for a new head, `ready` says `pipeline_outdated`. A
  skipped pipeline is never a pass.
- A change in a merge queue, or set to merge by itself, keeps `watch` waiting. If
  the queue drops it, you get `queue_removed`.
- GitLab sometimes never says whether a change can merge, mostly when you aren't a
  developer of the project. After 2 minutes `watch` stops with `merge_state_unknown`.
  Change that with `--merge-wait`.
- `status` reads once, so `ready` doesn't establish stability. With no checks
  and no blockers it returns `pending`: checks may still start.
- `runs_passed` says nothing about whether a deployment works.

## What wakes `watch`

- **GitHub:** comments from owners, members, collaborators, reviewers who can push
  and bots. GitHub hides private membership, so a member who never reviewed the
  change can count as an outsider.
- **GitLab:** comments from members who can push and the project's bots.
- Comments from everyone else are listed by link under `unread`. Your own are
  listed as `own_feedback`. Add `--own` to wake for them.
- A comment that shows up to 15 minutes late still counts as new.
- Silent approvals and ordinary comment edits stay quiet. Greptile edits its
  top-level report in place, so a later edit with findings wakes `watch` even
  when you resume from a cursor.
- An outage doesn't end a watch that has read the change once. It keeps trying
  until the timeout.

## Events on GitHub

On github.com, `watch` also listens for events with `gh event listen`, so it reads
a pull request as soon as something happens. It needs `gh` 2.105 or newer and an
account in GitHub's [preview](https://docs.github.com/en/integrations/how-tos/using-github-event-streams).
Without them it only polls, and says nothing about it.

- While GitHub sends events, git-ship polls less: at twice the `--interval` while
  checks run, and at ten times when only something new can wake it. GitHub sends no
  event for a failed job inside a running workflow, a commit status, a changed rule
  or a resolved thread, so those can take that long.
- GitHub keeps a subscription on your account for each pull request, for 24 hours.
  An account can have 100. After that, git-ship only polls.

## What a plan promises

See [routes and next steps](../skills/git-ship/SKILL.md#plan), including
what to do when every route is blocked.

- A push route needs proof. If the forge hides a rule, or shows one git-ship
  doesn't know, the plan falls back to a request. Your power to bypass a rule
  never counts.
- A check is reused only if it passed on this exact commit. GitHub also wants a
  pass from the last seven days.
- git-ship compares with the base the forge reports now. It doesn't fetch, so it
  may ask you to.
- Access is that of your `gh` or `glab` account. `git push` may use another one.
- Signed commits are recognised but not verified.
- In a fork, the plan is about the fork. If the branch's request goes to the parent
  project, a note says so.

## When a branch has landed

`git ship branches` calls a local branch `landed` when one of these is true:

| Proof | Finds |
|---|---|
| Every commit is on the default branch | merge commits and fast-forwards |
| Its request was merged at exactly this commit | squash merges, also when the result was edited |
| One commit on the default branch makes exactly the same change in the same place, spaces included | squash merges from a request under another name, or without one |

- A branch that is checked out or has an open request is `keep`, whatever else is
  true. So is one with new commits after its request was merged.
- Without proof a branch is `unknown`.
- The default branch is the one the forge reports now. git-ship doesn't fetch, so it
  may ask you to.
- If the forge doesn't answer, git-ship says so and compares with the default branch
  as you last fetched it. It can't see open requests then. That needs `origin/HEAD`, which `git clone` sets.
- A change that landed and was reverted later still counts as landed.

## Limits

- `uncommitted_changes` doesn't cover untracked files or submodules.
- On GitHub it reads the first 100 requested reviewers and review decisions.
- A follow-up named in `keep` is a reminder in the plan. `watch` doesn't wait for it.
- If GitLab hides a pipeline's jobs, only the pipeline's own result counts, and you get
  `workflows_hidden`.
- On GitLab, a member removed during a watch stays trusted until it ends.
- Linux needs glibc 2.34 or newer, such as Debian 12 or Ubuntu 22.04.
- A classic GitHub token needs the `read:org` scope. `gh auth login` asks for it.
- On GitHub it reads the last 100 comments and reviews, and the last 50 comments
  of each thread.
- On GitLab, a child pipeline in another project counts by its trigger job. Use
  `strategy: mirror` or `depend` so the job fails with it.
- A changed rule can take five minutes to count.
- `gh` and `glab` don't accept a host with a port, so git-ship doesn't either.
  GitLab under a subfolder, such as `example.com/gitlab`, isn't supported.
- `plan` skips the check for uncommitted changes in a checkout that sets its own
  content filters, because looking would run them.
