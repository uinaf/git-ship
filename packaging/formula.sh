#!/bin/sh
# Print the Homebrew formula: packaging/formula.sh <version> <checksums.txt> [url of the folder with the archives]
set -eu
version=$1 sums=$2 url=${3:-https://github.com/uinaf/git-ship/releases/download/v$1}
set -- -e "s|@URL@|$url|" -e "s|@VERSION@|$version|"
for platform in macos-arm64 linux-arm64 linux-x86_64; do
  sum=$(awk -v name="git-ship-$version-$platform.tar.gz" '$2 == name { print $1 }' "$sums")
  case $sum in *[!0-9a-f]* | '') echo "no checksum for $platform" >&2; exit 1 ;; esac
  [ ${#sum} -eq 64 ] || { echo "bad checksum for $platform" >&2; exit 1; }
  set -- "$@" -e "s|@$platform@|$sum|"
done
sed "$@" "$(dirname "$0")/git-ship.rb"
