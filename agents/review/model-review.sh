#!/usr/bin/env bash
set -euo pipefail
codex review --base "${1:-origin/main}"
