#!/usr/bin/env bash
# Points git at the repository that holds the bot's data branches (paper-log, research-data), as the remote "data".
#
# config/data_repo.txt names it (one line, owner/name). Missing or empty means the branches live in this
# repository, as they did before the code went public. A separate data repository is private and is reached
# with the secret DATA_REPO_TOKEN; this repository is reached with the workflow's own token.
#
# Run it once after actions/checkout, from the repository root, with DATA_REPO_TOKEN and GITHUB_TOKEN in the
# environment. Afterwards every step uses "data" where it used "origin" for those branches, and DATA_REPO
# (owner/name) is in the environment of the steps that follow.
set -euo pipefail

repo=""
[ -f config/data_repo.txt ] && repo=$(grep -v '^[[:space:]]*#' config/data_repo.txt | tr -d ' \t\r\n' || true)
if [ -n "$repo" ] && [ "$repo" != "${GITHUB_REPOSITORY:-}" ]; then
  token=${DATA_REPO_TOKEN:-}
  [ -n "$token" ] || { echo "::error::config/data_repo.txt names a data repository but the secret DATA_REPO_TOKEN is not set"; exit 1; }
else
  repo=${GITHUB_REPOSITORY:?}
  token=${GITHUB_TOKEN:?}
fi

auth=$(printf 'x-access-token:%s' "$token" | base64 | tr -d '\n')
echo "::add-mask::$auth"
git remote remove data 2>/dev/null || true
git remote add data "https://github.com/$repo.git"
# one credential for github.com in this checkout: the one that can write the data branches. The code checkout is
# already on disk, and nothing later in a data workflow pushes to the code repository.
git config --local --replace-all http.https://github.com/.extraheader "AUTHORIZATION: basic $auth"

if [ -n "${GITHUB_ENV:-}" ]; then
  echo "DATA_REPO=$repo" >> "$GITHUB_ENV"
fi
[ "$repo" = "${GITHUB_REPOSITORY:-}" ] && echo "data branches: in this repository" || echo "data branches: in a separate private repository"
