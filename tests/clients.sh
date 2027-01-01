#!/bin/bash
# Download the pinned gh and glab packages for the client tests and check them.
set -euo pipefail

[ $# = 1 ] || { echo "usage: tests/clients.sh <directory for gh.deb and glab.deb>" >&2; exit 2; }
GH=2.108.0 GLAB=1.141.0
cd "$1"
curl -fsSLo gh.deb "https://github.com/cli/cli/releases/download/v$GH/gh_${GH}_linux_amd64.deb"
curl -fsSLo glab.deb "https://gitlab.com/gitlab-org/cli/-/releases/v$GLAB/downloads/glab_${GLAB}_linux_amd64.deb"
sha256sum -c - <<SUMS
76a64c047e63e296c7dc193ec56918dd852b6da8f1dbeeab5e60eb1faed01b7f  gh.deb
c9891fa7d9a5c8a68dfc5e2434f0dac48351ac2b7bfd4b00a4d7a5538bae5ed9  glab.deb
SUMS
