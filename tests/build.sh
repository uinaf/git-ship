#!/bin/sh
# Build git-ship and its tests for development: dist/git-ship and dist/lab.
set -u
cd "$(dirname "$0")/.."
blood build --dev --opt 0 -o dist/git-ship &
(cd tests/lab && blood build --dev --opt 0 -o ../../dist/lab)
lab=$?
wait $! && exit $lab
