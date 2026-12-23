#!/bin/bash
set -euo pipefail

[ $# = 1 ] || { echo "usage: tests/blood.sh <directory to install Blood in>" >&2; exit 2; }
version=$(sed -n 's/^ *toolchain: "\([0-9.]*\)"$/\1/p' "$(dirname "$0")/../package.blood")
case "$(uname -sm)" in
  "Darwin arm64") host=macos-arm64 ;;
  "Linux x86_64") host=linux-x86_64 ;;
  "Linux aarch64") host=linux-arm64 ;;
  *) echo "no Blood toolchain for $(uname -sm)" >&2; exit 1 ;;
esac
archive="blood-$version-$host.tar.gz"
pin=$(grep "  $archive\$" <<'SUMS'
7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128  blood-0.0.19-macos-arm64.tar.gz
1ed9c1a22f26a5de04901a0cd2ac4e5dc86fc74dc1151231d30cc01f88a1b9c8  blood-0.0.19-linux-x86_64.tar.gz
248d179c4d42c238a05ab8508b5de2c9ee32782290532274e8056393e46d1e90  blood-0.0.19-linux-arm64.tar.gz
SUMS
) || { echo "no pinned hash for $archive" >&2; exit 1; }

download=$(mktemp -d)
trap 'rm -rf "$download"' EXIT
curl -fsSL --proto '=https' --retry 3 -o "$download/$archive" \
  "https://github.com/anomalyco/blood/releases/download/v$version/$archive"
(cd "$download" && sha256sum -c - <<<"$pin")
mkdir -p "$1"
tar xzf "$download/$archive" -C "$1"
