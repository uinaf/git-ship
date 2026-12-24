#!/bin/sh
# Write the release version into the source, which says 0.0.0: packaging/stamp.sh <version>
set -eu
version=$1
echo "$version" | grep -Eqx '(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)' || { echo "$version is not a release version" >&2; exit 1; }
cd "$(dirname "$0")/.."
for file in src/main.blood package.blood; do
  [ "$(grep -c '"0\.0\.0"' "$file")" = 1 ] || { echo "$file must say \"0.0.0\" once" >&2; exit 1; }
  sed "s/\"0\.0\.0\"/\"$version\"/" "$file" >"$file.new"
  mv "$file.new" "$file"
done
