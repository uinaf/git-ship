# Contributing

You need [Blood](https://github.com/anomalyco/blood) 0.0.19 and Clang 19 or newer.

```sh
blood pkg fetch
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
