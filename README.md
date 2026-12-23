![git-ship — watch PRs and MRs until they need you.](https://uinaf.dev/og/banner/git-ship.png)

# git-ship

Wait for a pull request, merge request or commit without polling it yourself.

```console
$ git ship watch https://github.com/acme/tool/pull/7
attention  acme/tool#7
https://github.com/acme/tool/pull/7
head      a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1
  - check failed: verify
    https://github.com/acme/tool/actions/runs/1
```

`git ship watch` returns when a check fails, someone gives feedback, the head
moves, the change is ready, or it closes. After a merge it follows the runs on
the landed commit. It works with GitHub and GitLab, including self-hosted
instances, and it only reads.

There is no service, daemon or config file. git-ship calls
[`gh`](https://cli.github.com) and [`glab`](https://docs.gitlab.com/cli/) with
the accounts you already use.

## Install

git-ship is early and has no release yet. Build it with
[Blood](https://github.com/anomalyco/blood) 0.0.19 and Clang 19 or newer:

```sh
git clone https://github.com/uinaf/git-ship && cd git-ship
blood pkg fetch
blood build -o ~/.local/bin/git-ship
```

With `git-ship` on your `PATH`, `git ship` works in any directory. Blood
supports macOS 15 on Apple silicon and Linux with glibc.

## Use

```sh
git ship watch <url>                    # wait until something needs you
git ship watch <url> --since <cursor>   # continue from the last report
git ship watch <url> --head <sha>       # you just pushed this commit
git ship status <url>                   # read it once
git ship watch <url> --json             # one JSON object on stdout
```

| Exit | Outcomes |
|---|---|
| 0 | `ready`, `runs_passed`, `no_runs_observed` |
| 1 | `attention`, `head_changed`, `closed`, `runs_failed` |
| 2 | Usage, sign-in or client error, explained on stderr |
| 3 | `timeout`, or `pending` from `status` |
| 130 | `interrupted` |

`git ship --help` lists the time limits.

**For agents:** `git ship skill` prints a skill you can save, or copy
[`skills/git-ship`](skills/git-ship/SKILL.md).

## What `ready` means

The change is open, its required checks passed on the current head, nothing
blocks the merge, and the checks stayed unchanged for a minute. `ready` is not
permission to merge.

- A check counts only for the current head and, where the rule names one, the
  right app.
- A required check that never starts stays pending. It never becomes a pass.
- If the forge hides the rules, you get `requirements_unknown`.
- On GitHub, a required approval must name the current head, even if GitHub
  still accepts an older one.
- `runs_passed` says nothing about whether a deployment works.

## Limits

- Comments from people without write access don't wake it. They are listed by
  link under `unread`. git-ship never prints comment text.
- Editing an old comment doesn't wake it.
- On GitHub it reads the last 100 comments and reviews.
- `gh` and `glab` don't accept a host with a port, so git-ship doesn't either.
  GitLab under a subfolder, such as `example.com/gitlab`, isn't supported.
- Tokens in `GH_ENTERPRISE_TOKEN` or `GITLAB_TOKEN` are used for a self-hosted
  instance only when `GH_HOST` or `GITLAB_HOST` names it. This stops a pasted
  URL from collecting your token.

## Develop

```sh
blood check && blood test
blood build -o dist/git-ship
python3 -I tests/lab.py dist/git-ship             # fake gh and glab
python3 -I tests/lab.py dist/git-ship --clients   # real ones, Linux, binds port 443
python3 -I tests/mutants.py                       # the tests must catch each bug
```

No test needs an account or the network.
