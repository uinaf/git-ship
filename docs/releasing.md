# Releasing

Merge a `feat`, `fix`, `perf` or breaking change to `main`. The
[Release](../.github/workflows/release.yml) workflow takes the version from the
commit titles, builds, signs the macOS binary, publishes the release and updates the
[Homebrew tap](https://github.com/uinaf/homebrew-tap).

- The source always says `0.0.0`. Never set a version by hand.
- Before 1.0.0, a breaking change raises the middle number.
- Pull requests that change packaging or the release workflow rehearse installation without signing or publishing.
  Run the workflow by hand to rehearse on any branch, including `main`.
- Change installation steps and tests in the [tap formula](https://github.com/uinaf/homebrew-tap/blob/main/Formula/git-ship.rb).
  Keep the [trial template](../packaging/git-ship.rb) in sync. Releases update only archive URLs and checksums.
- If publication stops, follow the [shared recovery steps](https://github.com/uinaf/.github#publish-cli-archives) with the original run.
