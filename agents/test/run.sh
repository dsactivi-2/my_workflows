#!/usr/bin/env bash
set -euo pipefail
if [[ -z ${TEST_COMMAND//[[:space:]]/} ]]; then
  echo 'Projekttest fehlt.' >&2
  exit 1
fi
bash -euo pipefail -c "$TEST_COMMAND"
