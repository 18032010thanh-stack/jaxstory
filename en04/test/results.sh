#!/usr/bin/env bash
set -euo pipefail
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git add -f -- "$1"
git commit -m "EN04 review files for run $GITHUB_RUN_ID"
git push origin "HEAD:refs/heads/studio/en04-results-$GITHUB_RUN_ID"
