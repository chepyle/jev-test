# Results

## Run: full LexGLUE test, 2026-09-21

- Model: `typesafe/jev-1.13` (resolved `typesafe/jev-1.13-20260917` for every response)
- Protocol: zero-shot, `lexglue-systemone-v1`, threshold 0.5, `--max-chars 48000`
- Coverage: 23,607 / 23,607 scored, 0 failed. One relaunch after two HTTP 520s (retried).
- Cost: $4.02 reported by OpenRouter (pre-run estimate $3.98 ± 0.14 from n=50/task)
- Truncated inputs: SCOTUS 613/1400, EUR-LEX 266/5000, ECtHR A/B 20/1000 each

## F1 against published fine-tuned baselines

Baselines: [LexGLUE leaderboard](https://github.com/coastalcph/lex-glue#leaderboard),
medium-sized models, mean of 5 seeds, fine-tuned on each training set. Jev intervals: 95%
bootstrap over test examples, 1,000 resamples, seed 0, from `analysis/full-test.json` (the
same intervals as the HTML report). The leaderboard gives no intervals. Until the 2026-11-05
audit this table carried intervals from an uncommitted 300-resample run, including macro-F1
intervals no committed script produced; six of seven μ-F1 intervals differed from the report's
in the last digit.

| Task | Jev μ-F1 [95% CI] | BERT | Legal-BERT | Jev m-F1 [95% CI] | BERT | Legal-BERT |
|---|---|---:|---:|---|---:|---:|
| ECtHR A | 73.0 [71.0, 74.9] | 71.2 | 70.0 | 71.3 [67.4, 74.2] | 63.6 | 64.0 |
| ECtHR B | 75.4 [74.0, 76.9] | 79.7 | 80.4 | 72.6 [68.9, 75.4] | 73.4 | 74.7 |
| SCOTUS | 72.6 [70.1, 74.8] | 68.3 | 76.4 | 62.1 [57.8, 65.2] | 58.3 | 66.5 |
| EUR-LEX | 39.1 [38.8, 39.4] | 71.4 | 72.1 | 37.0 [36.3, 37.6] | 57.2 | 57.4 |
| LEDGAR | 75.3 [74.5, 76.2] | 87.6 | 88.2 | 63.3 [62.0, 64.3] | 81.8 | 83.0 |
| UNFAIR-ToS | 76.4 [74.2, 78.4] | 95.6 | 96.0 | 54.4 [49.8, 58.1] | 81.3 | 83.0 |
| CaseHOLD | 77.3 [76.0, 78.7] | 70.8 | 75.3 | 77.3 [76.0, 78.7] | 70.8 | 75.3 |
| Arithmetic mean | 69.9 | 77.8 | 79.8 | 62.6 | 69.5 | 72.0 |
| Harmonic mean | 66.3 | 76.7 | 78.9 | 59.3 | 68.2 | 70.8 |

## Agreement with gold, calibration, and ranking (Jev only)

`jev-bench analyze --source jev=results/full-test/predictions.jsonl --output analysis/full-test.json`.
Kappa CIs: 95% bootstrap, 1000 resamples, seed 0. Multi-label kappa is Cohen's kappa per
label column, averaged over the task's real labels (no synthetic none-of-the-above column).
ECE: 10 equal-width bins; for choice tasks over the chosen label's probability, for
multi-label tasks over every (example, label) noul probability.

Single-label tasks:

| Task | n | Accuracy | Cohen's κ [95% CI] | MCC | Top-3 acc. | Mean confidence | ECE | Brier |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| SCOTUS | 1400 | 0.726 | 0.670 [0.642, 0.697] | 0.672 | 0.897 | 0.873 | 0.148 | 0.428 |
| LEDGAR | 10000 | 0.753 | 0.748 [0.740, 0.757] | 0.749 | 0.903 | 0.869 | 0.116 | 0.368 |
| CaseHOLD | 3600 | 0.773 | 0.716 [0.700, 0.734] | 0.717 | 0.968 | 0.810 | 0.038 | 0.302 |

Multi-label tasks:

| Task | n | Macro label κ [95% CI] | Pooled κ | Micro precision | Micro recall | Pred. / gold labels per doc | Macro ROC-AUC | ECE |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| ECtHR A | 1000 | 0.716 [0.674, 0.747] | 0.727 | 0.644 | 0.934 | 1.58 / 1.09 | 0.974 | 0.082 |
| ECtHR B | 1000 | 0.681 [0.651, 0.706] | 0.706 | 0.644 | 0.913 | 2.03 / 1.44 | 0.951 | 0.096 |
| EUR-LEX | 5000 | 0.337 [0.330, 0.344] | 0.347 | 0.294 | 0.583 | 10.09 / 5.08 | 0.902 | 0.099 |
| UNFAIR-ToS | 1607 | 0.493 [0.442, 0.534] | 0.425 | 0.287 | 0.925 | 0.37 / 0.12 | 0.992 | 0.073 |

Findings:

- **Multi-label errors are mostly over-prediction.** On all four multi-label tasks Jev
  predicts 1.4x to 3.2x as many labels as gold. Recall is high (0.91 to 0.93 on ECtHR and
  UNFAIR-ToS) and precision low (0.29 to 0.64). Ranking is strong: macro ROC-AUC 0.90 to 0.99.
  The deficit is in the fixed 0.5 cut-off, not in the ordering of labels.
- **UNFAIR-ToS micro-F1 is carried by the none-of-the-above column.** Upstream scoring adds
  a synthetic column for sentences with no unfair term (1435/1607 = 89% of test sentences). Over the 8
  real categories alone, Jev's micro-F1 is 2PR/(P+R) = 0.44. The published baselines are
  scored the same way, so the leaderboard comparison stays like-for-like, but 76.4 overstates
  how well Jev finds unfair clauses.
- **Choice probabilities are over-confident on SCOTUS and LEDGAR** (mean confidence 0.87 vs.
  accuracy 0.73/0.75; ECE 0.15/0.12). CaseHOLD is close to calibrated (ECE 0.04). The correct
  label is in the top 3 for 90% to 97% of documents.
- **Length:** LEDGAR, UNFAIR-ToS, and ECtHR A lose 7 to 16 micro-F1 points from the shortest
  to the longest length quartile (breakdown in `analysis/full-test.json`). SCOTUS truncated
  documents score no worse than untruncated ones (74.4 vs 71.2 μ-F1, n=613/787).

### Oracle threshold (diagnostic only, not a result)

The best single global threshold chosen on the *test* labels. Tuning on test data is not a
valid protocol; this bounds what validation-set threshold tuning could recover.

| Task | Oracle threshold | μ-F1 at 0.5 | μ-F1 at oracle | m-F1 at 0.5 | m-F1 at oracle |
|---|---:|---:|---:|---:|---:|
| ECtHR A | 0.60 | 73.0 | 74.3 | 71.3 | 72.4 |
| ECtHR B | 0.75 | 75.4 | 80.2 | 72.6 | 75.5 |
| EUR-LEX | 0.65 | 39.1 | 40.0 | 37.0 | 35.9 |
| UNFAIR-ToS | 0.90 | 76.4 | 90.6 | 54.4 | 35.2 |

A global threshold does not close the EUR-LEX gap (+0.9 μ-F1 at best). On UNFAIR-ToS it
trades macro-F1 for micro-F1, so per-label thresholds tuned on validation are the candidate
next step there (done: see "Jev with validation-tuned thresholds" below).

## Paired comparison with a reproduced BERT-base baseline

### Reproduction

BERT-base fine-tuned with the upstream `coastalcph/lex-glue` scripts (commit `419a49d`) on
Modal A100-40GB, one seed (1) per task; the leaderboard is a 5-seed mean. Cost: $21.58.
All code changes are in `bert/patch_upstream.py`; per-example test logits are in
`results/bert-seed1/` (gitignored), predictions exported with `bert/export_predictions.py`.

| Task | Reproduced μ-F1 / m-F1 | Published BERT | Epochs (early stop) |
|---|---|---|---:|
| ECtHR A | 70.3 / 61.9 | 71.2 / 63.6 | 7 |
| ECtHR B | 78.6 / 72.5 | 79.7 / 73.4 | 7 |
| SCOTUS | 67.2 / 60.7 | 68.3 / 58.3 | 10 |
| EUR-LEX | 71.6 / 56.5 | 71.4 / 57.2 | 11 |
| LEDGAR | 88.0 / 82.4 | 87.6 / 81.8 | 15 |
| UNFAIR-ToS | 95.2 / 80.0 | 95.6 / 81.3 | 12 |
| CaseHOLD | 70.8 | 70.8 | 4 |

Every task is within 1.1 μ-F1 of the published mean (m-F1 within 2.4), so the reproduction
stands in for the leaderboard BERT. Deviations from running the scripts as published:

- **Eager attention for ECtHR/SCOTUS.** transformers 4.44 defaults BERT to SDPA, which
  returns NaN for HierarchicalBert's all-padding segments (verified on real ECtHR cases:
  `modal run bert/lexglue_modal.py::trace`). Upstream's transformers 4.9 had only eager.
