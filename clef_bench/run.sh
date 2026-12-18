#!/usr/bin/env bash
# Score a prepared jev-bench dataset against a deployed Clef endpoint, resumably, under
# jobs/launch.py. Re-running the same command resumes from the ledger.
# Usage: [CLEF_MODEL=clef-2] clef_bench/run.sh <job-id> <data-dir> <output-dir> [concurrency]
# CLEF_MODEL: clef-flash (default, modal_app.py) or clef-2 (modal_app_clef2.py).
set -eu
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
export OPENROUTER_API_KEY=$LLM2JEV_API_KEY  # jev-bench sends this as the bearer key
MODEL=${CLEF_MODEL:-clef-flash}
URL=${CLEF_URL:-https://jakealbrecht--jev-test-$MODEL-server-api.modal.run}/v1/systemone  # CLEF_URL: your own deployment
exec uv run python jobs/launch.py "$1" "$2" "$3" --model "$MODEL" --endpoint "$URL" \
  --concurrency "${4:-16}" --timeout 600
