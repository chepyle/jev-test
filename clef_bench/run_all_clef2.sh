#!/usr/bin/env bash
# Intents, LexGLUE, Kev's suites, then the training-split probe for Clef-2
# (clef_bench/modal_app_clef2.py). Every stage resumes from its ledger, so re-running this
# script after an interruption continues where it stopped.
set -u
cd "$(dirname "$0")/.."
export CLEF_MODEL=clef-2
clef_bench/run.sh clef2-intents data/intents-test results/clef-2-intents-test 32 || exit 1
clef_bench/run.sh clef2-full data/full-test results/clef-2-full 32 || exit 1
kev_suites/run_clef.sh
uv run --env-file .env python clef_bench/train_probe.py run clef-2 || exit 1
echo "$(date -Is) all stages done"
