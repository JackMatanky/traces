#!/usr/bin/env bash
set -euo pipefail

root=$(git rev-parse --show-toplevel)
task="$root/.mise/tasks/quality/diff"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export GIT_AUTHOR_NAME=Test GIT_AUTHOR_EMAIL=test@example.invalid
export GIT_COMMITTER_NAME=$GIT_AUTHOR_NAME GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE

expect() {
  local want=$1 label=$2 status=0
  shift 2
  "$@" >"$tmp/output" 2>&1 || status=$?
  if [[ "$status" != "$want" ]]; then
    printf '%s: expected %s, got %s\n' "$label" "$want" "$status" >&2
    cat "$tmp/output" >&2
    exit 1
  fi
}

cd "$tmp"
git init -q -b main
mkdir -p benches fuzz
printf 'fn old() { todo!(); }\n' > fuzz/existing.rs
printf 'fn ready() {}\n' > benches/new.rs
git add .
git commit -qm baseline
base=$(git rev-parse HEAD)
git update-ref refs/remotes/origin/main "$base"
expect 0 'existing finding with shifted line' bash -c 'printf "\nfn old() { todo!(); }\n" > fuzz/existing.rs; git commit -qam shift; exec "$1"' _ "$task"

printf 'fn ready() { todo!(); }\n' > benches/new.rs
git add benches/new.rs
printf 'fn ready() {}\n' > benches/new.rs
expect 1 'staged stub with unstaged fix' env usage_staged=true "$task"
git commit -qm stub
bad=$(git rev-parse HEAD)
git checkout -q benches/new.rs
git switch -qc clean "$base"
expect 0 'clean committed range' env usage_base="$base" usage_head=HEAD "$task"
expect 1 'committed stub in another branch' env usage_base="$base" usage_head="$bad" "$task"

zeros=$(printf '%0*d' "${#base}" 0)
clean_tip=$(git rev-parse HEAD)
refs=$(printf 'refs/heads/clean %s refs/heads/clean %s\nrefs/heads/main %s refs/heads/stub %s' "$clean_tip" "$zeros" "$bad" "$base")
printf 'fn untracked() { todo!(); }\n' > ignored-by-snapshot.rs
expect 0 'committed range ignores untracked files' env usage_head=HEAD "$task"
expect 1 'second pushed branch has a stub' env usage_push=true QUALITY_PUSH_REFS="$refs" "$task"
expect 0 'deleted ref only' env usage_push=true QUALITY_PUSH_REFS="(delete) $zeros refs/heads/away $bad" "$task"
expect 2 'missing push payload fails closed' env -u QUALITY_PUSH_REFS usage_push=true "$task"

git worktree add -q --detach ".worktrees/quality-diff-test" "$bad"
(cd ".worktrees/quality-diff-test"; expect 1 'linked worktree scans committed branch change' "$task")
git worktree remove --force ".worktrees/quality-diff-test"

# Give the task Git and Python, but no scanner or user shims.
mkdir "$tmp/bin"
ln -s "$(command -v git)" "$tmp/bin/git"
ln -s "$(command -v python3)" "$tmp/bin/python3"
expect 2 'missing scanner fails closed' env PATH="$tmp/bin" usage_base="$base" usage_head="$bad" "$task"
grep -q antislop "$tmp/output"
