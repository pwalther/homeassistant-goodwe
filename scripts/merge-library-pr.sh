#!/usr/bin/env bash
# Merge a pull request of the upstream goodwe library into the vendored copy.
#
#   bash scripts/merge-library-pr.sh 164
#
# The library lives in custom_components/goodwe/vendor as a git subtree that
# carries the upstream history, so this is an ordinary merge: authorship is
# kept and conflicts are resolved the usual way (fix, `git add`, `git commit`).
set -euo pipefail

UPSTREAM_REPO="marcelblijleven/goodwe"
REMOTE="goodwe-lib"
PREFIX="custom_components/goodwe/vendor"

[ $# -eq 1 ] || { echo "usage: $0 <pull request number>" >&2; exit 2; }
pr="$1"

cd "$(git rev-parse --show-toplevel)"

if ! git remote get-url "$REMOTE" >/dev/null 2>&1; then
  git remote add "$REMOTE" "https://github.com/$UPSTREAM_REPO.git"
  # Library tags (v0.4.x) must not mix with this repository's release tags.
  git config "remote.$REMOTE.tagOpt" --no-tags
fi

git fetch "$REMOTE" "pull/$pr/head"

title=""
if command -v gh >/dev/null 2>&1; then
  title="$(gh pr view "$pr" --repo "$UPSTREAM_REPO" --json title --jq .title 2>/dev/null || true)"
fi

# "PR 164" rather than "#164" keeps GitHub from posting a back-reference on
# the upstream pull request every time this is pushed.
git merge --no-ff -Xsubtree="$PREFIX" \
  -m "Merge goodwe library PR $pr${title:+: $title}" \
  -m "Upstream: $UPSTREAM_REPO, pull request $pr" \
  FETCH_HEAD

echo
echo "Merged. Run the tests before releasing (see README.md)."
