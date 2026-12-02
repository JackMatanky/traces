#!/bin/bash
# Prototype of `mise run release:check`. Not part of the repository build.
set -euo pipefail

bin_name="${TRACES_BIN:-traces}"
tag_pattern='^v[0-9]+\.[0-9]+\.[0-9]+$'

fail() {
  echo "release:check: $*" >&2
  exit 1
}

git rev-parse --git-dir >/dev/null 2>&1 || fail "needs a git checkout"
[ "$(git rev-parse --is-shallow-repository)" = "false" ] ||
  fail "shallow checkout; run: git fetch --unshallow --tags"

version="$(cargo metadata --no-deps --locked --format-version 1 |
  BIN="$bin_name" python3 -c '
import json, os, sys
meta = json.load(sys.stdin)
for pkg in meta["packages"]:
    for target in pkg["targets"]:
        if "bin" in target["kind"] and target["name"] == os.environ["BIN"]:
            print(pkg["version"])
            sys.exit(0)
sys.exit(1)
')" || fail "no package builds the binary $bin_name"

[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] ||
  fail "version $version has a pre-release or build part"

last="$(git tag --list 'v*' | grep -E "$tag_pattern" | sed 's/^v//' |
  sort -V | tail -1 || true)"

if [ -z "$last" ]; then
  echo "release:check: ok, first release $version"
  exit 0
fi

git merge-base --is-ancestor "v$last" HEAD ||
  fail "tag v$last is not in the history of HEAD"
[ "$version" != "$last" ] || fail "version $version equals tag v$last"
newest="$(printf '%s\n%s\n' "$last" "$version" | sort -V | tail -1)"
[ "$newest" = "$version" ] || fail "version $version is older than tag v$last"
echo "release:check: ok, $version is newer than v$last"
