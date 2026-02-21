#!/usr/bin/env bash
# Pomodorino backend launcher
set -euo pipefail
cd "$(dirname "$0")"

source .venv/bin/activate

# Load .env for DD vars
set -a; source .env 2>/dev/null; set +a

export DD_LLMOBS_ENABLED=1
export DD_LLMOBS_ML_APP=pomodorino
export DD_SERVICE=pomodorino
export DD_ENV=development

exec ddtrace-run uvicorn main:app --port "${PORT:-8000}" "$@"
