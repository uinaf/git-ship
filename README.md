![git-ship — every commit needs a captain.](https://uinaf.dev/og/banner/git-ship.png)

# uinaf/git-ship

Push, run `git ship watch`, and go do something else. It comes back when your
pull request needs you, or when it's ready.

```console
$ git ship watch
attention  acme/tool#7
https://github.com/acme/tool/pull/7
head      a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1
  - check failed: verify
    https://github.com/acme/tool/actions/runs/1
```

Works with GitHub and GitLab, self-hosted too, for you and your coding agent.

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
git ship plan      # can I push this, or does it need a pull request?
git ship watch     # wait until something needs me
git ship status    # look once
git ship branches  # which local branches have landed?
```

- **`plan`** tells you how the current commit may land, which checks already
  passed, and the commands to run next.
- **`watch`** returns when a check fails, someone comments, someone else pushes,
  or the change is ready. After the merge it follows the release and deploy runs,
  then lists the branches you can delete.
- **`branches`** finds local branches whose work is on the default branch, squash
  merges too, and prints the commands to delete them.

`watch` finds the request for your branch. You can also give it the link to any
pull request, merge request or commit.

git-ship never pushes, merges, comments or deletes. That stays with you, and `ready` is not
permission to merge.

## Teach your agent

```sh
git ship skill claude --install   # or codex, or opencode
```

Then ask it:

> Ship this, and fix whatever comes up.

The agent waits on one command instead of polling, and wakes with one JSON object
that says what to do. Comments arrive as links, never as text.

## Links

- [Reference](docs/reference.md): several accounts, noisy bots, exit codes, what
  `ready` means and the limits
- [Contributing](CONTRIBUTING.md)
- [Security](https://github.com/uinaf/git-ship/security/policy)
- [MIT license](LICENSE)

[Releases]: https://github.com/uinaf/git-ship/releases