- **EUR-LEX trained up to 20 epochs.** `run_eurlex.sh` says 2 (set in commit `e7a46c9`
  alongside `GPU_NUMBER=6`); the maintainer reports 8 to 16 epochs for the published runs
  (coastalcph/lex-glue#21). Null result kept: the 2-epoch run scored **66.5 / 33.9**.
- **ECtHR A test logits recomputed under fp16 autocast.** `--fp16_full_eval` casts the
  model to half precision after training; 9510/10000 ECtHR A test logits came back NaN
  (scored 19.9 / 12.2). Recomputing from the saved best model reproduces its logged
  validation μ/m-F1 exactly (0.706 / 0.643). No other task had NaN or inf logits.
- **SCOTUS head has 14 outputs** (`label_list = range(14)`) for 13 released classes; the
  unused column never wins the argmax and is dropped at export.

### Agreement with gold: Jev vs BERT

Cohen's κ against gold (per-label mean for multi-label tasks), 95% bootstrap CI, n as above.

| Task | Jev κ | BERT κ | Jev ECE | BERT ECE |
|---|---|---|---:|---:|
| ECtHR A | **0.716** [0.674, 0.747] | 0.617 [0.578, 0.649] | 0.082 | 0.032 |
| ECtHR B | 0.681 [0.651, 0.706] | 0.710 [0.677, 0.738] | 0.096 | 0.034 |
| SCOTUS | **0.670** [0.642, 0.697] | 0.611 [0.581, 0.641] | 0.148 | 0.259 |
| EUR-LEX | 0.337 [0.330, 0.344] | **0.551** [0.539, 0.560] | 0.099 | 0.012 |
| LEDGAR | 0.748 [0.740, 0.757] | **0.877** [0.871, 0.883] | 0.116 | 0.109 |
| UNFAIR-ToS | 0.493 [0.442, 0.534] | **0.775** [0.708, 0.823] | 0.073 | 0.005 |
| CaseHOLD | **0.716** [0.700, 0.734] | 0.635 [0.616, 0.654] | 0.038 | 0.049 |

Bold marks non-overlapping intervals. ECtHR B intervals overlap.

### Paired comparison on identical test examples

`jev-bench analyze --source jev=... --source bert=...` → `analysis/jev-vs-bert.json`.
ΔF1 = Jev − BERT, paired bootstrap (1000 resamples, seed 0). McNemar: exact binomial test on
examples where exactly one model is fully correct (whole label set for multi-label tasks).

| Task | Inter-model κ | Same prediction | Only Jev right | Only BERT right | McNemar p | Δ μ-F1 [95% CI] | Δ m-F1 [95% CI] |
|---|---:|---:|---:|---:|---:|---|---|
| ECtHR A | 0.72 | 50.8% | 136 | 182 | 0.012 | +2.7 [+0.5, +4.8] | +9.5 [+5.8, +13.2] |
| ECtHR B | 0.72 | 43.7% | 109 | 246 | 3e-13 | −3.2 [−4.9, −1.4] | 0.0 [−3.5, +3.4] |
| SCOTUS | 0.57 | 64.1% | 249 | 174 | 3e-4 | +5.4 [+2.5, +8.1] | +1.4 [−4.0, +6.0] |
| EUR-LEX | 0.32 | 0.0% | 0 | 301 | 5e-91 | −32.5 [−33.1, −31.9] | −19.4 [−20.5, −18.2] |
| LEDGAR | 0.77 | 77.0% | 350 | 1615 | 1e-193 | −12.7 [−13.5, −11.8] | −19.1 [−20.5, −17.5] |
| UNFAIR-ToS | 0.42 | 75.1% | 31 | 348 | 5e-69 | −18.8 [−20.9, −16.7] | −25.7 [−30.8, −20.2] |
| CaseHOLD | 0.61 | 68.7% | 562 | 329 | 5e-15 | +6.5 [+4.8, +8.0] | +6.5 [+4.8, +8.0] |

Inter-model κ is pooled over label cells for multi-label tasks. "Same prediction" is an
identical label set.

Threshold-free ranking, macro ROC-AUC (`analysis/paired_auc.py` → `analysis/paired-auc.json`,
1000 paired resamples):

| Task | Jev | BERT | Δ [95% CI] |
|---|---:|---:|---|
| ECtHR A | 0.974 | 0.959 | +0.015 [+0.008, +0.022] |
| ECtHR B | 0.951 | 0.937 | +0.015 [+0.005, +0.026] |
| EUR-LEX | 0.902 | 0.947 | −0.045 [−0.048, −0.042] |
| UNFAIR-ToS | 0.992 | 0.977 | +0.015 [+0.006, +0.026] |

Findings:

- **Zero-shot Jev beats fine-tuned BERT on three tasks with paired significance:** CaseHOLD
  (+6.5 μ-F1), SCOTUS (+5.4 μ-F1), and ECtHR A (+2.7 μ-F1, +9.5 m-F1). It loses on LEDGAR,
  UNFAIR-ToS, EUR-LEX, and ECtHR B micro-F1. After a Holm correction across all 98 paired
  full-test comparisons in this file (`analysis/multiplicity.json`), ECtHR A's μ-F1 lead no longer
  holds (Holm-adjusted p 0.22); CaseHOLD and SCOTUS do. Read at BERT's own input length
  (controls section below), the SCOTUS lead holds (+4.6 [+1.7, +7.4]) and the ECtHR A lead does
  not (+2.1 [−0.1, +4.3]).
- **On ECtHR A the F1 and McNemar results point in opposite directions.** Jev has higher
  F1 but fewer exactly correct label sets (136 vs 182, p=0.012), because over-predicted
  labels cost partial F1 credit but zero exact-match credit.
- **Jev ranks multi-label candidates better than BERT on ECtHR A/B and UNFAIR-ToS**
  (+0.015 AUC each, intervals above zero). There, the F1 deficit comes from Jev's
  uncalibrated 0.5 threshold (ECE 0.07 to 0.10 vs BERT's 0.005 to 0.034), not its ranking.
  EUR-LEX is the exception: BERT ranks better (−0.045 AUC) and wins on every metric.
- **The models make different mistakes.** Inter-model κ is 0.32 to 0.77. At least one model
  is right on 85.0% of SCOTUS cases (Jev 72.6%, BERT 67.2%), 86.4% of CaseHOLD
  (77.3% / 70.8%), and 91.5% of LEDGAR (75.3% / 88.0%). This is an upper bound on
  combining them, not a result; no ensemble was built or validated.
- **Single seed.** BERT's seed-to-seed spread is not measured here, so paired intervals
  cover test-sample variation only. Differences under about 1 F1 point (the gap between
  this seed and the published 5-seed means) should not be read as model differences.

## Third model: GPT-5.6 Luna (zero-shot, chat protocol)

- Model: `openai/gpt-5.6-luna`, run 2026-09-22, 23,607 / 23,607 scored, 0 failed
- Cost: $16.45 reported by OpenRouter (projection from n=50/task: $16.48); 41.5M input and
  5.5M output tokens. One 403 (key weekly limit) stopped the run at 92.3%; `--resume
  --retry-failed` completed it with 1,813 pending and 21,794 checkpointed (1 extra attempt).
- Protocol: `--protocol chat`, not System One. The System One endpoint rejects the model
  ("Model openai/gpt-5.6-luna does not exist"; it serves TypeSafe models only). Same task
  instructions, label descriptions, 48,000-character truncation, and gold isolation, but the
  answer is JSON generated under a strict schema, and multi-label tasks return a label set:
  **no probabilities, no threshold, so no ROC-AUC or calibration for Luna.**
- **The multi-label question differs.** `chat` appends "Select every option that applies, or
  none." and lists bare numbered options; System One asks one yes/no question per label ("Does
  this label apply: …?") with a true and a false criterion sentence (`questions.py`). All four of
  Luna's leads over Jev are on multi-label tasks. Earlier versions of this section, README and
  the report said "same instructions" / "same questions" without this difference (found in the
  2026-11-05 audit). The prompt control in "Controls: redraw, context and prompt" below asks Luna
  System One's per-label questions on the same documents.

### F1, all three models

| Task | Luna μ-F1 [95% CI] | Jev μ-F1 | BERT μ-F1 | Luna m-F1 | Jev m-F1 | BERT m-F1 |
|---|---|---:|---:|---:|---:|---:|
| ECtHR A | **78.9** [76.9, 80.8] | 73.0 | 70.3 | **75.4** | 71.3 | 61.9 |
| ECtHR B | 78.8 [77.3, 80.2] | 75.4 | 78.6 | 73.3 | 72.6 | 72.5 |
| SCOTUS | 68.3 [65.9, 70.6] | **72.6** | 67.2 | 59.7 | 62.1 | 60.7 |
| EUR-LEX | 42.9 [42.4, 43.4] | 39.1 | **71.6** | 39.3 | 37.0 | **56.5** |
| LEDGAR | 74.6 [73.8, 75.5] | 75.3 | **88.0** | 62.2 | 63.3 | **82.4** |
| UNFAIR-ToS | 78.8 [76.8, 80.7] | 76.4 | **95.2** | 60.9 | 54.4 | **80.0** |
| CaseHOLD | 76.8 [75.4, 78.1] | 77.3 | 70.8 | 76.8 | 77.3 | 70.8 |
| Arithmetic mean | 71.3 | 69.9 | 77.4 | 63.9 | 62.6 | 69.3 |
| Harmonic mean | 68.4 | 66.3 | 76.3 | 61.1 | 59.3 | 68.0 |

BERT is the seed-1 reproduction above. Bold marks a best score separated from the others by
the paired tests below.

### Paired differences (1000-resample paired bootstrap, seed 0; McNemar on exact label sets)

Jev − Luna (`analysis/three-way.json`):

| Task | Δ μ-F1 [95% CI] | Δ m-F1 [95% CI] | Only Jev / only Luna exact | McNemar p | Inter-model κ |
|---|---|---|---:|---:|---:|
| ECtHR A | −5.9 [−7.4, −4.2] | −4.1 [−7.4, −0.5] | 68 / 204 | 6e-17 | 0.82 |
| ECtHR B | −3.4 [−4.5, −2.2] | −0.7 [−3.9, +3.2] | 84 / 159 | 2e-6 | 0.84 |
| SCOTUS | +4.3 [+2.4, +6.3] | +2.4 [−0.7, +5.4] | 133 / 73 | 4e-5 | 0.77 |
| EUR-LEX | −3.9 [−4.3, −3.4] | −2.3 [−2.9, −1.6] | 0 / 10 | 0.002 | 0.63 |
| LEDGAR | +0.7 [+0.1, +1.3] | +1.1 [+0.1, +2.1] | 508 / 441 | 0.03 | 0.86 |
| UNFAIR-ToS | −2.4 [−4.0, −0.8] | −6.6 [−10.1, −3.4] | 68 / 115 | 6e-4 | 0.78 |
| CaseHOLD | +0.5 [−0.9, +1.9] | +0.5 [−0.9, +1.9] | 315 / 296 | 0.47 | 0.74 |

Luna − BERT (`analysis/luna-vs-bert.json`):

| Task | Δ μ-F1 [95% CI] | Δ m-F1 [95% CI] | Only Luna / only BERT exact | McNemar p | Inter-model κ |
|---|---|---|---:|---:|---:|
| ECtHR A | +8.6 [+6.4, +10.8] | +13.6 [+9.7, +17.6] | 206 / 116 | 6e-7 | 0.73 |
| ECtHR B | +0.2 [−1.6, +1.9] | +0.7 [−3.9, +5.4] | 145 / 207 | 0.001 | 0.73 |
| SCOTUS | +1.1 [−1.9, +4.3] | −1.0 [−6.4, +3.4] | 251 / 236 | 0.53 | 0.52 |
| EUR-LEX | −28.6 [−29.3, −27.9] | −17.2 [−18.3, −15.9] | 5 / 296 | 1e-80 | 0.38 |
| LEDGAR | −13.3 [−14.2, −12.4] | −20.2 [−21.7, −18.6] | 356 / 1688 | 9e-207 | 0.76 |
| UNFAIR-ToS | −16.4 [−18.5, −14.3] | −19.1 [−24.3, −13.6] | 40 / 310 | 7e-53 | 0.46 |
| CaseHOLD | +5.9 [+4.1, +7.6] | +5.9 [+4.1, +7.6] | 599 / 385 | 9e-12 | 0.58 |

Agreement with gold, Luna: macro label κ ECtHR A 0.761 [0.710, 0.798], ECtHR B 0.705
[0.671, 0.732], EUR-LEX 0.370 [0.361, 0.377], UNFAIR-ToS 0.567 [0.521, 0.609]; Cohen's κ
SCOTUS 0.630 [0.601, 0.657], LEDGAR 0.741 [0.733, 0.750], CaseHOLD 0.710 [0.693, 0.727].

Findings:

- **The two zero-shot models are close, and neither dominates.** Luna leads on ECtHR A
  (+5.9 μ-F1), ECtHR B (+3.4), EUR-LEX (+3.9), and UNFAIR-ToS (+2.4). Jev leads on SCOTUS
  (+4.3) and marginally on LEDGAR (+0.7, lower CI bound +0.1). CaseHOLD is a tie. Arithmetic
  mean μ-F1 71.3 vs 69.9. Two of these do not survive the Holm correction
  (`analysis/multiplicity.json`): LEDGAR (adjusted p 0.45) and UNFAIR-ToS (0.056). Asked Jev's
  per-label questions (controls section below), Luna keeps its ECtHR A, ECtHR B and UNFAIR-ToS
  leads, and its EUR-LEX lead shrinks to −0.8 [−1.9, +0.4] (Jev − Luna, 500-document sample):
  the EUR-LEX gap is the question wording, the other three are the models.
- **They agree with each other more than either agrees with BERT** (Jev-Luna κ 0.63 to 0.86
  vs 0.32 to 0.77 for either against BERT; Jev-BERT 0.32 to 0.77, Luna-BERT 0.38 to 0.76): the
  two zero-shot models make similar errors.
- **Luna over-predicts less on multi-label tasks** (ECtHR A 1.44 labels per document vs Jev
  1.58 and gold 1.09; EUR-LEX 5.97 vs 10.09 and gold 5.08), consistent with its gains there.
  Jev's multi-label answers pass through the fixed 0.5 threshold; Luna chooses a set directly.
- **Both zero-shot models trail fine-tuned BERT by 12.7 to 32.5 μ-F1 on EUR-LEX, LEDGAR, and
  UNFAIR-ToS** (Jev 12.7 to 32.5, Luna 13.3 to 28.6), the tasks with many or rare labels, and
  both beat it on CaseHOLD.
- **ECtHR B Luna vs BERT:** F1 ties (+0.2 [−1.6, +1.9]) but BERT gets more exact label sets
  (207 vs 145, p=0.001).
- The 350-example sample (50/task) run beforehand separated only ECtHR B; the full run
  separates five of seven Jev-Luna pairs. Sample result kept in
  `analysis/sample50-jev-vs-luna.json`.

## Jev with validation-tuned thresholds (multi-label tasks)

Jev's multi-label answers are per-label probabilities cut at 0.5. Thresholds were chosen on
the **validation** split and applied once to the stored test probabilities; test labels were
used only to score the frozen choice (`analysis/tune_threshold.py` →
`analysis/threshold-tuning.json`, rerun twice with identical output).

- Validation run: `typesafe/jev-1.13` (resolved `jev-1.13-20260917`, same as test), 9,275 /
  9,275 examples (ECtHR A/B 1,000 each, EUR-LEX 5,000, UNFAIR-ToS 2,275), $2.47. HTTP 529
  ("Overloaded") hit 39 times; the wrapper resumed each (fixed afterwards in `3490d86`).
- Rules fixed before scoring test: **primary**, one threshold per task maximizing validation
  micro-F1; **secondary**, one threshold per label maximizing that label's validation F1.
  Grid 0.05 to 0.95 by 0.05, ties to the value nearest 0.5. Labels with no positive
  validation example keep 0.5.
- This is allowed by the protocol (no test data, no training examples in prompts). It has no
  counterpart for Luna, whose chat answers carry no probabilities, or for BERT, which uses
  upstream's fixed 0.5.

| Task | Chosen (per task) | 0.5 μ / m | Per task μ / m | Per label μ / m | BERT μ / m |
|---|---:|---|---|---|---|
| ECtHR A | 0.65 | 73.0 / 71.3 | 74.0 / 70.6 | 74.3 / 73.8 | 70.3 / 61.9 |
| ECtHR B | 0.75 | 75.4 / 72.6 | 80.2 / 75.5 | 80.0 / 74.3 | 78.6 / 72.5 |
| EUR-LEX | 0.70 | 39.1 / 37.0 | 39.4 / 35.1 | 47.9 / 45.4 | 71.6 / 56.5 |
| UNFAIR-ToS | 0.90 | 76.4 / 54.4 | 90.6 / 35.2 | 91.9 / 67.9 | 95.2 / 80.0 |
| All 7 tasks, arithmetic mean | | 69.9 / 62.6 | 72.8 / 59.9 | **74.2 / 66.3** | 77.4 / 69.3 |
| All 7 tasks, harmonic mean | | 66.3 / 59.3 | 68.4 / 54.2 | 71.7 / 64.5 | 76.3 / 68.0 |

The means include the three single-label tasks unchanged. Paired bootstrap on test (1000
resamples, seed 0), Δ μ-F1 / Δ m-F1 with 95% CIs:

| Task | Per task − 0.5 | Per label − 0.5 | Per task − BERT | Per label − BERT |
|---|---|---|---|---|
| ECtHR A | +1.0 [−0.5, +2.7] / −0.8 [−4.5, +2.7] | +1.3 [−0.3, +3.2] / +2.5 [+0.6, +4.7] | +3.7 [+1.7, +6.0] / +8.7 [+4.2, +13.0] | +4.0 [+1.8, +6.4] / +12.0 [+8.3, +16.1] |
| ECtHR B | +4.8 [+3.5, +6.1] / +2.9 [+0.4, +5.7] | +4.6 [+3.1, +6.0] / +1.7 [−0.7, +4.6] | +1.6 [0.0, +3.2] / +2.9 [−0.4, +6.5] | +1.4 [−0.2, +3.1] / +1.7 [−1.5, +5.1] |
| EUR-LEX | +0.4 [0.0, +0.8] / −1.9 [−2.6, −1.3] | +8.9 [+8.5, +9.2] / +8.4 [+7.8, +9.0] | −32.1 [−32.8, −31.5] / −21.4 [−22.4, −20.1] | −23.6 [−24.2, −23.1] / −11.0 [−12.1, −9.8] |
| UNFAIR-ToS | +14.2 [+11.9, +16.5] / −19.1 [−25.2, −13.2] | +15.5 [+13.6, +17.4] / +13.6 [+9.0, +18.0] | −4.6 [−6.1, −3.2] / −44.8 [−50.8, −38.0] | −3.3 [−4.8, −1.9] / −12.1 [−17.9, −6.7] |

Findings:

- **The pre-registered primary (one threshold per task) helps micro-F1 but hurts macro-F1.**
  Mean μ-F1 69.9 → 72.8, mean m-F1 62.6 → 59.9. On UNFAIR-ToS a 0.9 cut gains 14.2 μ-F1
  and loses 19.1 m-F1: it suppresses rare categories along with false positives.
- **Per-label thresholds improve both** (mean 74.2 / 66.3), gaining on every multi-label task
  in μ-F1, most on UNFAIR-ToS (+15.5) and EUR-LEX (+8.9). With 8 to 100 thresholds fitted to
  1,000 to 5,000 validation documents they can overfit; the test gains are measured on held-out
  data, so overfitting would show up as smaller gains, not inflated ones.
- **Against BERT:** ECtHR B moves from −3.2 μ-F1 to +1.6 [0.0, +3.2] (per task), a
  borderline win; ECtHR A widens to +4.0. UNFAIR-ToS narrows from −18.8 to −3.3 μ-F1 but
  macro-F1 still trails by 12. **EUR-LEX remains far behind (−23.6 μ-F1)** even with
  per-label thresholds, consistent with its lower ranking quality (ROC-AUC 0.902 vs 0.947).
- With per-label thresholds Jev leads fine-tuned BERT on 3 of 7 tasks (ECtHR A, SCOTUS,
  CaseHOLD), ties on ECtHR B (+1.4 [−0.2, +3.1]; the borderline +1.6 [0.0, +3.2] is the per-task
  threshold) and trails on 3 (EUR-LEX, LEDGAR, UNFAIR-ToS). An earlier version counted ECtHR B as
  a fourth win by borrowing the per-task interval. The overall
  mean gap shrinks from 7.5 to 3.2 μ-F1 and from 6.7 to 3.0 m-F1.
- The Jev-vs-Luna and Jev-vs-BERT tables above use the 0.5 default and remain the zero-tuning
  comparison. Luna 71.3 / 63.9 falls between Jev at 0.5 and Jev with per-label thresholds.

## Corroboration outside law: intent detection (BANKING77, CLINC150)

Purpose: test the LEDGAR explanation (zero-shot errors cluster on fine-grained labels whose
boundaries are annotation conventions) on non-legal benchmarks with published fine-tuned
baselines. Jev only; baselines are the papers' numbers, so there is **no paired test**.

- Run: `typesafe/jev-1.13` (resolved `jev-1.13-20260917`), System One choice question over
  all intents, 8,580 / 8,580 test examples, 0 failures, 0 retries, $0.78 (projected $0.78
  from n=50/task).
- Data: BANKING77 from PolyAI-LDN/task-specific-datasets@57ec275 (SHA-256-checked CSVs; the
  Hub repo is only a loading script), 3,080 test queries, 40 per intent. CLINC150
  `clinc/clinc_oos@155b9c7`, config `plus` (the paper's OOS+), 4,500 in-scope + 1,000
  out-of-scope. Label descriptions are the intent codes with underscores as spaces; `oos` is
  "out of scope (the request fits none of the other intents)".
- Baselines, read from the papers' tables: BANKING77, Casanueva et al. (2020) Table 3,
  BERT-TUNED (BERT-large); CLINC150, Larson et al. (2019) Table 2, BERT, oos-train, OOS+.
  Neither reports intervals.

| Benchmark | Metric | Jev zero-shot [95% CI] | Fine-tuned BERT (published) |
|---|---|---|---:|
| BANKING77 | accuracy | 80.6 [79.3, 82.0] | 93.66 full; 90.03 at 30/intent; 83.42 at 10/intent |
| CLINC150 | in-scope accuracy | 89.0 [88.1, 90.0] | 96.7 |
| CLINC150 | out-of-scope recall | **88.1** [86.1, 90.0] | 59.2 (best in that column: Rasa, 66.0) |

Jev also: BANKING77 macro-F1 79.8, Cohen's κ 0.804, top-3 accuracy 91.4, ECE 0.089;
CLINC150 overall accuracy 88.9, κ 0.884, top-3 97.2, ECE 0.027, out-of-scope precision 81.9
(`analysis/intents-test.json`). The paper reports no out-of-scope precision, so the recall
gain cannot be priced against false out-of-scope calls on the BERT side.

Findings:

- **Same direction as LEDGAR.** Fine-grained single-domain intents trail fine-tuning by 13.0
  points (BANKING77), close to LEDGAR's 12.7; CLINC150's coarser multi-domain intents trail by
  7.7. Jev on BANKING77 falls below BERT trained on 10 examples per intent (−2.8).
- **The errors are label conventions again.** The largest BANKING77 confusion (30 of 596
  errors) is `get_physical_card` read as `change_pin`, on queries such as "I do not have my
  pin" and "How do I set-up my PIN for the new card?", which the annotators filed under
  getting a physical card. On CLINC150 the top pairs are `reminder_update`→`reminder` and
  `change_user_name`→`user_name`. The top 8 pairs account for 23% and 22% of errors.
- **Out-of-scope detection reverses the gap: +28.9 recall over BERT.** Recognizing that a
  request fits none of 150 intents takes judgment that 250 out-of-scope training queries do
  not teach well; the paper calls out-of-scope recall "much lower than in-scope across all
  methods". This parallels Jev's LexGLUE wins on CaseHOLD and SCOTUS. Cost: some in-scope
  queries go to out-of-scope (`change_accent` 20, `cancel` 17, `no` 16).
- Caveats: published baselines, not paired runs; BERT-large for BANKING77 vs our BERT-base
  reproduction for LexGLUE; both datasets are public since 2019 to 2020, so training-data
  overlap cannot be excluded.

## Kev's suites: Jev, Luna and Kev-4B on the Kev benchmark

[Kev](https://github.com/jaredpalmer/kev) is a family of open-weight decision models on
Qwen3.5/3.8 bases that serve TypeSafe's System One API. Its README scores Kev and Jev on two
frozen suites: `transfer-v4` ("new sources": QNLI, SciQ, PAWS, MMLU, Emotion,
TweetEval-offensive, held-out policy and rule items, none in Kev's training data) and
`decision-v7` ("trained sources": held-out items from Kev's ten training datasets, including
BANKING77, plus generated policies and rules).

- Runs 2026-09-27, all four splits (dev and locked test) of both suites, scored by Kev's own
  `kev.benchmark --remote` so metrics are computed exactly as Kev computes them. Suites and
  scorer from Kev commit `5920c5f`. Commands: `kev_suites/run_{jev,luna,kev}.sh`,
  `kev_suites/summarize.py`; output `analysis/kev-suites.{json,md}`.
- Jev: OpenRouter System One, `typesafe/jev-1.13` (served `jev-1.13-20260917`), 3,908 / 3,908
  records, 0 rejected.
- Luna: `openai/gpt-5.6-luna` behind `jev_test.chatshim`, a local System One endpoint that
  asks all of a record's questions in one strict-JSON chat call and returns one-hot answers.
  3,908 / 3,908 records, 0 rejected, 0 retries, $0.35. **One-hot answers, so accuracy only:**
  Luna's ECE, Brier and NLL are not meaningful and are not reported.
- Kev-4B: `jaredpalmer/kev-4b` (r10 release, bf16, temperature 2.41 applied by the server),
  served by Kev's own `kev_modal.py` at `5920c5f` on a Modal L40S. 3,908 / 3,908 records,
  0 rejected. The probabilities are temperature-scaled, as Kev ships them.
- BERT: not applicable. The LexGLUE baseline is one fine-tuned head per LexGLUE task; it has
  no head for these label sets.
- Harness checks:
  - Jev on `transfer-v4` dev: Kev published accuracy 0.857, ECE 0.049, Brier 0.211 (via
    Vercel AI Gateway); this run gives 0.855, 0.049, 0.211 via OpenRouter (1 of 656 answers
    differs).
  - Kev-4B: our served accuracy is within 0.004 of Kev's published fp32 numbers on every
    split (test: 0.838 vs 0.838, 0.866 vs 0.865), ECE within 0.005.
  - Serving code: the same four splits served at Kev `f2bb629` (8k-token context) and
    `5920c5f` (64k) differ by 0 to 4 argmax answers per split, accuracy by at most 0.0015,
    probabilities by at most 0.054. `5920c5f` is used because LexGLUE documents need the
    longer context (next section).

Intervals: 95% bootstrap over record groups (contrastive pairs resample together), 1000
resamples, seed 0, the same resamples for every quantity; differences are paired on identical
questions. n counts questions in Kev's "clean" variant.

| Split | n | Jev [95% CI] | Luna [95% CI] | Kev-4B [95% CI] | Jev − Luna [95% CI] | Jev − Kev-4B [95% CI] |
|---|---:|---|---|---|---|---|
| transfer-v4 dev | 656 | 0.855 [0.826, 0.883] | 0.881 [0.854, 0.907] | 0.814 [0.779, 0.845] | −0.026 [−0.051, −0.003] | +0.041 [0.012, 0.072] |
| transfer-v4 test | 656 | 0.877 [0.848, 0.901] | 0.898 [0.874, 0.920] | 0.838 [0.807, 0.867] | −0.021 [−0.043, −0.002] | +0.038 [0.012, 0.067] |
| decision-v7 dev | 1264 | 0.845 [0.823, 0.867] | 0.862 [0.840, 0.882] | 0.871 [0.849, 0.893] | −0.017 [−0.031, −0.001] | −0.026 [−0.046, −0.007] |
| decision-v7 test | 1200 | 0.835 [0.813, 0.856] | 0.846 [0.821, 0.867] | 0.866 [0.846, 0.888] | −0.011 [−0.028, 0.008] | −0.031 [−0.049, −0.011] |

| Split | Jev ECE / Brier / wrong at ≥ 0.9 | Kev-4B ECE / Brier / wrong at ≥ 0.9 | Kev-4B ECE before temperature (published) |
|---|---|---|---:|
| transfer-v4 dev | 0.049 / 0.211 / 0.037 | 0.037 / 0.243 / 0.009 | – |
| transfer-v4 test | 0.035 / 0.177 / 0.024 | 0.017 / 0.224 / 0.017 | 0.085 |
| decision-v7 dev | 0.062 / 0.237 / 0.053 | 0.013 / 0.182 / 0.016 | – |
| decision-v7 test | 0.056 / 0.246 / 0.041 | 0.019 / 0.186 / 0.008 | 0.080 |

Findings:

- **On new sources the order is Luna > Jev > Kev-4B.** Jev leads Kev-4B by 3.8 to 4.1 points
  with paired intervals above zero on both splits. Luna leads Jev by 2.1 to 2.6; on
  `transfer-v4` test the interval's upper end is −0.002 with this seed and 0.000 with others,
  so that split is borderline.
- **On Kev's training sources Kev-4B leads** Jev by 2.6 to 3.1 points (intervals below zero)
  and Luna by about 2. `decision-v7` is in-distribution for Kev and zero-shot for Jev and
  Luna, so this row measures what Kev's training buys, not a like-for-like comparison.
- **Kev-4B's served probabilities are better calibrated than Jev's** (test ECE 0.017 and 0.019
  vs 0.035 and 0.056; confident errors 0.8% to 1.7% vs 2.4% to 4.1%). That is Kev's
  temperature fit, made on its in-distribution development data: before it, Kev-4B's ECE was
  0.085 and 0.080, worse than Jev's raw 0.035 and 0.056. Jev has no fit here. Brier tracks
  accuracy more than calibration: Jev's Brier is lower on new sources, Kev-4B's on trained.
- **Per-source gaps are small-n (40 to 160).** Kev-4B's largest deficits to Jev on new sources
  are MMLU (0.700 vs 0.862, n=80), the composed-rule items (0.812 to 0.875 vs 0.906 to 1.000,
  n=32 each) and the deadline items (0.800 vs 0.900, n=40); its advantage is TweetEval
  offensive (0.850 vs 0.762). Jev's `return_window` items (0.600, n=40) trail both Luna
  (0.850) and Kev-4B (0.900). Full tables in `analysis/kev-suites.md`.
- Jev's BANKING77 accuracy here (0.738, n=80, Kev's option wording) is below its full-test
  80.6 [79.3, 82.0] from the section above. The 80-item sample's interval is about ±0.10, so
  this is not evidence of a difference. Kev-4B (0.850) was trained on BANKING77.

## Fourth model: Kev-4B on LexGLUE and the intent suite

- Model: `jaredpalmer/kev-4b` (r10, Qwen3.5-4B-Base + LoRA 16 + pointer head, bf16,
  temperature 2.41 applied by the server), served by Kev's `kev_modal.py` at Kev `5920c5f` on
  Modal L40S, run 2026-09-27. Same System One requests as Jev (`jev-bench run --endpoint
  <modal url> --model kev-latest`): same instructions, label descriptions, 48,000-character
  truncation, 0.5 multi-label threshold.
- LexGLUE test 23,607 / 23,607 and intents test 8,580 / 8,580, 0 failed, 0 retries. The
  intents job was killed at 1,530 and resumed (`jobs/kev4b-intents`); the ledger has 8,580
  unique ids.
- Cost: $8.01 Modal GPU for all Kev serving in this session (Kev suites, smoke test, both
  full runs); 73.3M input tokens on LexGLUE.
- Context: Kev's commit `f2bb629` serves states of at most 8,192 tokens and rejected a long
  ECtHR document with HTTP 422; `5920c5f` serves 64k. Kev-4B was trained on states of at most
  384 tokens (`MAX_STATE` in `kev/model.py`), so almost every LexGLUE document is longer than
  anything it trained on.

| Task | Kev-4B μ-F1 | Jev μ-F1 | Jev − Kev-4B Δ μ-F1 [95% CI] | Kev-4B m-F1 | Jev m-F1 | Δ m-F1 [95% CI] | Only Jev / only Kev exact | McNemar p |
|---|---:|---:|---|---:|---:|---|---:|---:|
| ECtHR A | 63.8 | 73.0 | +9.1 [+7.2, +11.0] | 60.4 | 71.3 | +10.9 [+7.7, +14.0] | 190 / 107 | 2e-6 |
| ECtHR B | 70.8 | 75.4 | +4.6 [+2.8, +6.3] | 65.4 | 72.6 | +7.2 [+4.1, +10.2] | 154 / 147 | 0.73 |
| SCOTUS | 59.3 | 72.6 | +13.3 [+10.9, +15.4] | 57.6 | 62.1 | +4.4 [+1.6, +7.1] | 230 / 44 | 1e-31 |
| EUR-LEX | 37.2 | 39.1 | +1.9 [+1.6, +2.2] | 36.0 | 37.0 | +1.1 [+0.5, +1.6] | 0 / 0 | 1 |
| LEDGAR | 68.0 | 75.3 | +7.3 [+6.6, +8.0] | 56.2 | 63.3 | +7.1 [+5.7, +8.3] | 1068 / 336 | 6e-89 |
| UNFAIR-ToS | 69.9 | 76.4 | +6.5 [+4.6, +8.5] | 47.3 | 54.4 | +7.1 [+3.9, +10.1] | 221 / 116 | 1e-8 |
| CaseHOLD | 65.5 | 77.3 | +11.8 [+10.4, +13.2] | 65.5 | 77.3 | +11.8 [+10.4, +13.3] | 618 / 193 | 1e-52 |
| Arithmetic mean | 62.1 | 69.9 | | 55.5 | 62.6 | | | |
| Harmonic mean | 59.4 | 66.3 | | 53.4 | 59.3 | | | |

Paired bootstrap, 1000 resamples, seed 0 (`analysis/jev-vs-kev4b.json`); ROC-AUC from
`analysis/paired-auc-kev4b.json`.

| Task | Kev-4B κ | Kev-4B ECE | Kev-4B mean conf. / accuracy | Jev ECE | Macro ROC-AUC Jev − Kev-4B [95% CI] |
|---|---:|---:|---|---:|---|
| ECtHR A | 0.587 | 0.095 | | 0.082 | +0.027 [+0.022, +0.034] |
| ECtHR B | 0.643 | 0.086 | | 0.096 | +0.014 [+0.009, +0.019] |
| SCOTUS | 0.536 | 0.080 | 0.555 / 0.593 | 0.148 | |
| EUR-LEX | 0.327 | 0.121 | | 0.099 | +0.011 [+0.009, +0.014] |
| LEDGAR | 0.674 | 0.244 | 0.436 / 0.680 | 0.116 | |
| UNFAIR-ToS | 0.418 | 0.157 | | 0.073 | +0.006 [+0.003, +0.009] |
| CaseHOLD | 0.569 | 0.053 | 0.602 / 0.655 | 0.038 | |

Intent detection (`analysis/intents-jev-vs-kev4b.json`):

| Benchmark | Kev-4B | Jev | Jev − Kev-4B [95% CI] | Kev-4B ECE / mean conf. |
|---|---:|---:|---|---|
| BANKING77 accuracy | 84.2 | 80.6 | −3.5 [−4.6, −2.3] | 0.146 / 0.696 |
| CLINC150 overall accuracy | 76.8 | 88.9 | +12.1 [+11.1, +13.2] | 0.322 / 0.446 |
| CLINC150 in-scope accuracy | 79.4 | 89.0 | | |
| CLINC150 out-of-scope recall / precision | 64.9 / 69.0 | 88.1 / 81.9 | | |

Findings:

- **Jev beats Kev-4B on all seven LexGLUE tasks,** μ-F1 by 1.9 to 13.3 points with every
  paired interval above zero; mean μ-F1 69.9 vs 62.1. The largest gaps are SCOTUS (+13.3) and
  CaseHOLD (+11.8), the smallest EUR-LEX (+1.9), where both are weak. Kev-4B's mean is below
  Luna (71.3) and fine-tuned BERT (77.4) as well. Jev also ranks multi-label candidates
  better (macro ROC-AUC +0.006 to +0.027, all intervals above zero), so the gap is not
  only a threshold effect.
- **Length is part of the explanation, not all of it.** Kev-4B trained on states of at most
  384 tokens; most LexGLUE documents are far longer. But CaseHOLD (no document truncated)
  shows the second-largest gap, and LEDGAR clauses (0 truncated) show +7.3, so
  short inputs do not close it. This run does not separate length from task difficulty.
- **Kev-4B is under-confident where Jev is over-confident.** Its mean confidence is below
  its accuracy on every single-label task, most on the largest label sets: LEDGAR (100
  labels) 0.44 at 0.68 accuracy, ECE 0.244; CLINC150 (151) 0.45 at 0.77, ECE 0.322; BANKING77
  (77) 0.70 at 0.84, ECE 0.146; SCOTUS (13) 0.56 at 0.59; CaseHOLD (5) 0.60 at 0.66. Jev's
  mean confidence exceeds its accuracy on SCOTUS and LEDGAR. Kev-4B's temperature (2.41) was
  fitted on Kev's own development data, and on Kev's suites it gives ECE 0.017 to 0.019
  (section above): the fit did not carry over to these tasks. Why it fails most on large
  label sets is not tested here.
- **BANKING77 is the one win for Kev-4B, and BANKING77 is one of Kev's training datasets**
  (`decision-v7`, held-out items from those datasets, includes it). It is not a zero-shot
  result. On CLINC150, which Kev did not train on, Jev leads by 12.1
  points and finds out-of-scope requests far better (recall 88.1 vs 64.9).
- **The two models disagree less than the F1 gap suggests** (inter-model κ 0.62 to 0.79 on
  LexGLUE): where one is right the other usually is too, and the gap comes from the cases
  only Jev gets right (e.g. LEDGAR 1,068 vs 336, CaseHOLD 618 vs 193).
- Single run, one checkpoint, one serving configuration (bf16 on L40S). Kev-4B's served
  accuracy on Kev's own suites matched its published fp32 numbers within 0.004, so the
  serving path is not a likely cause of the LexGLUE gap.

## A fine-tuned encoder on Kev's training data: ModernBERT-large

Question: does a small BERT-like model trained on the same data as Kev-4B match it on Kev's
suites? Kev-4B is a 4B decoder with a LoRA adapter and pointer head, trained on Kev's
`decision-v7` train partition. This trains a 396M encoder on exactly that partition.

- Model: `answerdotai/ModernBERT-large` (rev `45bb465`, 8,192-token context), as a
  cross-encoder: each option of a question becomes one (input, question + option) pair, a
  scalar head scores each pair, and a softmax over the question's pairs gives its answer.
  This handles Kev's per-question option sets (2 to 78 options, yes/no, graded levels),
  which a fixed label head cannot. Code: `encoder/crossenc.py` (framing, checked against
  Kev's own `api_request` on all 17,452 records: 0 mismatches), `encoder/modal_app.py`.
- Data: `decision-v7` train, 12,576 records / 15,576 questions (sha256 `7ed5254b…`, as in
  Kev's manifest), fetched by Kev's `load_split` from `jaredpalmer/kev-suites@a88f56d`.
- Training: 2 epochs (Kev's count), AdamW lr 2e-5, linear schedule with 6% warmup, batches
  of at most 128 pairs, bf16, one seed, H100 on Modal, 936 s. Checkpoint selected on
  `decision-v7` development accuracy (best 0.826 at step 2,400 of 2,484, still rising).
  Temperature 1.62 fitted on `decision-v7` calibration (NLL 0.463 → 0.429), as Kev fits its
  own. The run was interrupted at step ~600 and resumed from its step-600 checkpoint
  (learning-rate schedule continuous across the restart).
- Control: `MoritzLaurer/ModernBERT-large-zeroshot-v2.0` (rev `a51e07b`), the same backbone
  trained for NLI, scored zero-shot with the same pairs (entailment minus not-entailment
  logit), temperature fitted the same way. The NLI model expects a declarative hypothesis;
  the question-plus-option text is not one (it scores 0.375 on the MNLI items it was built
  for), so this is a floor for zero-shot NLI, not its best case.
- Scoring: logits for every record are computed once on Modal; `encoder/replay.py` serves
  them as a System One endpoint so Kev's own `kev.benchmark` scores them
  (`kev_suites/run_encoder.sh`). 3,908 / 3,908 records per model, 0 rejected.
- Cost: $2.15 Modal GPU for the bench, training (including the interrupted segment and
  three failed resumes before a fix), and both prediction runs.

Accuracy, 95% bootstrap over record groups, 1000 resamples, seed 0 (`analysis/kev-suites.md`):

| Split | n | Jev | Luna | Kev-4B | ModernBERT fine-tuned | ModernBERT NLI zero-shot |
|---|---:|---|---|---|---|---|
| transfer-v4 dev | 656 | 0.855 [0.826, 0.883] | 0.881 [0.854, 0.907] | 0.814 [0.779, 0.845] | 0.572 [0.533, 0.607] | 0.537 [0.499, 0.572] |
| transfer-v4 test | 656 | 0.877 [0.848, 0.901] | 0.898 [0.874, 0.920] | 0.838 [0.807, 0.867] | 0.604 [0.566, 0.642] | 0.575 [0.538, 0.610] |
| decision-v7 dev | 1264 | 0.845 [0.823, 0.867] | 0.862 [0.840, 0.882] | 0.871 [0.849, 0.893] | 0.801 [0.774, 0.825] | 0.627 [0.598, 0.657] |
| decision-v7 test | 1200 | 0.835 [0.813, 0.856] | 0.846 [0.821, 0.867] | 0.866 [0.846, 0.888] | 0.798 [0.773, 0.822] | 0.631 [0.602, 0.660] |

| Split | Kev-4B − ModernBERT ft [95% CI] | Jev − ModernBERT ft [95% CI] | ModernBERT ft ECE / Brier |
|---|---|---|---|
| transfer-v4 test | +0.235 [+0.195, +0.277] | +0.273 [+0.233, +0.313] | 0.094 / 0.522 |
| decision-v7 test | +0.068 [+0.045, +0.091] | +0.037 [+0.014, +0.061] | 0.060 / 0.296 |

Findings:

- **Trained on the same data, the encoder trails Kev-4B by 6.8 points on Kev's training
  sources and by 23.5 on the held-out ones.** Kev-4B loses 2.8 points going from trained to
  held-out sources (test 0.866 → 0.838); the encoder loses 19.4 (0.798 → 0.604), ending 2.9
  points above the untrained NLI control on held-out sources.
- **What does not transfer is rule application and knowledge.** On held-out test sources the
  encoder is near chance on the new policy and rule families (composed rules 0.53 to 0.59 on
  two options, n=32 each; deadline levels 0.325 on three, n=40; authorization 0.55, answering
  "true" 38 of 40 times), on MMLU (0.338, chance 0.25, n=80) and on PAWS (0.562, "true" 76
  of 80). It holds up where the held-out task resembles training (QNLI 0.825, SciQ 0.850,
  TweetEval-offensive 0.788, n=80 each). On the policy families it trained on, it scores
  0.775 to 1.000 (n=40 each): it learned those families, not how to apply a stated rule.
- **On trained sources the gap is smaller but real.** The encoder trails Kev-4B most on
  DBpedia (0.862 vs 1.000), BoolQ (0.762 vs 0.875), BANKING77 (0.712 vs 0.850) and MNLI
  (0.800 vs 0.925), n=80 each, and is ahead on Yelp yes/no (0.925 vs 0.912), Amazon (0.600
  vs 0.588) and the quantity-limit policy items (0.975 vs 0.900, n=40), all within one or
  two answers at these sample sizes except the last.
- **Calibration after the same kind of temperature fit is worse than Kev-4B's** (test ECE
  0.094 and 0.060 vs 0.017 and 0.019).
- Limits: one seed, one learning rate, 2 epochs with dev accuracy still rising at the end,
  and pairs truncated to 512 tokens (Kev's suites admit states of at most 384 Qwen tokens,
  so truncation should be rare, but it was not counted). A longer or tuned run could narrow
  the trained-source gap; the held-out gap is 3.5x the trained-source one, which a few
  points of tuning would not close.

## Fifth model: LLM2Jev, a prompted Qwen3.5-4B behind the System One API

[LLM2Jev](https://github.com/Yinsongxu/LLM2Jev) (Apache-2.0, commit `a4aafa8`) turns a stock
chat model into a System One server with no training. Every candidate of every question becomes
one yes/no chat prompt ("Is this candidate "X" the best answer?"); the server reads P(yes) from
the next-token logits of a zero-token SGLang prefill. Choice candidates are L1-normalized; a
noul with true/false criteria (our multi-label requests) is scored as two candidates and
normalized the same way. Its README reports 76.2% on the 231 public JevBench items with
Qwen3.5-4B. That base matters here: Kev-4B is Qwen3.5-4B-Base plus a trained LoRA and pointer
head, so LLM2Jev vs Kev-4B compares prompting an instruct model with training on Kev's data at
the same size and family.

- Serving: LLM2Jev's own `llm2jev-serve --backend sglang` (staged submission, its default) on
  `lmsysorg/sglang:v0.5.20-cu130` (the SGLang version its lockfile pins), `Qwen/Qwen3.5-4B` at
  revision `851bf6e`, bf16, served name `qwen3.5-4b`, H100 on Modal, at most two containers.
  Code: `llm2jev_bench/modal_app.py`. Runs 2026-09-28/29.
- Same requests as Jev: `jev-bench run --endpoint <modal url> --model qwen3.5-4b` (same
  instructions, label descriptions, 48,000-character truncation, 0.5 multi-label threshold);
  Kev's suites through `kev.benchmark --remote` (`kev_suites/run_llm2jev.sh`).
- Coverage: LexGLUE test 23,607 / 23,607, intents test 8,580 / 8,580, Kev's suites 3,908 /
  3,908 records (0 rejected). Every response reports `qwen3.5-4b`.
- Cost: $28.84 Modal GPU for everything below (Modal billing report, app `jev-test-llm2jev`),
  including the checks, the smoke run and idle scale-down time. LLM2Jev counted 3.11B prompt
  tokens on LexGLUE, most of them served from the prefix cache.
- Incidents, none of which lost or duplicated a result (each ledger has one successful record
  per id): (1) Modal disabled the workspace mid-run (HTTP 404, "workspace is disabled", from
  22:36 until re-enabled by 23:10 local); the runners stopped and resumed from their checkpoints. (2) SGLang 0.5.20's
  scheduler died three times at container start: it gives a request without
  `token_ids_logprob` a list placeholder and then calls `.tolist()` on it, and its own startup
  warmup `/generate` request shares a batch with the first scoring requests. Fixed with
  `--skip-server-warmup` (a 64-request burst on cold containers then returned 64 × HTTP 200);
  `--disable-overlap-schedule`, an earlier partial workaround, stayed on for every result. 52
  LexGLUE and 32 intent requests failed during these incidents and were re-sent on resume.

Checks before the full runs:

- **Serving matches LLM2Jev's published number.** JevBench (`fstandhartinger/jevbench@9ec6f15`,
  typesafe adapter, the 231 public items) through our endpoint: 177 / 231 = 76.6% (±5.5 at
  95%), against LLM2Jev's 76.2% (176 / 231). `results/llm2jev/jevbench/`. Latency there (P50
  0.55 s) includes the internet round trip to Modal and is not comparable to LLM2Jev's local
  48 ms.
- **Prefix reuse does not change answers.** Qwen3.5 is a hybrid (Gated DeltaNet) model, and
  LLM2Jev's speed comes from SGLang reusing each document's prefix across candidates. On 27 real
  requests (3 per task from the LexGLUE and intent smoke sets, 1,422 probabilities), the served
  config against one with no prefix cache and all candidates submitted at once: mean |Δp|
  0.0018, max 0.033, 1 of 399 decisions differs; 694k vs 2.09M prefilled tokens, 14.8 s vs 32.6 s
  serially. `llm2jev_bench/compare_configs.py`, `results/llm2jev/prefix-check.json`.
- **Resume**: a 350-document smoke run killed at 152 and relaunched finished with 350 unique
  ids and no duplicates.

### LexGLUE

Paired bootstrap, 1000 resamples, seed 0 (`analysis/jev-vs-llm2jev.json`,
`analysis/kev4b-vs-llm2jev.json`); ROC-AUC from `analysis/paired-auc-llm2jev.json` and
`analysis/paired-auc-kev4b-vs-llm2jev.json`.

| Task | LLM2Jev μ-F1 [95% CI] | Kev-4B | Jev | Jev − LLM2Jev Δ μ-F1 [95% CI] | Kev-4B − LLM2Jev Δ μ-F1 [95% CI] | LLM2Jev m-F1 | Only Kev / only LLM2Jev exact |
|---|---|---:|---:|---|---|---:|---:|
| ECtHR A | 53.8 [52.1, 55.7] | 63.8 | 73.0 | +19.2 [+17.6, +20.8] | +10.1 [+8.0, +12.0] | 49.6 | 258 / 62 |
| ECtHR B | 61.3 [59.9, 62.9] | 70.8 | 75.4 | +14.1 [+12.8, +15.4] | +9.4 [+7.7, +11.2] | 56.8 | 253 / 61 |
| SCOTUS | 71.6 [69.2, 73.9] | 59.3 | 72.6 | +0.9 [−0.6, +2.3] | −12.4 [−14.5, −10.1] | 63.4 | 54 / 227 |
| EUR-LEX | 37.1 [36.7, 37.4] | 37.2 | 39.1 | +2.0 [+1.8, +2.3] | +0.1 [−0.1, +0.4] | 33.5 | 0 / 0 |
| LEDGAR | 71.3 [70.4, 72.2] | 68.0 | 75.3 | +4.0 [+3.4, +4.7] | −3.3 [−4.0, −2.6] | 57.9 | 569 / 896 |
| UNFAIR-ToS | 74.3 [72.1, 76.4] | 69.9 | 76.4 | +2.1 [+0.5, +3.7] | −4.3 [−6.1, −2.4] | 49.8 | 112 / 188 |
| CaseHOLD | 65.9 [64.3, 67.5] | 65.5 | 77.3 | +11.4 [+9.9, +12.9] | −0.4 [−1.8, +1.1] | 65.9 | 380 / 394 |
| Arithmetic mean | 62.2 | 62.1 | 69.9 | | | 53.8 | |
| Harmonic mean | 59.1 | 59.4 | 66.3 | | | 51.5 | |

| Task | LLM2Jev ECE | LLM2Jev mean conf. / accuracy | Pred. / gold labels per doc (LLM2Jev, Kev-4B) | Macro ROC-AUC Jev − LLM2Jev [95% CI] | Kev-4B − LLM2Jev [95% CI] |
|---|---:|---|---|---|---|
| ECtHR A | 0.286 | | 2.53, 1.34 / 1.09 | +0.035 [+0.030, +0.041] | +0.008 [+0.002, +0.015] |
| ECtHR B | 0.275 | | 2.85, 1.65 / 1.44 | +0.029 [+0.023, +0.036] | +0.015 [+0.008, +0.022] |
| SCOTUS | 0.513 | 0.203 / 0.716 | | | |
| EUR-LEX | 0.195 | | 9.88, 11.60 / 5.08 | +0.031 [+0.028, +0.034] | +0.020 [+0.016, +0.023] |
| LEDGAR | 0.627 | 0.086 / 0.713 | | | |
| UNFAIR-ToS | 0.169 | | 0.41, 0.45 / 0.12 | +0.003 [+0.001, +0.005] | −0.003 [−0.006, −0.000] |
| CaseHOLD | 0.307 | 0.352 / 0.659 | | | |

### Intent detection

`analysis/intents-jev-vs-llm2jev.json`, `analysis/intents-kev4b-vs-llm2jev.json`:

| Benchmark | LLM2Jev [95% CI] | Kev-4B | Jev | Jev − LLM2Jev [95% CI] | Kev-4B − LLM2Jev [95% CI] | LLM2Jev ECE / mean conf. |
|---|---|---:|---:|---|---|---|
| BANKING77 accuracy | 67.3 [65.8, 69.0] | 84.2 | 80.6 | +13.3 [+11.8, +14.7] | +16.9 [+15.1, +18.4] | 0.577 / 0.096 |
| CLINC150 overall accuracy | 73.3 [72.2, 74.6] | 76.8 | 88.9 | +15.5 [+14.4, +16.6] | +3.4 [+2.2, +4.6] | 0.667 / 0.066 |
| CLINC150 in-scope accuracy | 75.8 [74.6, 77.1] | 79.4 | 89.0 | | | |
| CLINC150 out-of-scope recall / precision | 62.1 / 80.9 | 64.9 / 69.0 | 88.1 / 81.9 | | | |

LLM2Jev top-3 accuracy: BANKING77 84.2, CLINC150 88.8.

### Kev's suites

Accuracy, 95% bootstrap over record groups, 1000 resamples, seed 0 (`analysis/kev-suites.md`;
adding LLM2Jev left every earlier entry of `analysis/kev-suites.json` byte-identical):

| Split | n | LLM2Jev | Kev-4B | Jev | Jev − LLM2Jev [95% CI] | Kev-4B − LLM2Jev [95% CI] | LLM2Jev ECE / mean conf. |
|---|---:|---|---:|---:|---|---|---|
| transfer-v4 dev | 656 | 0.730 [0.691, 0.767] | 0.814 | 0.855 | +0.125 [+0.090, +0.161] | +0.084 [+0.049, +0.119] | 0.094 / – |
| transfer-v4 test | 656 | 0.765 [0.732, 0.799] | 0.838 | 0.877 | +0.111 [+0.077, +0.144] | +0.073 [+0.039, +0.110] | 0.117 / 0.649 |
| decision-v7 dev | 1264 | 0.773 [0.747, 0.799] | 0.871 | 0.845 | +0.072 [+0.049, +0.093] | +0.098 [+0.077, +0.122] | 0.153 / – |
| decision-v7 test | 1200 | 0.759 [0.736, 0.783] | 0.866 | 0.835 | +0.076 [+0.053, +0.101] | +0.107 [+0.083, +0.131] | 0.137 / 0.626 |

Findings:

- **Trained beats prompted at the same size on Kev's suites.** Kev-4B leads LLM2Jev by 7.3 to
  10.7 points on all four splits, intervals above zero, and on held-out sources (7.3 to 8.4) as
  well as on its own training sources (9.8 to 10.7). Against the ModernBERT cross-encoder
  trained on Kev's data, LLM2Jev is ahead on held-out sources (test 0.765 vs 0.604) and behind on
  the trained ones (0.759 vs 0.798).
- **The gap is in rule application.** On held-out test items LLM2Jev scores 0.500 on
  composed rules with an exception and 0.562 with a negation (two options, n=32 each; Kev-4B
  0.875 and 0.906) and 0.475 on deadline items (three options, n=40; Kev-4B 0.800). On the
  quantity-limit policy items it answers "held for review" for all 40 test items, whatever the
  quantity (0.300; Kev-4B 0.900), and 0.250 on the 24 dev items. It matches Kev-4B on the
  standard datasets (QNLI 0.888 vs 0.900, PAWS 0.825 vs 0.825, SciQ 1.000 vs 1.000, n=80 each).
- **On LexGLUE the mean ties Kev-4B (62.2 vs 62.1 μ-F1) with opposite task profiles.** LLM2Jev
  leads on SCOTUS (+12.4), UNFAIR-ToS (+4.3) and LEDGAR (+3.3) and trails on ECtHR A and B
  (−10.1, −9.4); EUR-LEX and CaseHOLD are ties. Kev-4B trained on states of at most 384 tokens,
  and LLM2Jev uses the instruct model's native context, so length is a candidate explanation
  for SCOTUS (613 of 1,400 documents truncated at 48,000 characters); this run does not test
  it. Jev leads LLM2Jev on the mean by 7.7 μ-F1 (69.9 vs 62.2) and on six of seven tasks, most
  on ECtHR A (+19.2) and CaseHOLD (+11.4); SCOTUS is a tie (+0.9 [−0.6, +2.3]). The UNFAIR-ToS
  lead (+2.1 [+0.5, +3.7]) does not survive the Holm correction (adjusted p 0.13). Jev also ranks
  multi-label candidates better on all four tasks (ROC-AUC +0.003 to +0.035).
- **ECtHR errors are over-prediction at the 0.5 cut-off.** LLM2Jev predicts 2.5 and 2.8
  articles per case where gold has 1.1 and 1.4 (precision 0.40 and 0.46 at recall 0.92). The
  test-set oracle threshold (0.55, diagnostic only) would lift ECtHR A to 58.0, still below
  Kev-4B's 63.8.
- **Choice probabilities are uninformative as confidences on large label sets.** Normalizing
  independent yes-probabilities spreads the mass across every plausible candidate: mean
  confidence 0.086 at 0.713 accuracy on LEDGAR (100 labels), 0.066 at 0.733 on CLINC150 (151),
  0.203 at 0.716 on SCOTUS (13), ECE 0.51 to 0.67. The ranking holds (top-3 accuracy 84 to 89%),
  so the argmax is usable and the probabilities are not. On Kev's suites (2 to 5 options for
  most questions) the same under-confidence is milder: mean confidence 0.63 to 0.65 at 0.76 to
  0.77 accuracy. No temperature or calibration fit was applied, as LLM2Jev ships none.
- **Exact 0.5 ties are rare.** A multi-label noul lands on exactly 0.5 when the model says yes
  (or no) to both the true and the false candidate with probability ~1; the strict `> 0.5` rule
  reads that as "does not apply". 2,599 of 532,856 label decisions (0.12% to 1.1% per task),
  264 of them gold-positive (`analysis/llm2jev-ties.json`).
- **Intents: LLM2Jev trails both models.** On CLINC150, which is not in Kev's training data,
  Jev leads by 15.5 and Kev-4B by 3.4, and LLM2Jev's out-of-scope recall is 62.1 vs Jev's 88.1.
  BANKING77 is in Kev-4B's training data, so its +16.9 there is not zero-shot.
- **The JevBench ranking does not carry over.** LLM2Jev's comparison table
  (`docs/jevbench.md`, kev 4B from JevBench's published v1.2 results) puts LLM2Jev (76.2%) above
  kev 4B (66.2%) on the 231 public items; on Kev's 3,908 records Kev-4B leads by 7 to 11 points,
  and on LexGLUE they tie. The 231-item accuracy has an interval of about ±5.5 points, and the
  kev 4B figure there is JevBench's measurement, not ours.
- Limits: one base model (the one LLM2Jev published), one prompt (LLM2Jev's default), one run;
  multi-label requests always carry true/false criteria, so LLM2Jev's single-candidate noul
  path (raw P(yes), no normalization) was not tested; bf16 serving numerics shift a few
  decisions (1 in 399 between cache configs).

## External cross-check: Decision Index v0.2.1 and Cloudflare's Clef

Cloudflare's [Clef post](https://blog.cloudflare.com/clef-decision-models/) (2026-10-01)
releases two System One-compatible decision models: Clef (frozen Qwen3.8-27B, a joint schema
head and rank-256 LoRA) and Clef-flash (Qwen3.5-9B), trained on "internal synthetic datasets"
with label-smoothed cross-entropy, a Brier loss and an RL objective. Its benchmark table is the
community [Decision Index](https://huggingface.co/spaces/multimodalart/jev-decision-index)
v0.2.1 suite, which includes our intent suite on the same test sets (BANKING77 3,080,
CLINC150+OOS 5,500), scored by macro-F1.

- Provenance (checked against `data/index-v0.2.1.json`, Space revision `cdbd1ca`, built
  2026-09-28): the post's Jev, DiffusionGemma Jev, Kev 9B and Laya columns equal the index
  values. The Clef columns come from Cloudflare's "internal run of the Decision Index 0.2.1
  suite" (model card); Clef is not among the index's 70 entrants. Clef-flash is scored with
  our requests in the next section; Clef (27B) is not run here.
- Our side: `analysis/decision_index_check.py` → `analysis/decision-index-check.json`, macro-F1
  from the ledgers in the intent section above, 1000-resample bootstrap, seed 0.

| Benchmark (macro-F1) | Jev ours [95% CI] | Jev index | Kev-4B ours [95% CI] | Kev-4B index | Kev 9B index | LLM2Jev ours | Clef (Cloudflare) | Clef-flash (Cloudflare) |
|---|---|---:|---|---:|---:|---:|---:|---:|
| BANKING77 | 79.8 [78.4, 80.9] | 79.7 | 83.8 [82.3, 84.8] | 82.2 | 84.8 | 67.5 | 94.2 | 90.9 |
| CLINC150+OOS | 89.1 [88.2, 89.8] | 89.3 | 79.4 [78.1, 80.1] | 79.4 | 79.0 | 73.8 | 97.4 | 66.8 |

Findings:

- **Our Jev intent numbers reproduce on an independent harness**: +0.10 and −0.13 points from
  the index, inside our intervals, from a separate harness and client. Kev-4B matches on
  CLINC150 (−0.01); on BANKING77 ours is 1.6 points higher, just outside our interval. The
  items are identical, so that gap is prompt wording or serving, not sampling; not tested.
- **Clef's intent scores would close the gap to fine-tuning reported above.** BANKING77 94.2
  macro-F1 sits beside fine-tuned BERT-large's 93.66 accuracy, CLINC150+OOS 97.4 beside BERT's
  96.7 in-scope accuracy (different metrics; a rough comparison only). Cloudflare does not list
  its training sources. Training on a benchmark's source lifts it: Kev-4B, trained on BANKING77,
  leads Jev there by 3.5 accuracy points and trails by 12.1 on CLINC150, and Kev 9B's model card
  lists `banking77` among its datasets. Whether Clef saw these sets is unknown, so its scores
  are not evidence of zero-shot intent skill until that is ruled out.
- **Clef-flash's CLINC150+OOS score (66.8) is 30.6 points below Clef's**, against a 3.3-point
  gap on BANKING77. Neither the post nor the card explains it; out-of-scope handling is a
  candidate, since that is where CLINC150 differs from BANKING77. Not tested without
  per-item outputs.
- **Across the card's 41 benchmarks, Clef beats Jev on 26 and trails on 15** (median +2.7
  points; Clef-flash 24 / 16 / 1 tie, median +1.1). The post's 10-row table shows two of the
  losses. The largest deficits are reasoning and knowledge: GPQA Diamond −30.3, BBH −19.2,
  MMLU-Pro −16.8.
- **The latency comparison with Jev is not like-for-like.** The post sets Clef's 209 ms median
  against Jev's 524 ms. The index labels Jev's figure "Hosted API, network round-trip from our
  lab ... Not comparable to the on-card single-process figures" (`methodology-v0.2.1.json`).
  The post gives no hardware or protocol for Clef's timing.
- **No calibration numbers.** Clef trains with a Brier loss, but neither the post nor the card
  reports ECE or Brier. Jev's ECE on these sets is 0.089 (BANKING77) and 0.027 (CLINC150).

### Clef-2 (2026-12-11): what the release claims

Our scores are in "Eighth model: Clef-2" below.

Checked 2026-12-18 against the Hugging Face repo `Cloudflare/clef-2` at revision `0fe0dd3`
(last modified 2026-12-11) and the Workers AI model page, before any run.

- Model (VERIFIED, `config.json` and the safetensors index): `Qwen4MoeForConditionalGeneration`,
  40 layers, 256 experts with 8 active, vision encoder kept, plus a 4-layer joint schema head
  (`joint_head.safetensors`, 218 MB). The card calls the backbone Qwen4-35B-A3B; the weights total
  56.8B BF16 parameters (113.6 GB) because a 3-gram embedding table (130 tensors across shards
  1 to 11, roughly 40 GB) sits on top. `load_release_model(..., offload_ngram_to_cpu=True)` keeps
  that table on the CPU. Apache-2.0. `config.json` names transformers 5.26.0.dev0; 5.26.0 is now
  on PyPI.
- Interface (VERIFIED, `joint_schema_model.py`): the same `systemone(model, processor, request)`
  function as Clef-flash, one record per call, same answer shapes. `max_length` again defaults to
  16,384 tokens and the state is cut silently past it, so serving needs the 65,536 override that
  `clef_bench/modal_app.py` uses for Clef-flash.
- Hosted (VERIFIED, Workers AI page): `@cf/cloudflare/clef-2` at `POST
  /client/v4/accounts/{id}/ai/run/@cf/cloudflare/clef-2`, System One body with `"model":
  "clef-2"`, at most 64 questions, a 65,536-token context, $0.24 per million input tokens, and no
  charge for output. No `/v1/systemone` path is documented, and the page does not say whether the
  hosted weights match the open release.
- Card benchmarks: Cloudflare's "internal benchmarking of the public Decision Index", with Clef,
  Baseten Bison 1 and LiquidAI D1.3 Ultra as the comparisons. Clef-flash, LexGLUE and calibration
  are absent. Across the 41 rows, Clef-2 beats Clef on 36 and trails on 5 (ToolRet −3.8, ACOS
  −2.8, RAGTruth −2.2, NLI4CT −0.5, BRIGHT −0.3), median +4.9 points. It is best of the four on
  25 rows. Counted in code from the card's table.
- **Intent scores rise again, and the training-data question is still open.** Card macro-F1 is
  BANKING77 96.0 (Clef 94.1) and CLINC150+OOS 99.0 (Clef 97.4). Our own Clef-flash run already
  reached 95.8 and 98.6 (next section, against Cloudflare's 90.93 and 66.77 for it), so the card's
  margin over Clef-flash on these two sets is small and comes from a different harness. The card
  has no training-data section and does not name either dataset as a training source. The
  pre-registered probe below read BANKING77 as weak evidence of exposure for Clef-flash, with
  near-ceiling accuracy leaving it open. Clef-2's intent scores are not evidence of zero-shot
  skill until the same probe runs on it. (It has since run: no evidence of exposure on either
  set; see the Eighth model section.)
- Serving check (2026-12-18, `clef_bench/modal_app_clef2.py`, one H200): weights load in 43 to
  51 s and take 104.4 GiB, with a 107.6 GiB peak on the 27 Clef-flash check payloads. The fla
  path against transformers' torch fallback: mean |Δp| 0.0021, max 0.072, 4 decision flips, all
  within 0.05 of the threshold (`results/clef-2/kernel-check.json`). That is 5x Clef-flash's
  mean |Δp|. Expert routing in the MoE layers is one candidate cause; not tested.
- Smoke (350 items, `data/smoke50`): 350 / 350 answered, killed at 169 and resumed with the same
  command without duplicates. Input tokens equal Clef-flash's on every item (same tokenizer), and
  summed forward time is 0.90x Clef-flash's on an H100. Modal cost so far, download, kernel check
  and smoke included: $3.02 (billing report, app `jev-test-clef-2`). Scores at n=50 per task
  are not reported.

## Sixth model: Clef-flash, Cloudflare's open-weight decision model

- Model: `Cloudflare/clef-flash` at revision `17f0b0a` (Qwen3.5-9B with a joint schema head,
  Apache-2.0, released 2026-10-01). Served by `clef_bench/modal_app.py` with the release's own
  `systemone` function (`joint_schema_model.py`), torch 2.11.0 and transformers 5.10.2 (the
  versions its model card was tested with) plus flash-linear-attention 0.5.2, bf16, one
  request per forward pass, on Modal H100s (at most four containers). Runs 2026-10-02.
- Context: `max_length` 65,536 tokens, the post's 64k. The release default (16,384) silently
  cuts the state to fit; 499 of 23,607 LexGLUE requests (longest 26,584 tokens) exceed it.
- Same requests as Jev: `clef_bench/run.sh` (`jev-bench run --endpoint <modal url> --model
  clef-flash`, same instructions, label descriptions, 48,000-character truncation, 0.5
  multi-label threshold); Kev's suites through `kev.benchmark --remote`
  (`kev_suites/run_clef.sh`). Analyses: `clef_bench/analyze.sh`.
- Coverage: LexGLUE 23,607 / 23,607, intents 8,580 / 8,580, Kev's suites 3,908 / 3,908 records
  (0 rejected). Every response reports `Cloudflare/clef-flash@17f0b0a`. 16 LexGLUE requests
  needed a second attempt; one (`unfair_tos/1479`) got no response within the 600 s client
  timeout and succeeded on retry with a 312 ms forward pass.
- Cost: $16.39 Modal GPU (billing report, app `jev-test-clef-flash`), including the download,
  the kernel check, the smoke run, the training-split probe and idle scale-down. LexGLUE took
  2.13 GPU-hours of forward passes (113.9M input tokens, median 230 ms per request,
  CUDA-synchronized server time excluding HTTP; `timing.forward_ms` in each response).

Checks before the full runs:

- **Kernel path does not change answers.** flash-linear-attention against transformers' torch
  fallback on 27 requests (3 per task from the smoke sets): 0 of 399 decisions differ, mean
  |Δp| 0.0004, max 0.018 (`results/clef-flash/kernel-check.json`). The fla path is 2.0 to 2.7x
  faster per request once warm; the first request at each new input shape costs about 10 s of
  Triton autotuning.
- **Resume**: a 350-document smoke run killed at 118 and relaunched finished with 350 unique
  ids and no duplicates.
- Cloudflare's own Clef-flash figures (intent macro-F1 90.93 and 66.77) come from an internal
  run whose requests are not published, and the index's repository does not include its
  intent adapters, so there is no published number to reproduce exactly.

### LexGLUE

Paired bootstrap, 1000 resamples, seed 0 (`analysis/jev-vs-clef-flash.json`,
`analysis/kev4b-vs-clef-flash.json`); ROC-AUC from `analysis/paired-auc-clef-flash.json`.

| Task | Clef-flash μ-F1 [95% CI] | Jev | Kev-4B | Jev − Clef-flash Δ μ-F1 [95% CI] | Kev-4B − Clef-flash Δ μ-F1 [95% CI] | Clef-flash m-F1 | Only Jev / only Clef-flash exact | McNemar p |
|---|---|---:|---:|---|---|---:|---:|---:|
| ECtHR A | 69.6 [67.3, 71.9] | 73.0 | 63.8 | +3.4 [+1.4, +5.2] | −5.8 [−7.8, −3.6] | 69.0 | 114 / 136 | 0.18 |
| ECtHR B | 75.4 [73.5, 77.1] | 75.4 | 70.8 | −0.0 [−1.8, +1.8] | −4.7 [−6.3, −3.0] | 70.9 | 99 / 224 | 3e-12 |
| SCOTUS | 70.6 [68.1, 73.0] | 72.6 | 59.3 | +2.0 [+0.3, +3.7] | −11.3 [−13.2, −9.4] | 62.1 | 92 / 64 | 0.03 |
| EUR-LEX | 39.2 [38.8, 39.7] | 39.1 | 37.2 | −0.2 [−0.5, +0.2] | −2.0 [−2.4, −1.7] | 37.9 | 0 / 0 | 1 |
| LEDGAR | 72.8 [71.9, 73.7] | 75.3 | 68.0 | +2.5 [+1.9, +3.1] | −4.8 [−5.5, −4.0] | 61.5 | 577 / 322 | 1e-17 |
| UNFAIR-ToS | 79.7 [77.7, 81.7] | 76.4 | 69.9 | −3.3 [−4.7, −1.9] | −9.8 [−11.8, −7.9] | 56.8 | 45 / 113 | 6e-8 |
| CaseHOLD | 70.8 [69.3, 72.2] | 77.3 | 65.5 | +6.5 [+5.3, +7.9] | −5.3 [−6.8, −3.8] | 70.8 | 400 / 165 | 2e-23 |
| Arithmetic mean | 68.3 | 69.9 | 62.1 | | | 61.3 | | |
| Harmonic mean | 65.0 | 66.3 | 59.4 | | | 58.8 | | |

| Task | Clef-flash ECE | Jev ECE | Clef-flash mean conf. / accuracy | Macro ROC-AUC Jev − Clef-flash [95% CI] |
|---|---:|---:|---|---|
| ECtHR A | 0.056 | 0.082 | | +0.008 [+0.005, +0.011] |
| ECtHR B | 0.034 | 0.096 | | +0.003 [−0.001, +0.007] |
| SCOTUS | 0.080 | 0.148 | 0.626 / 0.706 | |
| EUR-LEX | 0.084 | 0.099 | | +0.002 [−0.000, +0.004] |
| LEDGAR | 0.030 | 0.116 | 0.704 / 0.728 | |
| UNFAIR-ToS | 0.107 | 0.073 | | −0.001 [−0.003, +0.000] |
| CaseHOLD | 0.047 | 0.038 | 0.752 / 0.708 | |

### Intent detection

`analysis/intents-jev-vs-clef-flash.json`, `analysis/intents-kev4b-vs-clef-flash.json`,
`analysis/decision-index-check.json`:

| Benchmark | Clef-flash [95% CI] | Jev | Kev-4B | Jev − Clef-flash [95% CI] | Kev-4B − Clef-flash [95% CI] | Clef-flash ECE / mean conf. |
|---|---|---:|---:|---|---|---|
| BANKING77 accuracy | 95.8 [95.1, 96.5] | 80.6 | 84.2 | −15.2 [−16.5, −13.9] | −11.7 [−12.9, −10.4] | 0.028 / 0.932 |
| CLINC150 overall accuracy | 98.3 [97.9, 98.6] | 88.9 | 76.8 | −9.4 [−10.2, −8.6] | −21.5 [−22.6, −20.3] | 0.038 / 0.945 |
| CLINC150 in-scope accuracy | 98.9 | 89.0 | 79.4 | | | |
| CLINC150 out-of-scope recall / precision | 95.3 / 98.5 | 88.1 / 81.9 | 64.9 / 69.0 | | | |

Macro-F1, the Decision Index metric: BANKING77 95.8 [95.1, 96.4] against Cloudflare's reported
90.93 (+4.9); CLINC150+OOS 98.6 [98.2, 98.8] against 66.77 (+31.8).

### Kev's suites

Accuracy, 95% bootstrap over record groups, 1000 resamples, seed 0 (`analysis/kev-suites.md`;
adding Clef-flash left every earlier entry of `analysis/kev-suites.json` unchanged):

| Split | n | Clef-flash [95% CI] | Jev | Kev-4B | Jev − Clef-flash [95% CI] | Kev-4B − Clef-flash [95% CI] | Clef-flash ECE / Brier / wrong at ≥ 0.9 |
|---|---:|---|---:|---:|---|---|---|
| transfer-v4 dev | 656 | 0.838 [0.810, 0.867] | 0.855 | 0.814 | +0.017 [−0.014, +0.049] | −0.024 [−0.052, +0.003] | 0.056 / 0.244 / 0.046 |
| transfer-v4 test | 656 | 0.849 [0.822, 0.877] | 0.877 | 0.838 | +0.027 [0.000, +0.052] | −0.011 [−0.037, +0.015] | 0.049 / 0.221 / 0.043 |
| decision-v7 dev | 1264 | 0.885 [0.865, 0.906] | 0.845 | 0.871 | −0.040 [−0.060, −0.021] | −0.014 [−0.030, +0.001] | 0.021 / 0.169 / 0.025 |
| decision-v7 test | 1200 | 0.872 [0.850, 0.892] | 0.835 | 0.866 | −0.037 [−0.055, −0.018] | −0.006 [−0.022, +0.013] | 0.036 / 0.187 / 0.021 |

### Did Clef-flash train on BANKING77 and CLINC150? A pre-registered probe

Prediction and decision rule committed before any training-split request
(`clef_bench/PREREG-train-probe.md`, commit `4f723e1`): if Clef-flash trained on a dataset's
training split, its accuracy on 1,000 random training queries exceeds its test accuracy (by at
least 2 points on BANKING77); Jev is the control. `clef_bench/train_probe.py` sends the same
requests (`jev-bench run` refuses training-split data by design);
`analysis/clef-flash-train-probe.json`. 2,000 / 2,000 queries per model, none failed.
Intervals: 1000 bootstrap resamples over queries sorted by id; train (seed 1) and test (seed 0)
resampled independently, both models on the same draws, so the difference-in-differences is
paired by query and the test intervals equal those of the intent sections. (Until the
2026-11-05 audit the script resampled in ledger order, which is async completion order: the two
models' draws then matched the same query at only 78 of 1,000 BANKING77 training positions, so
the "paired" difference-in-differences was in effect unpaired; it gave [+1.0, +7.2] and test
intervals that differed from the intent sections.)

| Model, dataset | Train accuracy [95% CI] (n=1,000) | Test accuracy [95% CI] | Train − test [95% CI] |
|---|---|---|---|
| Clef-flash, BANKING77 | 96.0 [94.7, 97.2] | 95.8 [95.1, 96.5] | +0.2 [−1.3, +1.6] |
| Clef-flash, CLINC150 | 99.3 [98.8, 99.8] | 98.3 [97.9, 98.6] | +1.0 [+0.4, +1.7] |
| Jev, BANKING77 | 76.8 [73.9, 79.3] | 80.6 [79.3, 82.0] | −3.8 [−6.9, −0.9] |
| Jev, CLINC150 | 89.9 [88.1, 91.5] | 88.9 [88.0, 89.7] | +1.0 [−0.9, +2.9] |

Difference-in-differences (Clef-flash gap − Jev gap): BANKING77 +4.0 [+1.2, +6.9]; CLINC150
0.0 [−1.8, +1.9]. The reading below is unchanged by the pairing fix.

- **The prediction is refuted on the raw gap.** Clef-flash scores the same on BANKING77
  training and test queries (+0.2), not 2 or more points higher.
- **Under the pre-registered rule, BANKING77 reads as exposure indicated, weakly.** Jev's own
  gap excludes zero (training queries are harder for Jev by 3.8 points; the training split is
  not class-balanced like the test split), so the rule reads only the difference-in-differences,
  and it excludes zero. But Clef-flash sits at 96% accuracy, where a 3.8-point difficulty drop
  has less room to show, so the difference-in-differences overstates its relative advantage
  by an unknown amount. CLINC150: not indicated (Clef-flash's +1.0 gap equals Jev's). CLINC150
  fell in a cell the pre-registered rule does not define: Jev's gap covers zero, Clef-flash's
  excludes it, and the difference-in-differences covers zero. "Not indicated" there is a post-hoc
  reading (the DiD shows no relative advantage), not an outcome the rule specified.
- **The probe does not settle exposure either way.** Training on both splits, or on paraphrases
  of them, would leave no gap. What stands without it: zero-shot-protocol scores above
  published full-data fine-tuning (BANKING77 95.8 vs 93.66 accuracy), and correct answers on
  the annotation conventions that label names do not reveal: all 30 BANKING77 test queries
  filed under `get_physical_card` that Jev reads as `change_pin`, all 27
  `order_physical_card` queries Jev reads as `get_physical_card`, and on CLINC150 all 29
  `reminder_update` and 20 `change_user_name` queries that Jev confuses with their neighbours.

Findings:

- **On LexGLUE Clef-flash sits between Jev and Kev-4B**: 68.3 mean μ-F1 against Jev's 69.9 and
  Kev-4B's 62.1. It trails Jev on CaseHOLD (−6.5), ECtHR A (−3.4), LEDGAR (−2.5) and SCOTUS
  (−2.0), leads on UNFAIR-ToS (+3.3), and ties on ECtHR B and EUR-LEX, every interval clear of
  zero except the ties; the SCOTUS gap does not survive the Holm correction (adjusted p 0.29). It beats Kev-4B on all seven tasks by 2.0 to 11.3 points. Jev ranks
  ECtHR A labels slightly better (ROC-AUC +0.008); the other multi-label rankings tie.
- **It is better calibrated than Jev on five of seven LexGLUE tasks with no temperature fit**,
  most on LEDGAR (ECE 0.030 vs 0.116) and SCOTUS (0.080 vs 0.148), consistent with the Brier
  loss in its training. It is worse on UNFAIR-ToS (0.107 vs 0.073) and slightly worse on
  CaseHOLD (0.047 vs 0.038). Unlike LLM2Jev, its choice probabilities stay usable on 100-label
  LEDGAR (mean confidence 0.70 at 0.73 accuracy).
- **Intent scores are the highest of any model here, above published fine-tuned BERT, and
  above Cloudflare's own reported numbers** by 4.9 (BANKING77) and 31.8 (CLINC150+OOS)
  macro-F1. The probe above leaves open whether they are zero-shot; read them like Kev-4B's
  BANKING77 result, as possibly in-distribution.
- **On Kev's suites it ties Kev-4B on all four splits** (intervals cover zero). Against Jev it
  is behind on held-out sources by 1.7 and 2.7 points, neither clearly (the dev interval
  crosses zero, the test interval's lower end is 0.000), and ahead on Kev's training sources by
  3.7 to 4.0 (intervals clear of zero), the same direction as Kev-4B.
  The decision-v7 test lead comes mostly from sources Clef-flash may share with Kev's training
  data: BANKING77 0.938 vs 0.738 (n=80), AG News yes/no 0.938 vs 0.844 (n=160) and the
  return-window policy items 0.925 vs 0.600 (n=40). On held-out MMLU it scores 0.750 against
  Jev's 0.862 (n=80), in line with the model card's deficits on knowledge benchmarks.
- Limits: one serving configuration (bf16, fla kernels, H100, one request per forward pass), one
  run; our prompts (the same as Jev's), not Cloudflare's harness; `max_length` raised from the
  release default; the training-split probe is one sample of 1,000 per dataset with a
  ceiling-limited control comparison.

## Seventh model: elephant-1, Base Labs' open-weight decision model

- Model: `baselabs/elephant-1` at revision `c54a55c` (Qwen3.5-9B post-trained as a decision
  model, MIT, ungated, released with the Base Labs / Baseten report on mammoth-1 and
  elephant-1). Served by `elephant_bench/modal_app.py` with the model repo's own `setup.sh`
  (OneJev `qev` runtime @81ce62f plus the repo's `serve.patch`) on the card's
  `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel` image, bf16, one request per forward pass, on
  Modal H100s (at most four containers). Runs 2026-10-22.
- Same requests as Jev: `elephant_bench/run.sh` (`jev-bench run --endpoint <modal url> --model
  elephant-1`, same instructions, label descriptions, 48,000-character truncation, 0.5
  multi-label threshold); Kev's suites through `kev.benchmark --remote`
  (`kev_suites/run_elephant.sh`). Analyses: `elephant_bench/analyze.sh`.
- Coverage: LexGLUE 23,607 / 23,607, intents 8,580 / 8,580, Kev's suites 4 splits (all
  exited 0). Every response reports `baselabs/elephant-1@c54a55c`.
- Context limit: the card says requests over 16,384 tokens are refused, not truncated. In a
  50-request probe (20 spread across lengths, the 30 longest), 0 were refused, including
  inputs up to 24,091 tokens, so the limit is not a cap on total request tokens. The full run
  had 0 failures, so nothing was refused or dropped. We did not locate the limit's definition.
- Cost: $18.13 Modal GPU (billing report, app `jev-test-elephant`) including the image
  build, download, probe, smoke run and idle scale-down. Estimate before launch was $15 to
  $45, calibrated from the 350-request smoke ($0.38 per million input tokens including cold
  start) and Clef-flash's $16.39.
- **Resume**: a 350-request smoke run killed at 100 and relaunched finished with 350 unique
  ids, 0 errors, no duplicates.
- **Kernel path not compared.** Unlike Clef-flash, no fla-versus-torch equivalence check was
  run; the release's pinned stack (flash-linear-attention 0.5.2) is used as shipped.
- No prediction or decision rule was registered for this model before the runs.

### LexGLUE

Paired bootstrap, 1000 resamples, seed 0 (`analysis/jev-vs-elephant.json`,
`analysis/kev4b-vs-elephant.json`, `analysis/paired-auc-elephant.json`). Differences are Jev
(or Kev-4B) minus elephant-1 in micro-F1 points.

| Task | elephant-1 μ-F1 | m-F1 | Jev − elephant-1 [95% CI] | Kev-4B − elephant-1 [95% CI] | ECE elephant-1 / Jev |
|---|---:|---:|---|---|---|
| ECtHR A | 72.9 | 69.0 | +0.0 [−1.4, +1.5] | −9.1 [−11.1, −7.1] | 0.096 / 0.082 |
| ECtHR B | 80.2 | 75.5 | −4.8 [−5.9, −3.7] | −9.4 [−11.0, −7.9] | 0.075 / 0.096 |
| SCOTUS | 71.6 | 63.8 | +0.9 [−0.7, +2.5] | −12.4 [−14.2, −10.4] | 0.098 / 0.148 |
| EUR-LEX | 40.8 | 36.1 | −1.7 [−2.0, −1.3] | −3.6 [−4.0, −3.2] | 0.092 / 0.099 |
| LEDGAR | 76.0 | 63.7 | −0.7 [−1.3, −0.1] | −8.0 [−8.8, −7.2] | 0.094 / 0.116 |
| UNFAIR-ToS | 73.2 | 49.7 | +3.2 [+1.8, +4.6] | −3.2 [−5.1, −1.3] | 0.051 / 0.073 |
| CaseHOLD | 85.4 | 85.4 | −8.1 [−9.4, −6.8] | −19.9 [−21.4, −18.3] | 0.015 / 0.038 |
| Mean of 7 | 71.5 | 63.3 | Jev 69.9 / 62.6 | Kev-4B 62.1 / 55.5 | |

The mean row is the unweighted per-task average, with no interval of its own.

### Intents (BANKING77 3,080, CLINC150+OOS 5,500)

`analysis/intents-jev-vs-elephant.json`, `analysis/intents-kev4b-vs-elephant.json`.

| Benchmark | elephant-1 macro-F1 | Jev | Kev-4B | Jev − elephant-1 μ-F1 [95% CI] | Kev-4B − elephant-1 μ-F1 [95% CI] | elephant-1 ECE |
|---|---:|---:|---:|---|---|---:|
| BANKING77 | 92.3 | 79.8 | 83.8 | −11.7 [−13.0, −10.4] | −8.2 [−9.4, −7.0] | 0.016 |
| CLINC150+OOS | 96.6 | 89.1 | 79.4 | −7.1 [−7.8, −6.4] | −19.2 [−20.3, −18.1] | 0.005 |

### Kev's suites (accuracy, n = 656 / 656 / 1264 / 1200)

| Split | elephant-1 [95% CI] | Jev − elephant-1 [95% CI] | Kev-4B − elephant-1 [95% CI] |
|---|---|---|---|
| transfer-v4 dev | 0.825 [0.796, 0.857] | +0.030 [0.002, 0.060] | −0.011 [−0.049, 0.025] |
| transfer-v4 test | 0.861 [0.832, 0.890] | +0.015 [−0.014, 0.040] | −0.023 [−0.051, 0.002] |
| decision-v7 dev | 0.853 [0.831, 0.875] | −0.008 [−0.024, 0.008] | +0.018 [−0.001, 0.038] |
| decision-v7 test | 0.842 [0.821, 0.862] | −0.008 [−0.026, 0.012] | +0.023 [0.003, 0.047] |

Adding elephant-1 left every earlier entry of `analysis/kev-suites.json` unchanged (checked by
comparing against `HEAD`).

Findings:

- **On LexGLUE elephant-1 averages above Jev**: 71.5 mean μ-F1 against Jev's 69.9, and above
  Kev-4B on all seven tasks by 3.2 to 19.9 points (every interval clear of zero). Per task it
  is ahead of Jev on CaseHOLD (+8.1), ECtHR B (+4.8), EUR-LEX (+1.7) and LEDGAR (+0.7), behind
  on UNFAIR-ToS (−3.2), and tied on ECtHR A and SCOTUS (intervals cover zero). The LEDGAR lead
  does not survive the Holm correction (adjusted p 0.22). The mean has no
  interval, so "above Jev" is a point estimate of 1.6 points supported by the per-task
  intervals, not a tested difference.
- **Macro-F1 orders the tasks differently** (elephant-1 − Jev, macro-F1 points): ahead on ECtHR
  B (+2.9 [+0.2, +5.6]) and CaseHOLD (+8.1 [+6.8, +9.4]), behind on ECtHR A (−2.3 [−4.7, −0.0],
  upper end −0.02), EUR-LEX (−0.9 [−1.5, −0.4]) and UNFAIR-ToS (−4.7 [−7.0, −2.2]), and tied on
  SCOTUS and LEDGAR. UNFAIR-ToS is the one task where Jev leads on both averages. (The first
  version of this bullet paired elephant-1 − Jev point estimates with Jev − elephant-1
  intervals.)
- **Multi-label ranking is slightly better than Jev's** on the four multi-label tasks by ROC-AUC
  (ECtHR A +0.005 and EUR-LEX +0.013 with clear intervals; ECtHR B +0.004 and UNFAIR-ToS +0.001
  with intervals that touch zero).
- **Intent scores are far above Jev and Kev-4B; against published fine-tuned BERT, below on
  BANKING77 and level on CLINC150**: BANKING77 accuracy 92.4 against BERT-large's 93.66; CLINC150
  in-scope accuracy 97.0 [96.5, 97.5] (n = 4,500, 1,000 resamples, seed 0) against BERT's 96.7
  in-scope, an interval that covers the published value. (An earlier version of this line
  compared elephant-1's all-query accuracy, 96.0, with BERT's in-scope figure and concluded
  "not above"; the metrics did not match.) The macro-F1 column in the table above is not the
  metric of the paired deltas, which are accuracy (= micro-F1 here). Both are below
  Clef-flash's (macro-F1 92.3 vs 95.8; 96.6 vs 98.6, unpaired point estimates). The
  card does not list its 9.5% "public decision data" sources, so we cannot say whether these
  sets were in training; read the scores like Clef-flash's, as possibly in-distribution. No
  training-split probe was run for this model.
- **On Kev's suites it is within 3 points of Jev and Kev-4B on all four splits** (intervals
  cover zero except Jev's transfer-v4 dev lead of 3.0 points and Kev-4B's decision-v7 test lead
  of 2.3 points; decision-v7 is Kev-4B's training sources).
- Limits: one serving configuration, one run; our prompts, not Base Labs' harness (the card's
  Decision Index 62.65 comes from that harness and is not reproduced here); the card's 16,384
  limit was not triggered; no kernel-equivalence check.

## Eighth model: Clef-2, Cloudflare's second-generation open-weight decision model

- Model: `Cloudflare/clef-2` at revision `0fe0dd3` (Qwen4-35B-A3B MoE plus a 3-gram embedding
  table and a joint schema head, 56.8B BF16 parameters, Apache-2.0, released 2026-12-11; what
  the release claims is in the Clef-2 subsection of the Decision Index section above). Served by
  `clef_bench/modal_app_clef2.py` with the release's own `systemone` function, torch 2.11.0,
  transformers 5.26.0 and flash-linear-attention 0.5.2, the 65,536-token override, one request
  per forward pass, on Modal H200s (at most four containers). Runs 2026-12-19.
- Same requests as Jev and Clef-flash: `CLEF_MODEL=clef-2 clef_bench/run.sh` (same
  instructions, label descriptions, 48,000-character truncation, 0.5 multi-label threshold);
  Kev's suites through `kev.benchmark --remote` (`kev_suites/run_clef.sh`); all stages chained
  in `clef_bench/run_all_clef2.sh`. Analyses: `clef_bench/analyze_clef2.sh`.
- Coverage: LexGLUE 23,607 / 23,607, intents 8,580 / 8,580, training-split probe 2,000 / 2,000,
  Kev's suites 4 splits (all exited 0). 0 failed requests; every response reports
  `Cloudflare/clef-2@0fe0dd3`. Longest request 26,584 tokens, inside the override.
- Cost: $28.23 Modal GPU (billing report, app `jev-test-clef-2`), of which $3.02 was the
  download, kernel check and smoke and $25.21 the full run, including cold starts and idle
  scale-down. 4.05 GPU-hours of summed forward time.
- **The launch estimate was low.** I quoted $15 to $25 (central $20) from the smoke's summed
  forward time, 0.90x Clef-flash's. Over the full set the ratio is 1.53x (median per request
  1.49x), and the full run cost $25.21. The smoke's sum was pulled down by a few Clef-flash
  requests that paid Triton autotuning in its own smoke run; the smoke's per-request median
  (1.36x) was the better predictor. Use medians for the next estimate.
- Kernel check and resume: in the Clef-2 subsection above (fla against torch: mean |Δp|
  0.0021, 4 near-threshold flips in 27 requests; smoke killed at 169 and resumed, no
  duplicates).
- No prediction for Clef-2 was committed before these runs. The training-split probe reuses
  Clef-flash's pre-registered rule (`clef_bench/PREREG-train-probe.md`) unchanged.
- Clef-2's paired comparisons are not in the Holm correction of `analysis/multiplicity.json`;
  read single-test intervals near zero (Kev-4B − Clef-2 on UNFAIR-ToS, Clef-flash − Clef-2 on
  BANKING77) with that in mind.

### LexGLUE

Paired bootstrap, 1000 resamples, seed 0 (`analysis/jev-vs-clef-2.json`,
`analysis/kev4b-vs-clef-2.json`, `analysis/clef-flash-vs-clef-2.json`); ROC-AUC from
`analysis/paired-auc-clef-2.json`. Deltas are the other model minus Clef-2, so a negative
delta means Clef-2 is ahead.

| Task | Clef-2 μ-F1 [95% CI] | Jev | Kev-4B | Clef-flash | Jev − Clef-2 [95% CI] | Kev-4B − Clef-2 [95% CI] | Clef-flash − Clef-2 [95% CI] | Clef-2 m-F1 | Only Clef-flash / only Clef-2 exact | McNemar p |
|---|---|---:|---:|---:|---|---|---|---:|---:|---:|
| ECtHR A | 73.1 [71.0, 75.1] | 73.0 | 63.8 | 69.6 | −0.1 [−1.6, +1.4] | −9.3 [−11.3, −7.2] | −3.5 [−5.5, −1.5] | 68.8 | 138 / 143 | 0.81 |
| ECtHR B | 80.3 [78.9, 81.7] | 75.4 | 70.8 | 75.4 | −4.9 [−6.2, −3.7] | −9.5 [−11.2, −7.7] | −4.9 [−6.7, −3.1] | 74.9 | 139 / 143 | 0.86 |
| SCOTUS | 71.9 [69.6, 74.1] | 72.6 | 59.3 | 70.6 | +0.7 [−0.9, +2.1] | −12.6 [−14.6, −10.5] | −1.3 [−2.9, +0.2] | 65.4 | 61 / 79 | 0.15 |
| EUR-LEX | 41.0 [40.6, 41.5] | 39.1 | 37.2 | 39.2 | −1.9 [−2.4, −1.5] | −3.8 [−4.3, −3.4] | −1.8 [−2.1, −1.5] | 38.7 | 0 / 16 | 3e-5 |
| LEDGAR | 76.5 [75.6, 77.3] | 75.3 | 68.0 | 72.8 | −1.2 [−1.7, −0.6] | −8.5 [−9.2, −7.7] | −3.7 [−4.3, −3.1] | 65.4 | 277 / 647 | 8e-35 |
| UNFAIR-ToS | 72.0 [69.8, 74.1] | 76.4 | 69.9 | 79.7 | +4.5 [+3.1, +5.9] | −2.0 [−4.1, −0.1] | +7.8 [+6.3, +9.2] | 48.6 | 147 / 24 | 9e-23 |
| CaseHOLD | 77.4 [76.2, 78.9] | 77.3 | 65.5 | 70.8 | −0.1 [−1.4, +1.0] | −11.9 [−13.4, −10.4] | −6.7 [−8.0, −5.3] | 77.4 | 193 / 433 | 4e-22 |
| Arithmetic mean | 70.3 | 69.9 | 62.1 | 68.3 | | | | 62.7 | | |
| Harmonic mean | 67.1 | 66.3 | 59.4 | 65.0 | | | | 59.4 | | |

| Task | Clef-2 ECE | Clef-flash ECE | Jev ECE | Clef-2 mean conf. / accuracy | Macro ROC-AUC Jev − Clef-2 [95% CI] |
|---|---:|---:|---:|---|---|
| ECtHR A | 0.068 | 0.056 | 0.082 |  | −0.004 [−0.006, −0.002] |
| ECtHR B | 0.052 | 0.034 | 0.096 |  | −0.009 [−0.013, −0.005] |
| SCOTUS | 0.054 | 0.080 | 0.148 | 0.772 / 0.719 |  |
| EUR-LEX | 0.044 | 0.084 | 0.099 |  | −0.012 [−0.015, −0.010] |
| LEDGAR | 0.040 | 0.030 | 0.116 | 0.804 / 0.765 |  |
| UNFAIR-ToS | 0.101 | 0.107 | 0.073 |  | +0.000 [−0.002, +0.005] |
| CaseHOLD | 0.071 | 0.047 | 0.038 | 0.846 / 0.774 |  |

- **Clef-2 averages 70.3 μ-F1, 0.4 above Jev (69.9) and 2.0 above Clef-flash (68.3)** as point
  estimates; no interval was computed for the mean. Paired by task against Jev it is ahead on
  ECtHR B (+4.9), EUR-LEX (+1.9) and LEDGAR (+1.2), behind on UNFAIR-ToS (−4.5), and level on
  ECtHR A, SCOTUS and CaseHOLD (intervals cover zero). It beats Kev-4B on all seven tasks.
- **Against Clef-flash it gains on five tasks and loses one.** CaseHOLD +6.7, ECtHR B +4.9,
  LEDGAR +3.7, ECtHR A +3.5, EUR-LEX +1.8; SCOTUS +1.3 covers zero. UNFAIR-ToS drops 7.8 points
  (79.7 to 72.0; 147 documents only Clef-flash gets exactly right against 24 for Clef-2), and
  its macro-F1 there is 48.6 against Clef-flash's 56.8. Not explained; not tested.
- **CaseHOLD closes Clef-flash's largest gap to Jev** (−6.5 for Clef-flash, −0.1 for Clef-2).
- **Ranking quality is slightly above Jev on the multi-label tasks** (macro ROC-AUC, Jev −
  Clef-2 between −0.004 and −0.012 on ECtHR A, ECtHR B and EUR-LEX; UNFAIR-ToS level). ECE is
  0.040 to 0.101, below Jev's on five of seven tasks, above it on UNFAIR-ToS and CaseHOLD.

### Intent detection

`analysis/intents-jev-vs-clef-2.json`, `analysis/intents-kev4b-vs-clef-2.json`,
`analysis/intents-clef-flash-vs-clef-2.json`, `analysis/decision-index-check.json`:

| Benchmark | Clef-2 [95% CI] | Jev | Kev-4B | Clef-flash | Jev − Clef-2 [95% CI] | Clef-flash − Clef-2 [95% CI] | Clef-2 ECE / mean conf. |
|---|---|---:|---:|---:|---|---|---|
| BANKING77 accuracy | 96.4 [95.8, 97.1] | 80.6 | 84.2 | 95.8 | −15.8 [−17.1, −14.5] | −0.6 [−1.2, −0.0] | 0.015 / 0.956 |
| CLINC150 overall accuracy | 99.1 [98.8, 99.3] | 88.9 | 76.8 | 98.3 | −10.2 [−11.0, −9.4] | −0.8 [−1.1, −0.5] | 0.010 / 0.981 |
| CLINC150 in-scope accuracy | 99.2 [98.9, 99.5] | | | 98.9 | | | |
| CLINC150 out-of-scope recall / precision | 98.4 / 99.0 | | | 95.3 / 98.5 | | | |

Macro-F1, the Decision Index metric: BANKING77 96.4 [95.8, 97.1] against the card's 96.0
(+0.4); CLINC150+OOS 99.1 [98.9, 99.4] against 99.0 (+0.1). Unlike Clef-flash, where our
requests scored 4.9 and 31.8 points above Cloudflare's reported figures, Clef-2's card numbers
reproduce with our requests to within our intervals.

- **Clef-2 is slightly ahead of Clef-flash on both sets**: CLINC150 +0.8 [+0.5, +1.1] (57 vs 13
  queries only one model gets right, McNemar p 1e-7), most from out-of-scope recall (98.4 vs
  95.3); BANKING77 +0.6 [+0.0, +1.2] at the edge of the interval (55 vs 36, McNemar p 0.059).
- **Calibration is the lowest-ECE of Jev, Clef-flash and Clef-2 on these sets**: ECE 0.015
  (BANKING77) and 0.010 (CLINC150), against Clef-flash's 0.028 and 0.038 and Jev's 0.089 and
  0.027.

### Kev's suites (accuracy, n = 656 / 656 / 1264 / 1200)

Bootstrap over record groups, 1000 resamples, seed 0 (`analysis/kev-suites.md`; adding Clef-2
left every earlier entry of `analysis/kev-suites.json` unchanged):

| Split | Clef-2 [95% CI] | Jev | Kev-4B | Clef-flash | Jev − Clef-2 [95% CI] | Kev-4B − Clef-2 [95% CI] | Clef-flash − Clef-2 [95% CI] | Clef-2 ECE / Brier / wrong at ≥ 0.9 |
|---|---|---:|---:|---:|---|---|---|---|
| transfer-v4 dev | 0.873 [0.847, 0.899] | 0.855 | 0.814 | 0.838 | −0.018 [−0.046, +0.006] | −0.059 [−0.089, −0.033] | −0.035 [−0.062, −0.011] | 0.075 / 0.205 / 0.047 |
| transfer-v4 test | 0.889 [0.862, 0.913] | 0.877 | 0.838 | 0.849 | −0.012 [−0.036, +0.012] | −0.050 [−0.080, −0.021] | −0.040 [−0.062, −0.015] | 0.057 / 0.167 / 0.037 |
| decision-v7 dev | 0.880 [0.859, 0.900] | 0.845 | 0.871 | 0.885 | −0.035 [−0.055, −0.018] | −0.009 [−0.025, +0.006] | +0.006 [−0.008, +0.019] | 0.032 / 0.167 / 0.026 |
| decision-v7 test | 0.882 [0.860, 0.902] | 0.835 | 0.866 | 0.872 | −0.048 [−0.066, −0.028] | −0.017 [−0.031, +0.000] | −0.011 [−0.026, +0.004] | 0.020 / 0.163 / 0.012 |

- **Clef-2 has the highest System One accuracy on three of four splits** (point estimates);
  Clef-flash is 0.005 higher on decision-v7 dev, and Luna, through chat JSON, is higher on
  transfer-v4 (0.881 and 0.898). It leads Jev on
  decision-v7 by 3.5 and 4.8 points, and Kev-4B and Clef-flash on transfer-v4 by 3.5 to 5.9.
  It is level with Kev-4B on decision-v7, Kev-4B's training sources.

### Did Clef-2 train on BANKING77 and CLINC150? The same probe

`clef_bench/train_probe.py run clef-2`, `analysis/clef-2-train-probe.json`; same 1,000 + 1,000
training queries, same draws and Jev control as Clef-flash's probe below. 2,000 / 2,000
answered, none failed.

| Model, dataset | Train accuracy [95% CI] (n=1,000) | Test accuracy [95% CI] | Train − test [95% CI] |
|---|---|---|---|
| Clef-2, BANKING77 | 94.1 [92.5, 95.5] | 96.4 [95.8, 97.1] | −2.3 [−4.0, −0.8] |
| Clef-2, CLINC150 | 98.4 [97.7, 99.1] | 99.1 [98.8, 99.3] | −0.7 [−1.4, +0.1] |
| Jev, BANKING77 | 76.8 [73.9, 79.3] | 80.6 [79.3, 82.0] | −3.8 [−6.9, −0.9] |
| Jev, CLINC150 | 89.9 [88.1, 91.5] | 88.9 [88.0, 89.7] | +1.0 [−0.9, +2.9] |

Difference-in-differences (Clef-2 gap − Jev gap): BANKING77 +1.5 [−1.4, +4.4]; CLINC150
−1.7 [−3.5, +0.3].

- **No evidence of exposure on either set under the pre-registered rule.** BANKING77: Jev's gap
  excludes zero, so only the difference-in-differences is read, and it covers zero. CLINC150:
  Clef-2's own gap covers zero. Clef-2 scores lower on training queries than on test queries,
  like Jev on BANKING77, the opposite of what memorized training items would give.
- This does not show Clef-2 never saw the data: training on both splits, or with strong
  regularization, leaves no gap, and near-ceiling accuracy leaves little room for one.
- Limits: one serving configuration (BF16, fla kernels), one run; our prompts, not
  Cloudflare's harness; no Clef-2-specific prediction committed before the runs.

## OpenAI Decisions API (`gpt-6-luna`), smoke only

Superseded for scores by the full-test-split section that follows; kept for the protocol
description and the smoke-versus-full comparison.

- Endpoint: `POST https://api.openai.com/v1/decisions`, model `gpt-6-luna`, run 2026-11-01 as
  `--protocol decisions` (`src/jev_test/decisions.py`). Not the same model as the
  `openai/gpt-5.6-luna` chat row above. Same sample as `data/smoke50`: 50 per task, 7 LexGLUE
  tasks, 350 / 350 scored, 0 failed. One run, no seeds, so every number is provisional.
- Protocol: multi-label tasks use one `predicate` question per label, single-label tasks one
  `choice` question with the option text as description. Instructions, label descriptions,
  truncation (48,000 chars) and gold isolation match the System One protocol. The multi-label
  questions differ in one respect: System One `noul` questions carry a true and a false
  criterion sentence per label (`questions.py`), and our `predicate` questions send none
  (`decisions.py`). Any F1 or calibration gap on the four multi-label tasks includes this
  request difference as well as the model difference. Probabilities are returned, so
  ROC-AUC applies (unlike the chat row).
- Refusals: 3 of ~8,000 predicate answers (1 row of 350, a 44-character UNFAIR-ToS sentence)
  came back as `refusal`; repeated 3 times, identical. The docs read at the time did not define
  refusals (INFERRED; not re-checked since). A
  refused label is imputed as not applied with probability 0.0; a refused `choice` would be an
  error. First attempt stopped on this row (strict parser); the run was restarted.
- Cost and speed: 1,986,873 input tokens, 0 output tokens; $0.199 at the documented $0.10 per
  1M uncached input tokens (computed, no cost field in the response). Latency p50 0.30 s,
  p95 0.77 s, max 1.50 s at concurrency 8. Full-test projection: 23,607 / 350 x 1.99M tokens
  is about 134M input tokens, about $13.4, before cache discounts.

Micro-F1 / macro-F1 on the same 350 ids (Jev = `results/full-test`, Luna chat = `results/luna-full`
restricted to these ids; n = 50 per task, so the standard error of a micro-F1 near 70 is about
6 points):

| Task | Decisions gpt-6-luna | Jev | Luna chat (gpt-5.6) |
| --- | ---: | ---: | ---: |
| ecthr_a | 77.9 / 70.4 | 71.7 / 63.7 | 77.9 / 71.2 |
| ecthr_b | 80.7 / 68.1 | 72.6 / 61.3 | 82.6 / 68.9 |
| scotus | 72.0 / 60.8 | 66.0 / 50.9 | 70.0 / 54.5 |
| eurlex | 39.4 / 27.4 | 38.4 / 24.9 | 37.8 / 22.6 |
| ledgar | 80.0 / 65.1 | 70.0 / 52.5 | 78.0 / 59.5 |
| unfair_tos | 80.8 / 36.0 | 73.6 / 36.2 | 71.8 / 33.4 |
| case_hold | 62.0 / 59.3 | 66.0 / 63.0 | 68.0 / 66.4 |

Micro ROC-AUC over flattened labels, same ids (Decisions vs Jev): ECtHR A 0.979 vs 0.984,
ECtHR B 0.942 vs 0.948, EUR-LEX 0.882 vs 0.889, UNFAIR-ToS 0.982 vs 0.990.

- Reading: at n = 50 the F1 gaps to Jev (up to 10 points on LEDGAR) are about 1 to 2 standard
  errors and the gaps to chat Luna are inside noise, so no ranking claim is made. The AUC
  gaps favour Jev by 0.005 to 0.008 on all four tasks, no intervals computed.
- The full-test run followed (next section). Its numbers supersede this smoke.

## OpenAI Decisions API (`gpt-6-luna`), full test split

- Run 2026-11-01, `scripts/run_decisions.py` (wraps `--protocol decisions`, concurrency 6), one run,
  one seed. 23,607 examples: 23,605 scored, 2 failed (both LEDGAR `choice` refusals, ledgar/3100
  and ledgar/9064; excluded from LEDGAR's n = 9,998). Input 130.2M tokens, 0 output tokens,
  $13.02 at $0.10 per 1M (computed; projection was $13.4). Latency p50 0.25 s, p95 0.79 s, max
  5.4 s. Wall time about 20 min in two segments (see Resume).
- Resume: the first segment stopped at 11,507 records on the strict parser's refusal error. The
  parser was changed so a refused `choice` is recorded as failed and the run continues
  (error handling only; request bodies unchanged, enforced by the per-record `request_sha256`
  check). That edit changes the protocol hash, so `results/decisions-full/manifest.json`
  `protocol_sha256` was re-pinned by hand (old and new hashes are in its `repins` field), then
  `--resume` completed the other 12,101 requests. ledgar/3100 was retried once and refused again.
- Second resume 2026-11-05 with the fixed launcher: re-sent only the 2 failed requests; both
  refused again (ledgar/3100 for the third time, ledgar/9064 for the second) and the job closed as
  done. `metrics.csv` is byte-identical to the pre-resume copy; input tokens rose by 32. Peak RSS
  2.05 GiB (`/usr/bin/time -v`); a first attempt under an unmeasured 2 GiB cap was OOM-killed
  after 13 s with no ledger writes.
- Refusals (docs do not define them; repeated calls are identical): 179 refused predicate
  answers in 69 rows, of which 177 answers in 67 rows are UNFAIR-ToS (4.2% of its rows) and 2 are
  ECtHR A. Refused predicates are imputed as not applied (p = 0), so those rows stay in F1,
  ROC-AUC, ECE and Brier, whereas a System One failure would remove its row. Sensitivity on both
  tasks (`analysis/decisions_refusal_sensitivity.py` → `analysis/decisions-refusal-sensitivity.json`;
  Jev − Decisions, paired, 1,000 resamples, seed 0):

  | Task, treatment | n | Δ μ-F1 [95% CI] | Δ m-F1 [95% CI] | Δ macro ROC-AUC [95% CI] | Decisions ECE / Brier |
  |---|---:|---|---|---|---|
  | ECtHR A, p = 0 (as reported) | 1000 | −2.8 [−4.8, −0.9] | +0.9 [−3.1, +4.8] | +0.012 [+0.004, +0.025] | 0.026 / 0.0379 |
  | ECtHR A, rows dropped | 998 | −3.0 [−5.0, −1.0] | +0.9 [−3.1, +4.6] | +0.011 [+0.004, +0.023] | 0.026 / 0.0377 |
  | ECtHR A, p = 1 | 1000 | −3.0 [−4.9, −1.1] | +0.8 [−3.1, +4.7] | +0.011 [+0.003, +0.024] | 0.026 / 0.0377 |
  | UNFAIR-ToS, p = 0 (as reported) | 1607 | −6.3 [−8.1, −4.7] | −2.3 [−5.6, +1.0] | +0.009 [−0.000, +0.024] | 0.025 / 0.0197 |
  | UNFAIR-ToS, rows dropped | 1540 | −6.3 [−8.2, −4.7] | −2.1 [−5.4, +1.3] | +0.009 [−0.000, +0.022] | 0.025 / 0.0205 |
  | UNFAIR-ToS, p = 1 | 1607 | +0.2 [−2.2, +2.5] | +10.4 [+6.4, +14.0] | +0.022 [+0.012, +0.036] | 0.038 / 0.0335 |

  Dropping the refused rows changes nothing that the text relies on, on either task. The
  opposite bound (every refused label applied) erases Decisions' UNFAIR-ToS micro-F1 lead and
  reverses macro-F1, so that lead holds on the sentences Decisions answered and under "refusal
  means not applied", not under every reading of a refusal. ECtHR A (2 refused answers) is
  insensitive to all three. The first version of this check covered UNFAIR-ToS F1 only, reported
  Decisions − Jev with the bootstrap mean as the point estimate, and resampled in ledger order.

Micro-F1 with 95% bootstrap CI (1,000 resamples, seed 0) and paired comparison with Jev
(`analysis/jev-vs-decisions-luna.json`; Δ = Jev − Decisions, the sign convention of every other
model section here and of the HTML report; McNemar on exact match). Luna chat is
`results/luna-full`, shown unpaired here. Jev's LEDGAR column is over all 10,000 documents; the
paired Δ uses the 9,998 Decisions answered. (The first version of this table used Δ = Decisions −
Jev, so its signs were the reverse of the report's.)

| Task | n | Decisions μ-F1 [95% CI] | Decisions m-F1 | Jev μ-F1 | Luna chat μ-F1 | Jev − Decisions Δ μ-F1 [95% CI] | Δ m-F1 [95% CI] | McNemar p |
|---|---:|---|---:|---:|---:|---|---|---:|
| ECtHR A | 1000 | 75.8 [73.6, 78.2] | 70.4 | 73.0 | 78.9 | −2.8 [−4.8, −0.9] | +0.9 [−3.1, +4.8] | 7e-12 |
| ECtHR B | 1000 | 80.9 [79.4, 82.2] | 76.6 | 75.4 | 78.8 | −5.5 [−6.7, −4.4] | −4.0 [−6.7, −1.5] | 1e-20 |
| SCOTUS | 1400 | 68.1 [65.6, 70.6] | 60.4 | 72.6 | 68.3 | +4.4 [+2.5, +6.2] | +1.7 [−1.4, +4.8] | 3e-6 |
| EUR-LEX | 5000 | 38.6 [38.3, 38.9] | 37.8 | 39.1 | 42.9 | +0.4 [+0.2, +0.7] | −0.8 [−1.4, −0.3] | n/a (0 exact) |
| LEDGAR | 9998 | 73.8 [72.9, 74.6] | 61.2 | 75.3 | 74.6 | +1.6 [+1.0, +2.1] | +2.1 [+1.0, +3.0] | 2e-7 |
| UNFAIR-ToS | 1607 | 82.7 [80.9, 84.6] | 56.7 | 76.4 | 78.8 | −6.3 [−8.1, −4.7] | −2.3 [−5.6, +1.0] | 2e-13 |
| CaseHOLD | 3600 | 73.5 [72.0, 74.9] | 73.5 | 77.3 | 76.8 | +3.8 [+2.6, +5.1] | +3.8 [+2.6, +5.1] | 2e-8 |

Mean of the seven unrounded per-task scores, as for every other model: Decisions 70.5 micro-F1 /
62.4 macro-F1 (70.495 / 62.376), against Jev 69.9 / 62.6 and chat Luna 71.3 / 63.9 (differences of
means have no interval of their own). `report.md` for this run withholds the aggregate because
LEDGAR is 9,998 / 10,000; counting the two refusals as wrong gives LEDGAR 73.76 (vs 73.77) and a
mean of 70.49, so the 70.5 shown in README and the HTML report does not depend on the exclusion.

Probability quality, Decisions vs Jev. Macro ROC-AUC with paired bootstrap of Jev − Decisions
(`analysis/paired-auc-decisions.json`, `analysis/paired_auc.py`, 1,000 resamples, seed 0; added
in the 2026-11-04 audit, the first version gave point estimates only): ECtHR A 0.962 vs 0.974,
+0.012 [+0.004, +0.025]; ECtHR B 0.944 vs 0.951, +0.008 [+0.001, +0.014]; EUR-LEX 0.879 vs 0.902,
+0.022 [+0.020, +0.026]; UNFAIR-ToS 0.983 vs 0.992, +0.009 [−0.000, +0.024]. Refused UNFAIR-ToS
labels are imputed as p = 0; dropping those rows leaves the AUC difference at +0.009 [−0.000,
+0.022] (sensitivity table above). ECE
(10 bins) is lower for Decisions on the four multi-label tasks (0.026 vs 0.082, 0.044 vs 0.096,
0.090 vs 0.099, 0.025 vs 0.073) and Brier is lower on three (EUR-LEX is higher, 0.0886 vs
0.0701). On the three single-label tasks Decisions has higher ECE (SCOTUS 0.191 vs 0.148, LEDGAR
0.168 vs 0.116; CaseHOLD 0.032 vs 0.038 is the exception) and higher Brier.

- Reading: against Jev, Decisions is ahead on ECtHR A, ECtHR B and UNFAIR-ToS micro-F1 (intervals
  exclude zero) and behind on SCOTUS, LEDGAR, CaseHOLD and EUR-LEX (the EUR-LEX gap is 0.4
  points). The ECtHR A lead does not survive the Holm correction (adjusted p 0.078). Macro-F1 intervals cover zero on ECtHR A, SCOTUS and UNFAIR-ToS. Ranking quality by
  macro ROC-AUC is below Jev's on ECtHR A, ECtHR B and EUR-LEX (intervals exclude zero); on
  UNFAIR-ToS the interval reaches zero. Decisions' probabilities have lower ECE than Jev's on the
  four multi-label tasks (ECE does not depend on the 0.5 cut-off). The smoke quoted micro
  ROC-AUC on 50 examples per task, so it is not a like-for-like check of these macro figures.
- Versus chat Luna (`gpt-5.6`, a different model and protocol), paired on the same examples
  (`analysis/lunachat-vs-decisions.json`; Δ = chat − Decisions, micro-F1, 95% bootstrap CI):
  ECtHR A +3.1 [+1.2, +4.8], ECtHR B −2.2 [−3.4, −0.9], SCOTUS +0.1 [−1.6, +1.9], EUR-LEX +4.3
  [+3.9, +4.8], LEDGAR +0.9 [+0.3, +1.5], UNFAIR-ToS −3.9 [−5.7, −2.2], CaseHOLD +3.3 [+1.9, +4.7].
  Chat Luna leads on four tasks, Decisions on two, SCOTUS is tied (the LEDGAR lead does not
  survive the Holm correction, adjusted p 0.099). Macro-F1 deltas disagree in
  sign with micro-F1 on UNFAIR-ToS (+4.3 [+1.5, +7.6]). Chat Luna has no probabilities, so the
  calibration comparison above is Jev only.
- The smoke's Decisions-over-Jev lead on LEDGAR (+10 at n = 50) did not hold; at n = 9,998
  Jev leads by 1.6. The smoke ordering is not predictive on LEDGAR or SCOTUS.
- Refusal sensitivity for both affected tasks is in `analysis/decisions-refusal-sensitivity.json`
  (`analysis/decisions_refusal_sensitivity.py`), which replaces the UNFAIR-ToS-only
  `decisions_unfair_sensitivity.py`.
- Limits: one run, one seed; Decisions is a different model from the Luna chat row; `gpt-6-luna`
  is the confirmed Decisions model (repo owner, 2026-11-05; all 23,610 ledger responses report
  `model: gpt-6-luna`, VERIFIED), and no other endpoint model was run, so there is no
  within-endpoint comparison; Jev numbers are from `results/full-test` (0.5 threshold, untuned,
  like Decisions); refusal imputation described above; multi-label requests omit the true/false
  criterion sentences System One models receive (see the smoke section); no prediction or
  decision rule was committed before the full run, unlike the Clef-flash probe, so these
  results are exploratory.

## Controls: redraw, context and prompt (2026-11-05)

Three confounds raised in the 2026-11-05 audit, tested with new runs on the same documents.
Predictions and decision rules were written before any full control run
(`analysis/PREREG-controls.md`; only 10-document cost smokes preceded it). The repo owner asked
for a single commit at the end, so the pre-registration is committed together with the results
and git cannot date it; the file's last modification is 2026-11-06 01:53:30 UTC and the first
control record in any ledger 01:53:42 UTC (`completed_at`), and it was not edited afterwards. Paired bootstrap of
μ-F1 differences, `jev_test.analysis.paired`, 1,000 resamples, seed 0, ids sorted
(`scripts/control_analyses.sh` → `analysis/control-*.json`). EUR-LEX rows use a 500-document
sample (seed 42, `scripts/prepare_control_subset.py`), the same ids in every arm.

Runs, all 2026-11-05, OpenRouter, 0 failures, one resolved model each:

| Arm | Run | Data | Requests | Cost |
|---|---|---|---:|---:|
| J1, Jev redraw | `results/jev-redraw` | `data/control-full` (ECtHR A/B, SCOTUS, UNFAIR-ToS, EUR-LEX 500) | 5,507 | $1.20 |
| JB, Jev at BERT's context | `results/jev-bertctx` | `data/control-bertctx` (ECtHR A/B, SCOTUS, EUR-LEX 500) | 3,900 | $0.75 |
| L1, Luna redraw (`chat`) | `results/luna-redraw` | `data/multilabel-control` (ECtHR A/B, UNFAIR-ToS, EUR-LEX 500) | 4,107 | $3.66 |
| LP, Luna with Jev's question (`chat-perlabel`) | `results/luna-perlabel` | `data/multilabel-control` | 4,107 | $5.17 |

Jev resolved `jev-1.13-20260917` (as in `results/full-test`), Luna `openai/gpt-5.6-luna`. The
Jev redraw was killed at 1,260 requests and resumed (1,260 checkpointed + 4,247 pending, 5,507
recorded calls, no duplicates); both Luna arms were stopped and resumed once to raise
concurrency. Pre-run estimates: $1.21, $0.81, $3.58, $5.16 (from 10-document smokes,
`results/*-smoke`, $0.11).

**BERT's context.** `bert/context_matched.py` cuts each document to the text the fine-tuned
BERT baseline reads, from upstream LexGLUE at `419a49d` (`experiments/*.py` defaults, no
overrides in `bert/lexglue_modal.py`, VERIFIED by reading the scripts): ECtHR, the first 64
fact paragraphs at 128 bert-base-uncased tokens each; SCOTUS, `re.split('\n{2,}')` into at most
64 segments of 128 tokens; EUR-LEX and LEDGAR, 512 tokens; UNFAIR-ToS, 128; CaseHOLD, 256 per
(context, holding) pair with `longest_first`. Kept characters (`analysis/bertctx-context.json`):
ECtHR 70.8% (835 of 1,000 documents shortened), SCOTUS 32.4% (1,399 of 1,400), EUR-LEX 18.8%
(3,253 of 5,000), LEDGAR 98.2%, UNFAIR-ToS 98.4%, CaseHOLD 98.5%; the last three were not run.
A rebuild reproduced every task file's SHA-256.

**Jev returns different probabilities for identical requests.** Of 37 smoke requests
byte-identical to `results/full-test`, 32 came back with different probabilities. Over the full
redraw, mean |Δp| per label is 0.002 to 0.006, the 99th percentile 0.03 to 0.05, the largest
0.16, and 1.1% to 4.7% of documents change their prediction (EUR-LEX 22%, 110 of 500, where a
document carries 100 labels).

Jev:

| Task | J1 − J0 (redraw) | JB − J1 (BERT's context) | JB − BERT | J0 − BERT (full test, above) |
|---|---|---|---|---|
| ECtHR A | +0.2 [−0.2, +0.7] | −0.8 [−1.5, −0.0] | +2.1 [−0.1, +4.3] | +2.7 [+0.5, +4.8] |
| ECtHR B | −0.2 [−0.6, +0.2] | −0.3 [−0.8, +0.3] | −3.6 [−5.4, −2.0] | −3.2 [−4.9, −1.4] |
| SCOTUS | +0.1 [−0.4, +0.6] | −0.9 [−1.8, −0.1] | +4.6 [+1.7, +7.4] | +5.4 [+2.5, +8.1] |
| EUR-LEX (500) | +0.0 [−0.2, +0.2] | +0.6 [+0.0, +1.1] | −31.8 [−33.8, −29.8] | −32.5 [−33.1, −31.9] (5,000) |
| UNFAIR-ToS | +0.1 [−0.4, +0.5] | not run | not run | −18.8 [−20.9, −16.7] |

Luna:

| Task | L1 − L0 (redraw) | LP − L1 (Jev's question) | Jev − L1 | Jev − LP |
|---|---|---|---|---|
| ECtHR A | +0.6 [−0.4, +1.8] | +0.1 [−1.1, +1.2] | −6.5 [−8.1, −5.0] | −6.6 [−8.1, −5.0] |
| ECtHR B | −0.5 [−1.4, +0.4] | +0.9 [−0.0, +1.7] | −2.9 [−4.0, −1.6] | −3.7 [−4.8, −2.6] |
| UNFAIR-ToS | +0.0 [−1.2, +1.1] | +0.6 [−0.8, +2.1] | −2.4 [−4.0, −0.8] | −3.0 [−4.4, −1.6] |
| EUR-LEX (500) | +0.2 [−0.5, +1.1] | −2.8 [−4.0, −1.6] | −3.5 [−5.0, −2.2] | −0.8 [−1.9, +0.4] |

Against the pre-registration:

- **P1 (redraw within ±1.0 μ-F1, intervals cover zero): held** for both models on every task
  (largest |Δ| 0.6). Label sets are not stable even so: Luna's two runs give identical sets on
  79% to 94% of ECtHR and UNFAIR-ToS documents and 25% of EUR-LEX ones. Macro-F1 moves more:
  Jev ECtHR B −0.9 [−2.3, −0.0] (upper end −0.003, so R1 applies there), Luna ECtHR B −3.0
  [−7.2, +1.3]. By R1, macro-F1 differences on ECtHR B under about 1 point (Jev) or 3 points
  (Luna) should not be read as model differences; the μ-F1 comparisons are not affected.
- **P2 (context lowers Jev's score): partly refuted.** SCOTUS −0.9 [−1.8, −0.1] has the
  predicted sign but is smaller than the predicted −1 to −5; ECtHR A −0.8 and ECtHR B −0.3 are in
  range; EUR-LEX goes the other way, +0.6 [+0.0, +1.1]: Jev does slightly better on EUR-LEX's
  first 512 tokens than on up to 48,000 characters.
- **R2: Jev's SCOTUS lead over BERT holds at BERT's context** (+4.6 [+1.7, +7.4]); its ECtHR A
  lead does not (+2.1 [−0.1, +4.3]), so by the rule that lead is attributed to context. (It also
  does not survive the Holm correction, below.) The macro-F1 lead on ECtHR A stays clear at
  BERT's context (+7.3 [+3.2, +11.4]).
- **P3 (Jev's question moves Luna by at most ±3 μ-F1, recall up and precision down): size held,
  mechanism only on EUR-LEX.** There Luna predicts 10.1 labels per document instead of 6.2
  (recall 0.48 → 0.60, precision 0.40 → 0.31); on ECtHR and UNFAIR-ToS the number of labels does
  not change (ECtHR A 1.44 → 1.44, ECtHR B 1.97 → 1.93, UNFAIR-ToS 0.32 → 0.32).
- **R3: Luna's EUR-LEX lead is attributed to the question wording.** Asked Jev's per-label
  questions, Luna loses 2.8 [−4.0, −1.6] on EUR-LEX and Jev − LP is −0.8 [−1.9, +0.4]. Luna's
  leads on ECtHR A (−6.6), ECtHR B (−3.7) and UNFAIR-ToS (−3.0) persist under Jev's question,
  so those are differences between the models, not between the prompts. Per-label questions
  raise Luna's ECtHR B macro-F1 (+4.2 [+1.5, +7.4]) but that is within Luna's own redraw
  spread on that task (−3.0 [−7.2, +1.3]).
- Limits: one redraw per model, so the redraw is a two-point spread, not a variance estimate;
  EUR-LEX is a 500-document sample; the context control is Jev only (Luna and the other models
  were not rerun at BERT's context); `chat-perlabel` asks all of a document's per-label
  questions in one call with one JSON object, where System One sends them as separate typed
  questions in one request.

## Audit 2026-11-04: reporting and method errors in the elephant-1 and Decisions commits

A review of the eight commits since 2026-10-21 (`3a9e91d`..`3b793ad`) against the earlier
sections found the following. Headline per-task numbers did not change; README's results table
is identical across all 14 versions for the models it already listed. The errors were in how
results were averaged, signed, compared and described.

| # | Where | Error | Fix |
|---|---|---|---|
| 1 | `report/build_report.py` since `67bad51` (visible at `5d11864`) | Means averaged per-task scores already rounded to one decimal, and the check allowed ±0.1 (`# RESULTS.md means are computed from unrounded scores`); the first seven models rounded to the same tenth either way, then elephant-1 (`5d11864`) showed 71.4 in the report (`-9.3` / `-1.5` mean diffs in `table-el`) and 71.5 in README/RESULTS (unrounded 71.456 vs 71.443). | Means from unrounded metrics; the check is now exact equality. |
| 2 | Report footer since `5d11864` (`COMMIT` hard-coded since `67bad51`) | `COMMIT` was updated by hand through `eeb55e2`, then left at `"563b9cf"` across `5d11864` and `3b793ad` (two model sections out of date). | Stamp is the last commit that changed `analysis/`. |
| 3 | RESULTS, Decisions section | Δ = Decisions − Jev, the reverse of every other section and of the report's "Jev − Decisions" column; the same numbers appeared with opposite signs. | Δ = Jev − Decisions (and chat − Decisions). |
| 4 | RESULTS, README, report | "Same instructions and label descriptions as Jev" for Decisions; the multi-label `predicate` requests omit the true/false criterion sentences System One `noul` questions send. | Stated as a request difference in each place. |
| 5 | RESULTS, report | "At the 0.5 threshold its calibration error is lower"; ECE does not depend on the cut-off. | Reworded. |
| 6 | RESULTS, Decisions | Multi-label ROC-AUC given as point estimates with "no intervals", while every other model has paired intervals from `analysis/paired_auc.py`; the smoke section quotes micro AUC and the full section macro AUC, then calls them "consistent". | Paired macro AUC with intervals (`analysis/paired-auc-decisions.json`): Jev ahead on ECtHR A, ECtHR B, EUR-LEX; UNFAIR-ToS interval reaches zero, so "below Jev on every multi-label task" was one task too strong. |
| 7 | Report, README | Decisions mean shown although its own `report.md` withholds the aggregate (LEDGAR 9,998 / 10,000). | Shown with the exclusion stated; counting the two refusals wrong gives 70.49, same at one decimal. |
| 8 | RESULTS, README, report (elephant-1) | CLINC150 all-query accuracy 96.0 compared with BERT's in-scope 96.7 to conclude "not above"; on the matching metric elephant-1 is 97.0 [96.5, 97.5], level. README called 92.3 / 96.6 macro-F1 "below published BERT accuracy". | Compared on in-scope accuracy; README quotes accuracy. |
| 9 | README | Decisions missing from the results table and summary; "Both beat fine-tuned BERT on CaseHOLD" read as Jev and Kev-4B (Kev-4B 65.5 < BERT 70.8). | Row and sentence added; subject named. |
| 10 | `src/jev_test/report.py` | Every `report.md` was titled "Jev on LexGLUE" with protocol "System One", including Luna (chat) and Decisions runs. | Title is the requested model; protocol from the manifest. |
| 11 | `scripts/run_decisions.py` | Heartbeat counted ledger lines (23,608 / 23,607 after one retry); `resume_cmd` doubled `--resume`; two deterministic refusals left the job FAILED with no way to complete. | Counts unique ids; explicit `resume_cmd`; refusal-only runs end as done with an incident line. |
| 12 | README, CI (2026-11-05) | README never documented Clef-flash or elephant-1 runs, the intent tasks, the HTML report build, or the chat/Decisions modules; run scripts hard-coded one Modal workspace URL. CI has failed on `main` since `3b793ad`: `analysis/decisions_unfair_sensitivity.py` (E501) and `src/jev_test/runner.py` (format), both from the Decisions commits; lint covered only 4 of 12 code directories. | README sections added; `CLEF_URL` / `ELEPHANT_URL` override the default URL; both files formatted (sensitivity output byte-identical); lint and format now cover all 12 directories. |

Not fixed, recorded here:

- No prediction or decision rule was committed before the elephant-1 or Decisions runs, unlike
  the Clef-flash probe (`4f723e1`). Their comparisons are exploratory.
- The Decisions protocol hash was re-pinned by hand mid-run (documented in the section above and
  in the manifest's `repins`); per-record request hashes confirm the request bodies did not change.
- "The docs do not define refusals" is a claim about OpenAI's documentation that was not
  re-checked in this audit (INFERRED). The earlier "only model the endpoint serves" claim was
  replaced: the repo owner confirmed `gpt-6-luna` as the Decisions model on 2026-11-05, and every
  ledger response reports it (VERIFIED).
- The protocol hash covers source bytes, so formatting-only edits change it. After formatting
  `runner.py`, no run directory matches the current hash (only `decisions-full` did, and it is
  complete); resuming any of them needs a new output directory or a recorded re-pin.

## Audit 2026-11-05: bootstrap order, rounding, protocol disclosure, and controls

A second review traced `RESULTS.md` and `report/findings.html` to their first commits (`e709a02`,
`67bad51`) and checked every quantitative claim against the ledgers. It confirmed that the scorer
reproduces upstream LexGLUE and that every 7-task mean matches the ledgers, and found the
following. Each is fixed in this commit; the new runs are in "Controls" above.

| # | Where | Error | Fix |
|---|---|---|---|
| 1 | `src/jev_test/analysis.py` | Single-source intervals resampled records in ledger order, which is async completion order, with one generator shared across tasks in file order. Intervals depended on line order, and two models never resampled the same documents. | Records sorted by id, a fresh generator per task (as `paired` already did). Shuffling a ledger now leaves the output byte-identical (`tests/test_analysis.py`). Every single-source interval was regenerated (`scripts/regenerate_analysis.sh`); point estimates match the old files to 1e-12, paired results and all seven paired ROC-AUC files are unchanged (byte-identical), and interval ends move by at most 0.3 points (2.0 on the 50-per-task smoke comparison). Macro-F1 intervals are now computed. |
| 2 | `clef_bench/train_probe.py` | Same ordering bug. The difference-in-differences subtracted two models' draws position by position, which matched the same query at only 78 of 1,000 BANKING77 training positions, so the "paired" DiD was in effect unpaired. Test draws used seed 1, not the intent sections' seed 0. | Sorted by id, with draws shared across models (train seed 1, test seed 0). Test intervals now equal the intent sections'. BANKING77 DiD +4.0 [+1.2, +6.9] (was [+1.0, +7.2]), same reading. |
| 3 | RESULTS opening table | 300-resample intervals from an uncommitted run, including macro-F1 intervals no script produced. | Regenerated from `analysis/full-test.json` (1,000 resamples). |
| 4 | RESULTS, `report.py`, `kev_suites/summarize.py`, `build_report.py` | Values rounded twice (`.2f` in `report.md`, then to one decimal by hand) or by binary float (`f"{0.8425:.3f}"` → 0.843 vs `round(84.25, 1)` → 84.2), so the same number showed differently in RESULTS and the report. | One rule everywhere (`jev_test.fmt`): round once, half to even, from the shortest decimal form. Changed cells: Jev ECtHR A m-F1 71.4 → 71.3 (four places); Kev-4B ECtHR A m-F1 60.5 → 60.4 and SCOTUS 57.7 → 57.6; Luna LEDGAR μ-F1 74.7 → 74.6 (0.7465 exactly); elephant-1 LEDGAR 76.1 → 76.0 and Jev − elephant-1 EUR-LEX lower end −2.1 → −2.0; elephant-1 `decision-v7 test` 0.843 → 0.842 and −0.007 → −0.008; Kev-suite per-source accuracies on n = 80 that land on exact halves (for example MMLU 0.863 → 0.862). In the report data only Luna LEDGAR changed. Also a transcription error: Jev CLINC150+OOS macro-F1 interval [88.3, 89.8] in the Decision Index table, [88.2, 89.8] in its source file. |
| 5 | RESULTS text | elephant-1 macro-F1 bullet paired elephant − Jev points with Jev − elephant intervals; "13 to 29 points" behind BERT omitted Jev's EUR-LEX −32.5; inter-model κ floor "0.38" was Luna's, Jev's is 0.32; "4 of 7" per-label-tuned wins counted ECtHR B by borrowing the per-task interval; "30.7" for 97.4 − 66.8. | Corrected in place (also README). |
| 6 | RESULTS, README, report | `chat` was described as asking "the same questions"; on multi-label tasks it sends one select-all question over bare options, not System One's per-label yes/no questions with criteria. | Disclosed in all three. Control run `chat-perlabel` added: the difference accounts for Luna's EUR-LEX lead, not its ECtHR or UNFAIR-ToS leads. |
| 7 | Decisions section | Refusal imputation checked on UNFAIR-ToS F1 only, reported as Decisions − Jev with the bootstrap mean as point estimate. | `analysis/decisions_refusal_sensitivity.py`: both tasks with refusals, three treatments (p = 0, rows dropped, p = 1), F1, ROC-AUC, ECE, Brier. Replaces `decisions_unfair_sensitivity.py`. |
| 8 | All comparisons | About 100 unadjusted intervals, several barely clear of zero, each read as a finding. | `analysis/multiplicity.py`: Holm across the 98 distinct full-test paired comparisons, on a normal approximation from each paired bootstrap (single-label McNemar agrees in all 50 cases). 87 intervals exclude zero; 79 survive. The 8 that do not are named where they are claimed: Jev − BERT ECtHR A, Jev − Luna LEDGAR and UNFAIR-ToS, Jev − Clef-flash SCOTUS, Jev − elephant-1 LEDGAR, Jev − LLM2Jev UNFAIR-ToS, Jev − Decisions ECtHR A, Luna − Decisions LEDGAR. Holm is checked against a brute-force implementation on 5,000 random families. |
| 9 | Report | Tooltip called `transfer-v4 test` "Luna higher" where RESULTS says borderline; Clef-flash exposure worded four ways; ECtHR B "tie" in the report vs "win" in RESULTS. | Tooltips flag interval ends within 0.5 of zero as borderline; one exposure wording ("meets the pre-registered criterion; near-ceiling accuracy leaves it open"); RESULTS now says tie. |
| 10 | README table | Tuned Jev listed beside untuned models with no caveat; cost column mixes request spend, a computed Decisions figure, whole-session GPU billing and BERT training. | Footnotes ² and ³. |
| 11 | 2026-11-04 audit rows 1 and 2 | Dated the pre-rounded mean and hard-coded commit stamp to `5d11864`; both existed since `67bad51`. | Rows corrected above. |
| 12 | `clef_bench/PREREG-train-probe.md` | The rule does not define the cell CLINC150 fell into (Jev's gap covers zero, Clef-flash's excludes it, DiD covers zero). | Pre-registration left as written; the CLINC150 reading is marked post hoc. |
| 13 | Every model | One run each; intervals cover document sampling only. | Redraw controls for Jev and Luna (μ-F1 within ±0.6). Jev is not deterministic for identical requests. |
| 14 | Jev vs BERT | Jev reads about 12k tokens, BERT 512 or 64 × 128. | Jev rerun at exactly BERT's input: SCOTUS lead holds, ECtHR A lead does not. |

Also new: `scripts/regenerate_analysis.sh` rebuilds every ledger-derived file in `analysis/` (the
mapping from file to ledgers was previously only in commit messages and three `analyze.sh`
scripts); bootstrap F1 now uses `ResampleScorer`, which computes sklearn 1.9's F1 from counts
and equals `metrics.score` exactly (tested on all seven tasks; regenerated files byte-identical
to the sklearn path), cutting `analysis/full-test.json` from about 5 minutes to 54 s
(peak RSS 0.7 GB).

Not fixed, recorded here:

- Luna's chat requests send no `temperature`, `top_p` or `seed`; the redraw measures the
  resulting spread on four tasks but does not remove it.
- The context control covers Jev only. LEDGAR, UNFAIR-ToS and CaseHOLD were not rerun at BERT's
  context (98% of characters kept).
- Bootstrap intervals are not family-wise; the Holm column is a separate, approximate check.
- The Decisions and elephant-1 runs still have no pre-registration (see the 2026-11-04 audit).
