# Releasing

1. Set the version in `src/main.blood`, `package.blood` and `tests/lab.py`, and
   land it on `main`.
2. Run the [Release](../.github/workflows/release.yml) workflow by hand. It builds
   everything, installs it with Homebrew and publishes nothing.
3. Push the tag `v<version>` on that commit. A pushed tag can't be moved. The
   workflow publishes the release and updates the
   [Homebrew tap](https://github.com/uinaf/homebrew-tap).
