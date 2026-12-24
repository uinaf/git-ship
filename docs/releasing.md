# Releasing

Merge a `feat`, `fix`, `perf` or breaking change to `main`. The
[Release](../.github/workflows/release.yml) workflow takes the version from the
commit titles, builds, signs the macOS binary, publishes the release and updates the
[Homebrew tap](https://github.com/uinaf/homebrew-tap).

- The source always says `0.0.0`. Never set a version by hand.
- Before 1.0.0, a breaking change raises the middle number.
- A pull request that changes the packaging rehearses the release and publishes nothing.
  To rehearse any other branch, run the workflow by hand on it.
