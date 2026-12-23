#!/bin/sh
# Install the packed archives with Homebrew before they are published: packaging/trial.sh <version> <folder>
# It uses a throwaway tap, and removes the tap and git-ship afterwards. A local path hides the version, so the trial states it.
set -eu
export HOMEBREW_NO_AUTO_UPDATE=1
if brew list --formula git-ship >/dev/null 2>&1; then echo "git-ship is installed already" >&2; exit 1; fi
here=$(cd "$(dirname "$0")" && pwd) folder=$(cd "$2" && pwd) tap=uinaf/trial-$$
trap 'brew uninstall --formula "$tap/git-ship" >/dev/null 2>&1 || true; brew untrust --formula "$tap/git-ship" >/dev/null 2>&1 || true; brew untap "$tap" >/dev/null 2>&1 || true; brew developer off >/dev/null 2>&1 || true' EXIT
brew tap-new --no-git "$tap" >/dev/null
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
