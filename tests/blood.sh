#!/bin/bash
set -euo pipefail

[ $# = 1 ] || { echo "usage: tests/blood.sh <directory to install Blood in>" >&2; exit 2; }
case "$(uname -sm)" in
  "Darwin arm64") host=macos-arm64 ;;
  "Linux x86_64") host=linux-x64 ;;
  "Linux aarch64") host=linux-arm64 ;;
  *) echo "no Blood toolchain for $(uname -sm)" >&2; exit 1 ;;
esac
version=$(sed -n 's/^"github:anomalyco\/blood" = "\([0-9.]*\)"$/\1/p' "$(dirname "$0")/../mise.toml")
pin() {
  awk -v table="[tools.\"github:anomalyco/blood\".\"platforms.$host\"]" -v key="$1" '
    /^\[/ { here = $0 == table }
    here && $1 == key { gsub(/"/, "", $3); print $3 }' "$(dirname "$0")/../mise.lock"
}
url=$(pin url)
sum=$(pin checksum)
[[ $url == "https://github.com/anomalyco/blood/releases/download/v$version/"* && $sum =~ ^sha256:[0-9a-f]{64}$ ]] || {
  echo "mise.lock has no Blood $version archive for $host" >&2
  exit 1
}

download=$(mktemp -d)
trap 'rm -rf "$download"' EXIT
curl -fsSL --proto '=https' --retry 3 -o "$download/blood.tar.gz" "$url"
(cd "$download" && sha256sum -c - <<<"${sum#sha256:}  blood.tar.gz")
mkdir -p "$1"
tar xzf "$download/blood.tar.gz" -C "$1"
