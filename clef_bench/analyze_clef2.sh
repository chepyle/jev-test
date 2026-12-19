#!/usr/bin/env bash
# Paired analyses of Clef-2 against Jev, Kev-4B and Clef-flash from the run ledgers; no network.
set -eu
cd "$(dirname "$0")/.."
R=results
uv run jev-bench report $R/clef-2-full
uv run jev-bench report $R/clef-2-intents-test
for base in jev:full-test kev4b:kev4b-full clef_flash:clef-flash-full; do
  name=${base%%:*}; dir=${base#*:}
  uv run jev-bench analyze --source $name=$R/$dir/predictions.jsonl \
    --source clef_2=$R/clef-2-full/predictions.jsonl --output analysis/${name//_/-}-vs-clef-2.json
done
for base in jev:jev-intents-test kev4b:kev4b-intents-test clef_flash:clef-flash-intents-test; do
  name=${base%%:*}; dir=${base#*:}
  uv run jev-bench analyze --source $name=$R/$dir/predictions.jsonl \
    --source clef_2=$R/clef-2-intents-test/predictions.jsonl \
    --output analysis/intents-${name//_/-}-vs-clef-2.json
done
uv run python analysis/paired_auc.py $R/full-test/predictions.jsonl \
  $R/clef-2-full/predictions.jsonl > analysis/paired-auc-clef-2.json
uv run python clef_bench/train_probe.py score clef-2 > analysis/clef-2-train-probe.json
uv run python analysis/decision_index_check.py > analysis/decision-index-check.json
uv run python kev_suites/summarize.py > analysis/kev-suites.md
