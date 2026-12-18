#!/usr/bin/env bash
# Clef-flash (clef_bench/modal_app.py) or, with CLEF_MODEL=clef-2, Clef-2 (clef_bench/modal_app_clef2.py) on Kev's frozen suites, scored by Kev's own kev.benchmark.
set -u
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
MODEL=${CLEF_MODEL:-clef-flash}
URL=${CLEF_URL:-https://jakealbrecht--jev-test-$MODEL-server-api.modal.run}
cd third_party/kev
OUT=../../results/kev-suites
export KEV_REMOTE_API_KEY=$LLM2JEV_API_KEY  # the endpoint reuses the llm2jev-serve-key secret
for spec in "transfer-v4 evals/v4/transfer-v4 dev" "transfer-v4 evals/v4/transfer-v4 test" "decision-v7 evals/v7/decision-v7 dev" "decision-v7 evals/v7/decision-v7 test"; do
  set -- $spec; name=$1; suite=$2; split=$3
  dir=$OUT/$MODEL-$name-$split
  [ -f "$dir/report.json" ] && { echo "skip $dir"; continue; }
  rm -rf "$dir"
  flag=""; [ "$split" = test ] && flag="--allow-test"
  echo "$(date -Is) start $dir"
  uv run python -m kev.benchmark --remote "$URL" --remote-model "$MODEL" \
    --remote-concurrency 8 --suite "$suite" $flag --out "$dir" > "$dir.log" 2>&1
  echo "$(date -Is) exit $? $dir"
done
