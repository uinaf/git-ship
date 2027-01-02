![git-ship — every commit needs a captain.](https://uinaf.dev/og/banner/git-ship.png)

# uinaf/git-ship

After pushing, run `git ship watch --head "$(git rev-parse HEAD)"` on your
GitHub pull request or GitLab merge request. It returns when a check that counts fails,
something else blocks the merge (such as a conflict or a missing review),
[new feedback](docs/reference.md#what-wakes-watch) arrives, the head changes,
the request closes or it's ready. The default timeout is 30 minutes.

```console
$ git ship watch
attention  acme/tool#7
https://github.com/acme/tool/pull/7
head      a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1
  - check failed: verify
    https://github.com/acme/tool/actions/runs/1
```

Self-hosted instances work too, with [limits](docs/reference.md#limits).

## Install

```sh
brew trust --formula uinaf/tap/git-ship
brew install uinaf/tap/git-ship
```

It runs on macOS 15 with Apple silicon, and on Linux. You also need
[`gh`](https://cli.github.com) or [`glab`](https://docs.gitlab.com/cli/), signed
in. git-ship uses them as they are, so it never asks for a token.

Without Homebrew, take an archive from [Releases] and put `git-ship` on your
`PATH`.

## Use

```sh
git ship plan      # how HEAD can land, checks that passed and next commands
git ship watch     # wait on the current branch's request
git ship status    # check once
git ship branches  # sort local branches into landed (squashes too), keep and unknown; print deletion commands for landed ones
```

`watch` and `status` also take a request or commit URL. If `watch` sees a
merge, it follows runs on the landed commit, including releases and deploys.
On success it lists any leftover branches and worktrees it finds.

git-ship never pushes, merges, comments or deletes. That stays with you, and `ready` is not
permission to merge.

## Teach your agent

```sh
git ship skill claude --install   # or codex, or opencode
```

The agent runs `git ship watch --json` once instead of polling. It gets one
JSON object with links to comments, never their text.

## Links

- [Reference](docs/reference.md): several accounts, noisy bots, exit codes, what
  `ready` means and the limits
- [Contributing](CONTRIBUTING.md)
- [Security](https://github.com/uinaf/git-ship/security/policy)
- [MIT license](LICENSE)

[Releases]: https://github.com/uinaf/git-ship/releases
