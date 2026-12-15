#!/usr/bin/env bash
# Run the behavior evals for one plugin, or for every plugin.
#
# Each eval run is a real model call on your own Claude Code credential.
#
# Usage:
#   tests/run-evals.sh                       every plugin
#   tests/run-evals.sh mailchimp-marketing-api   one plugin
#   tests/run-evals.sh mailchimp-api-design --case 'design-pagination*'
#
# Arguments after the plugin name go to `claude plugin eval` unchanged.

set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"

if ! command -v claude >/dev/null; then
  echo "The Claude Code CLI is required: https://code.claude.com/docs/en/setup" >&2
  exit 1
fi

if [ $# -gt 0 ]; then
  plugins=("$1")
  shift
else
  plugins=()
  for dir in "$root"/plugins/*/; do
    plugins+=("$(basename "$dir")")
  done
fi

status=0
for plugin in "${plugins[@]}"; do
  evals="$root/plugins/$plugin/evals"
  if ! find "$evals" -mindepth 2 \( -name prompt.md -o -name case.yaml \) 2>/dev/null | grep -q .; then
    echo "$plugin: no eval cases, skipping"
    continue
  fi
  echo "== $plugin"
  claude plugin eval "$root/plugins/$plugin" --no-publish "$@" || status=$?
done
exit "$status"
