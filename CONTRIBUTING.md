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

## Release

1. Set the version in `src/main.blood`, `package.blood` and `tests/lab.py`, and
   land it on `main`.
2. Run the [Release](.github/workflows/release.yml) workflow by hand. It builds
   everything, installs it with Homebrew and publishes nothing.
3. Push the tag `v<version>` on that commit. A pushed tag can't be moved. The
   workflow publishes the release and updates the
   [Homebrew tap](https://github.com/uinaf/homebrew-tap).
