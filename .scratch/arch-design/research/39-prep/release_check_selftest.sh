#!/bin/bash
# Prototype self-test for release_check.sh.
set -uo pipefail
script="$(cd "$(dirname "$0")" && pwd)/release_check.sh"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
pass=0
failed=0

expect() { # name, expected exit (0 or 1), command...
  local name="$1" want="$2"
  shift 2
  local out got
  out="$("$@" 2>&1)"
  got=$?
  if { [ "$want" = 0 ] && [ "$got" = 0 ]; } || { [ "$want" != 0 ] && [ "$got" != 0 ]; }; then
    pass=$((pass + 1))
    echo "PASS $name: $out"
  else
    failed=$((failed + 1))
    echo "FAIL $name (exit $got): $out"
  fi
}

mkrepo() { # dir, version
  rm -rf "$1" && mkdir -p "$1/src" && cd "$1" || exit 1
  git init -q . && git config user.email t@t && git config user.name t
  printf '[package]\nname="traces"\nversion="%s"\nedition="2021"\n' "$2" >Cargo.toml
  echo 'fn main(){}' >src/main.rs
  cargo generate-lockfile -q 2>/dev/null
  git add -A && git commit -q -m init
}
setver() { sed -i.bak "s/^version=.*/version=\"$1\"/" Cargo.toml && rm Cargo.toml.bak && cargo generate-lockfile -q 2>/dev/null; }

r="$work/r"
mkrepo "$r" 0.1.0
expect "no tags" 0 "$script"
git tag -a merge-safety/x -m x
expect "only unrelated tag" 0 "$script"
git tag -a v0.1.0 -m r
expect "equal version" 1 "$script"
setver 0.0.9
expect "lower version" 1 "$script"
setver 0.2.0
expect "newer version" 0 "$script"
git tag -a v0.9.0 -m r
setver 0.10.0
expect "0.10.0 newer than 0.9.0" 0 "$script"
setver 0.9.1-rc.1
expect "pre-release version" 1 "$script"
setver 0.10.0
git tag -a v0.10.0 -m r
setver 0.10.0
expect "equal to newest tag" 1 "$script"
git tag -a v1.0.0-rc.1 -m r
setver 0.11.0
expect "pre-release tag ignored" 0 "$script"
git clone -q --depth 1 "file://$r" "$work/shallow" 2>/dev/null
(cd "$work/shallow" && expect "shallow checkout" 1 "$script")
rm -rf "$work/arch" && mkdir "$work/arch" && git -C "$r" archive HEAD | tar -x -C "$work/arch"
(cd "$work/arch" && expect "source archive" 1 "$script")
git checkout -q --orphan other && git rm -rqf . >/dev/null 2>&1 && printf '[package]\nname="traces"\nversion="0.12.0"\nedition="2021"\n' >Cargo.toml && mkdir -p src && echo 'fn main(){}' >src/main.rs && cargo generate-lockfile -q 2>/dev/null && git add -A && git commit -q -m other
expect "latest tag not in history" 1 "$script"
echo "summary: pass=$pass fail=$failed"
[ "$failed" = 0 ]
