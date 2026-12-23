# Contributing

You need Clang 19 or newer and [mise](https://mise.jdx.dev), which installs
[Blood](https://github.com/anomalyco/blood).

```sh
mise trust && mise install
tests/lock.sh                                     # fetch Blood's own packages
blood check && blood test
blood build -o dist/git-ship
python3 -I tests/lab.py dist/git-ship             # fake gh and glab
python3 -I tests/lab.py dist/git-ship --clients   # real ones, Linux, binds port 443
python3 -I tests/mutants.py                       # the tests must catch each bug
```

No test needs an account or the network. To prove a checkout from scratch, run
[`tests/guest.sh`](tests/guest.sh) on a throwaway machine. It builds and tests
offline, and refuses to start if it finds a way out or a credential.

Renovate updates Blood in `mise.toml` and `mise.lock`. Nothing else pins it.
