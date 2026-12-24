#!/bin/sh
# Blood's releases are immutable, so its version pins its own packages and package.lock stays out of Git.
set -eu
for package in . tests/lab; do
  cd "$(dirname "$0")/../$package"
  blood pkg lock
  if grep '^ *url: ' package.lock | grep -qv '"https://github.com/anomalyco/blood.git"' ||
    grep '^ *ref: ' package.lock | grep -Eqv '"refs/tags/v[0-9]+\.[0-9]+\.[0-9]+"'; then
    echo "a package comes from outside a Blood release: commit package.lock and stop making it here" >&2
    exit 1
  fi
  blood pkg fetch
  cd - >/dev/null
done
