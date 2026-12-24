#!/bin/sh
# Install the packed archives with Homebrew before they are published: packaging/trial.sh <version> <folder>
# With TEAM_ID set, the macOS binary must carry that team's signature and Apple's notarization.
# It uses a throwaway tap, and removes the tap and git-ship afterwards. A local path hides the version, so the trial states it.
set -eu
export HOMEBREW_NO_AUTO_UPDATE=1
if brew list --formula git-ship >/dev/null 2>&1; then echo "git-ship is installed already" >&2; exit 1; fi
here=$(cd "$(dirname "$0")" && pwd) folder=$(cd "$2" && pwd) tap=uinaf/trial-$$
trap 'brew uninstall --formula "$tap/git-ship" >/dev/null 2>&1 || true; brew untrust --formula "$tap/git-ship" >/dev/null 2>&1 || true; brew untap "$tap" >/dev/null 2>&1 || true; brew developer off >/dev/null 2>&1 || true' EXIT
brew tap-new --no-git "$tap" >/dev/null
if [ "$(uname -s)" = Darwin ] && [ -n "${TEAM_ID:-}" ]; then
  tar xzf "$folder/git-ship-$1-macos-arm64.tar.gz" -C "$(brew --repository "$tap")"
  rule="=identifier \"dev.uinaf.git-ship\" and anchor apple generic and certificate leaf[field.1.2.840.113635.100.6.1.13] exists and certificate leaf[subject.OU] = \"$TEAM_ID\" and notarized"
  tries=0
  until codesign --verify --strict -vv --check-notarization -R "$rule" "$(brew --repository "$tap")/git-ship-$1-macos-arm64/git-ship"; do
    tries=$((tries + 1))
    [ "$tries" -lt 6 ] || exit 1
    sleep 10
  done
fi
formula=$(brew --repository "$tap")/Formula/git-ship.rb
"$here/formula.sh" "$1" "$folder/checksums.txt" > "$formula"
brew trust --formula "$tap/git-ship"
brew style "$tap/git-ship"
brew readall --os=all --arch=all "$tap"
"$here/formula.sh" "$1" "$folder/checksums.txt" "file://$folder" |
  sed "s|^  license .*|  version \"$1\"\n&|" > "$formula"
brew install --formula "$tap/git-ship"
brew test "$tap/git-ship"
git ship version
