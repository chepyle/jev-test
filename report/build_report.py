"""Build report/findings.html from the committed analysis files.

    uv run python report/build_report.py

Every number in the page is read from analysis/*.json or the run ledgers under results/
(error examples and costs). The script asserts the headline means against the values
reported in RESULTS.md, so a drifted input fails loudly instead of shipping a wrong page.
"""

import collections
import json
import subprocess
from pathlib import Path

from jev_test.fmt import pct, rnd
from jev_test.tasks import TASK_NAMES, get_task

ROOT = Path(__file__).resolve().parent.parent
TASK_LABELS = {
    "ecthr_a": "ECtHR A",
    "ecthr_b": "ECtHR B",
    "scotus": "SCOTUS",
    "eurlex": "EUR-LEX",
    "ledgar": "LEDGAR",
    "unfair_tos": "UNFAIR-ToS",
    "case_hold": "CaseHOLD",
}
MULTILABEL = ("ecthr_a", "ecthr_b", "eurlex", "unfair_tos")
PUBLISHED = {  # read from the papers' tables, see RESULTS.md
    "banking77": {"bert_full": 93.66, "bert_10shot": 83.42, "bert_30shot": 90.03},
    "clinc150": {"bert_in_scope": 96.7, "bert_oos_recall": 59.2, "best_oos_recall": 66.0},
}
# The report states which commit its inputs come from: the last commit that changed analysis/.
COMMIT = subprocess.run(
    ["git", "log", "-1", "--format=%h", "--", "analysis"],
    cwd=ROOT,
    capture_output=True,
    text=True,
    check=True,
).stdout.strip()


def load(path: str) -> dict:
    return json.loads((ROOT / path).read_text())


def ledger(path: str) -> dict[str, dict]:
    last = {}
    for line in (ROOT / path).open():
        record = json.loads(line)
        last[record["id"]] = record
    return last


def top_confusions(records: dict, task: str, count: int) -> tuple[int, list]:
    codes = get_task(task).descriptions
    pairs = collections.Counter()
    errors = 0
    for r in records.values():
        if r["task"] == task and r["status"] == "ok" and r["gold"] != r["prediction"]:
            errors += 1
            pairs[(codes[r["gold"][0]], codes[r["prediction"][0]])] += 1
    return errors, [[g, p, n] for (g, p), n in pairs.most_common(count)]


def build() -> dict:
    three = load("analysis/three-way.json")
    kev = load("analysis/jev-vs-kev4b.json")
    kev_auc = load("analysis/paired-auc-kev4b.json")["tasks"]
    l2j = load("analysis/jev-vs-llm2jev.json")
    l2j_kev = load("analysis/kev4b-vs-llm2jev.json")["paired"]["kev4b_vs_llm2jev"]
    cf = load("analysis/jev-vs-clef-flash.json")
    cf_kev = load("analysis/kev4b-vs-clef-flash.json")["paired"]["kev4b_vs_clef_flash"]
    cf_auc = load("analysis/paired-auc-clef-flash.json")["tasks"]
    el = load("analysis/jev-vs-elephant.json")
    el_kev = load("analysis/kev4b-vs-elephant.json")["paired"]["kev4b_vs_elephant"]
    el_auc = load("analysis/paired-auc-elephant.json")["tasks"]
    c2 = load("analysis/jev-vs-clef-2.json")
    c2_kev = load("analysis/kev4b-vs-clef-2.json")["paired"]["kev4b_vs_clef_2"]
    c2_cf = load("analysis/clef-flash-vs-clef-2.json")["paired"]["clef_flash_vs_clef_2"]
    c2_auc = load("analysis/paired-auc-clef-2.json")["tasks"]
    dec = load("analysis/jev-vs-decisions-luna.json")
    dec_chat = load("analysis/lunachat-vs-decisions.json")["paired"]["luna-chat_vs_decisions"]
    tuning = load("analysis/threshold-tuning.json")["tasks"]
    intents = load("analysis/intents-test.json")["sources"]["jev"]
    src = three["sources"]
    tasks = []
    for t in TASK_NAMES:
        row = {"task": t, "label": TASK_LABELS[t], "multilabel": t in MULTILABEL}
        for model in ("jev", "luna", "bert"):
            m = src[model][t]
            row[model] = {
                "micro": pct(m["metrics"]["micro_f1"]),
                "macro": pct(m["metrics"]["macro_f1"]),
                "ci": [pct(x) for x in m["ci95"]["micro_f1"]],
            }
        tuned = tuning[t]["test"]["per_label"] if t in tuning else None
        row["jev_tuned"] = (
            {"micro": pct(tuned["micro_f1"]), "macro": pct(tuned["macro_f1"])}
            if tuned
            else {"micro": row["jev"]["micro"], "macro": row["jev"]["macro"]}
        )
        vs_bert = three["paired"]["jev_vs_bert"][t]
        row["delta_bert"] = {
            "d": pct(vs_bert["delta_micro_f1"]),
            "ci": [pct(x) for x in vs_bert["delta_micro_f1_ci95"]],
            "p": vs_bert["mcnemar_exact_p"],
        }
        if t in tuning:
            d = tuning[t]["per_label_minus_baseline"]["micro_f1"]
            row["delta_bert_tuned"] = {"d": pct(d["delta"]), "ci": [pct(x) for x in d["ci95"]]}
        else:
            row["delta_bert_tuned"] = {"d": row["delta_bert"]["d"], "ci": row["delta_bert"]["ci"]}
        k = kev["sources"]["kev4b"][t]
        row["kev4b"] = {
            "micro": pct(k["metrics"]["micro_f1"]),
            "macro": pct(k["metrics"]["macro_f1"]),
            "ci": [pct(x) for x in k["ci95"]["micro_f1"]],
            "ece": rnd(k["metrics"]["ece"], 3),
        }
        row["jev"]["ece"] = rnd(src["jev"][t]["metrics"]["ece"], 3)
        vs_kev = kev["paired"]["jev_vs_kev4b"][t]
        row["delta_kev"] = {
            "d": pct(vs_kev["delta_micro_f1"]),
            "ci": [pct(x) for x in vs_kev["delta_micro_f1_ci95"]],
            "p": vs_kev["mcnemar_exact_p"],
            "only_jev": vs_kev["exact_correct_only_a"],
            "only_kev": vs_kev["exact_correct_only_b"],
        }
        if t in kev_auc:
            a = kev_auc[t]
            row["auc_kev"] = {
                "d": rnd(a["delta"], 3),
                "ci": [rnd(x, 3) for x in a["delta_ci95"]],
            }
        m = l2j["sources"]["llm2jev"][t]["metrics"]
        row["llm2jev"] = {
            "micro": pct(m["micro_f1"]),
            "macro": pct(m["macro_f1"]),
            "ci": [pct(x) for x in l2j["sources"]["llm2jev"][t]["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            **(
                {"conf": pct(m["mean_confidence"]), "acc": pct(m["accuracy"])}
                if "accuracy" in m
                else {}
            ),
        }
        for key, pair in (("jev", l2j["paired"]["jev_vs_llm2jev"][t]), ("kev", l2j_kev[t])):
            row[f"l2j_{key}"] = {
                "d": pct(pair["delta_micro_f1"]),
                "ci": [pct(x) for x in pair["delta_micro_f1_ci95"]],
            }
        m = cf["sources"]["clef_flash"][t]["metrics"]
        row["clef_flash"] = {
            "micro": pct(m["micro_f1"]),
            "macro": pct(m["macro_f1"]),
            "ci": [pct(x) for x in cf["sources"]["clef_flash"][t]["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            **(
                {"conf": pct(m["mean_confidence"]), "acc": pct(m["accuracy"])}
                if "accuracy" in m
                else {}
            ),
        }
        for key, pair in (("jev", cf["paired"]["jev_vs_clef_flash"][t]), ("kev", cf_kev[t])):
            row[f"cf_{key}"] = {
                "d": pct(pair["delta_micro_f1"]),
                "ci": [pct(x) for x in pair["delta_micro_f1_ci95"]],
            }
        if t in cf_auc:
            a = cf_auc[t]
            row["auc_cf"] = {
                "d": rnd(a["delta"], 3),
                "ci": [rnd(x, 3) for x in a["delta_ci95"]],
            }
        m = el["sources"]["elephant"][t]["metrics"]
        row["elephant"] = {
            "micro": pct(m["micro_f1"]),
            "macro": pct(m["macro_f1"]),
            "ci": [pct(x) for x in el["sources"]["elephant"][t]["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
        }
        for key, pair in (("jev", el["paired"]["jev_vs_elephant"][t]), ("kev", el_kev[t])):
            row[f"el_{key}"] = {
                "d": pct(pair["delta_micro_f1"]),
                "ci": [pct(x) for x in pair["delta_micro_f1_ci95"]],
            }
        if t in el_auc:
            a = el_auc[t]
            row["auc_el"] = {
                "d": rnd(a["delta"], 3),
                "ci": [rnd(x, 3) for x in a["delta_ci95"]],
            }
        m = c2["sources"]["clef_2"][t]["metrics"]
        row["clef_2"] = {
            "micro": pct(m["micro_f1"]),
            "macro": pct(m["macro_f1"]),
            "ci": [pct(x) for x in c2["sources"]["clef_2"][t]["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
        }
        pairs = (("jev", c2["paired"]["jev_vs_clef_2"][t]), ("kev", c2_kev[t]), ("cf", c2_cf[t]))
        for key, pair in pairs:
            row[f"c2_{key}"] = {
                "d": pct(pair["delta_micro_f1"]),
                "ci": [pct(x) for x in pair["delta_micro_f1_ci95"]],
            }
        if t in c2_auc:
            a = c2_auc[t]
            row["auc_c2"] = {
                "d": rnd(a["delta"], 3),
                "ci": [rnd(x, 3) for x in a["delta_ci95"]],
            }
        m = dec["sources"]["decisions"][t]["metrics"]
        row["decisions"] = {
            "micro": pct(m["micro_f1"]),
            "macro": pct(m["macro_f1"]),
            "ci": [pct(x) for x in dec["sources"]["decisions"][t]["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            "n": dec["sources"]["decisions"][t]["n"],
        }
        # Deltas are other model minus Decisions (analysis pairs a = other, b = Decisions).
        for key, pair in (("jev", dec["paired"]["jev_vs_decisions"][t]), ("chat", dec_chat[t])):
            row[f"dec_{key}"] = {
                "d": pct(pair["delta_micro_f1"]),
                "ci": [pct(x) for x in pair["delta_micro_f1_ci95"]],
            }
        vs_luna = three["paired"]["jev_vs_luna"][t]
        row["delta_luna"] = {
            "d": pct(vs_luna["delta_micro_f1"]),
            "ci": [pct(x) for x in vs_luna["delta_micro_f1_ci95"]],
        }
        if t in tuning:
            row["thresholds"] = {
                "global": tuning[t]["chosen"]["global"],
                "default": {k: pct(v) for k, v in tuning[t]["test"]["default_0.5"].items()},
                "per_task": {k: pct(v) for k, v in tuning[t]["test"]["global"].items()},
                "per_label": {k: pct(v) for k, v in tuning[t]["test"]["per_label"].items()},
            }
        tasks.append(row)

    # Means come from the unrounded per-task metrics, matching README.md and RESULTS.md.
    # Averaging the rounded row values instead moved elephant-1 from 71.46 to 71.44 (71.4).
    raw = {
        "jev": src["jev"],
        "luna": src["luna"],
        "bert": src["bert"],
        "kev4b": kev["sources"]["kev4b"],
        "llm2jev": l2j["sources"]["llm2jev"],
        "clef_flash": cf["sources"]["clef_flash"],
        "elephant": el["sources"]["elephant"],
        "clef_2": c2["sources"]["clef_2"],
        "decisions": dec["sources"]["decisions"],
    }

    def unrounded(key: str, t: str) -> dict:
        if key == "jev_tuned":
            return tuning[t]["test"]["per_label"] if t in tuning else src["jev"][t]["metrics"]
        return raw[key][t]["metrics"]

    def mean(key: str, metric: str) -> float:
        values = [unrounded(key, t)[f"{metric}_f1"] for t in TASK_NAMES]
        return pct(sum(values) / len(values))

    means = {
        k: {"micro": mean(k, "micro"), "macro": mean(k, "macro")}
        for k in (
            "jev",
            "jev_tuned",
            "luna",
            "bert",
            "kev4b",
            "llm2jev",
            "clef_flash",
            "elephant",
            "clef_2",
            "decisions",
        )
    }
    expected = {
        "jev": 69.9,
        "jev_tuned": 74.2,
        "luna": 71.3,
        "bert": 77.4,
        "kev4b": 62.1,
        "llm2jev": 62.2,
        "clef_flash": 68.3,
        "elephant": 71.5,
        "clef_2": 70.3,
        "decisions": 70.5,
    }
    for k, v in expected.items():  # must match README.md and RESULTS.md exactly
        assert means[k]["micro"] == v, (k, means[k]["micro"], v)

    jev_ledger = ledger("results/full-test/predictions.jsonl")
    intent_ledger = ledger("results/jev-intents-test/predictions.jsonl")
    ledgar_errors, ledgar_pairs = top_confusions(jev_ledger, "ledgar", 5)
    banking_errors, banking_pairs = top_confusions(intent_ledger, "banking77", 4)
    texts = {
        json.loads(line)["id"]: json.loads(line)["text"]
        for line in (ROOT / "data/intents-test/banking77.jsonl").open()
    }
    codes = get_task("banking77").codes
    pin_examples = [
        texts[r["id"]]
        for r in intent_ledger.values()
        if r["task"] == "banking77"
        and codes[r["gold"][0]] == "get_physical_card"
        and codes[r["prediction"][0]] == "change_pin"
    ][:3]

    def cost(path: str) -> float:
        return rnd(load(path)["usage"]["reported_cost_usd"], 2)

    b77, clinc = intents["banking77"], intents["clinc150"]
    kev_intents = load("analysis/intents-jev-vs-kev4b.json")
    kb77, kclinc = (kev_intents["sources"]["kev4b"][t] for t in ("banking77", "clinc150"))
    kev_pairs = kev_intents["paired"]["jev_vs_kev4b"]
    suites = load("analysis/kev-suites.json")
    kev_suites = []
    for key, e in suites["splits"].items():
        suite, split = key.rsplit("-", 1)
        kev_suites.append(
            {
                "key": key,
                "label": f"{suite} {split}",
                "held_out": suite == "transfer-v4",
                "n": e["n_questions"],
                "acc": {
                    m: pct(e["models"][m]["acc"])
                    for m in (
                        "jev",
                        "luna",
                        "kev4b",
                        "llm2jev",
                        "clef-flash",
                        "clef-2",
                        "elephant",
                        "mbl-s1",
                        "nli-zeroshot",
                    )
                },
                "acc_ci": {
                    m: [pct(x) for x in e["models"][m]["acc_ci"]]
                    for m in (
                        "kev4b",
                        "llm2jev",
                        "clef-flash",
                        "clef-2",
                        "elephant",
                        "mbl-s1",
                        "nli-zeroshot",
                    )
                },
                "ece": {
                    m: rnd(e["models"][m]["ece"], 3)
                    for m in (
                        "jev",
                        "kev4b",
                        "llm2jev",
                        "clef-flash",
                        "clef-2",
                        "elephant",
                        "mbl-s1",
                    )
                },
                **{
                    f"cf_{short}": {
                        "d": pct(e[f"{m}_minus_clef-flash"]["acc"]),
                        "ci": [pct(x) for x in e[f"{m}_minus_clef-flash"]["ci"]],
                    }
                    for short, m in (("jev", "jev"), ("kev", "kev4b"))
                },
                **{
                    f"el_{short}": {
                        "d": pct(e[f"{m}_minus_elephant"]["acc"]),
                        "ci": [pct(x) for x in e[f"{m}_minus_elephant"]["ci"]],
                    }
                    for short, m in (("jev", "jev"), ("kev", "kev4b"))
                },
                **{
                    f"c2_{short}": {
                        "d": pct(e[f"{m}_minus_clef-2"]["acc"]),
                        "ci": [pct(x) for x in e[f"{m}_minus_clef-2"]["ci"]],
                    }
                    for short, m in (("jev", "jev"), ("kev", "kev4b"), ("cf", "clef-flash"))
                },
                **{
                    f"l2j_{short}": {
                        "d": pct(e[f"{m}_minus_llm2jev"]["acc"]),
                        "ci": [pct(x) for x in e[f"{m}_minus_llm2jev"]["ci"]],
                    }
                    for short, m in (("jev", "jev"), ("kev", "kev4b"))
                },
                "kev_minus_encoder": {
                    "d": pct(e["kev4b_minus_mbl-s1"]["acc"]),
                    "ci": [pct(x) for x in e["kev4b_minus_mbl-s1"]["ci"]],
                },
                **{
                    f"vs_{m}": {
                        "d": pct(e[f"jev_minus_{m}"]["acc"]),
                        "ci": [pct(x) for x in e[f"jev_minus_{m}"]["ci"]],
                    }
                    for m in ("luna", "kev4b")
                },
            }
        )
    kev_block = {
        "suites": kev_suites,
        "intents": {
            "banking77": {
                "acc": pct(kb77["metrics"]["accuracy"]),
                "ece": rnd(kb77["metrics"]["ece"], 3),
                "conf": pct(kb77["metrics"]["mean_confidence"]),
                "d": pct(kev_pairs["banking77"]["delta_micro_f1"]),
                "ci": [pct(x) for x in kev_pairs["banking77"]["delta_micro_f1_ci95"]],
            },
            "clinc150": {
                "acc": pct(kclinc["metrics"]["accuracy"]),
                "in_scope": pct(kclinc["metrics"]["in_scope_accuracy"]),
                "oos_recall": pct(kclinc["metrics"]["oos_recall"]),
                "ece": rnd(kclinc["metrics"]["ece"], 3),
                "conf": pct(kclinc["metrics"]["mean_confidence"]),
                "d": pct(kev_pairs["clinc150"]["delta_micro_f1"]),
                "ci": [pct(x) for x in kev_pairs["clinc150"]["delta_micro_f1_ci95"]],
            },
        },
        "confidence": {
            t: {
                "acc": pct(kev["sources"]["kev4b"][t]["metrics"]["accuracy"]),
                "conf": pct(kev["sources"]["kev4b"][t]["metrics"]["mean_confidence"]),
            }
            for t in ("scotus", "ledgar", "case_hold")
        },
    }
    return {
        "commit": COMMIT,
        "tasks": tasks,
        "means": means,
        "costs": {
            "jev": cost("results/full-test/metrics.json"),
            "luna": cost("results/luna-full/metrics.json"),
            "jev_validation": cost("results/jev-val-multilabel/metrics.json"),
            "intents": cost("results/jev-intents-test/metrics.json"),
            "bert_gpu": 21.58,
            "kev_gpu": 8.01,  # Modal billing report for app jev-test-kev, see RESULTS.md
            "kev_suites_openrouter": 0.42,
            "encoder_gpu": 2.15,  # Modal billing report for app jev-kev-encoder, see RESULTS.md
            "llm2jev_gpu": 28.84,  # Modal billing report for app jev-test-llm2jev, see RESULTS.md
            "clef_gpu": 16.39,  # Modal billing report for app jev-test-clef-flash, see RESULTS.md
            "decisions_api": decisions_cost(),
            "elephant_gpu": 18.13,  # Modal billing report for app jev-test-elephant, see RESULTS.md
            "clef2_gpu": 28.23,  # Modal billing report for app jev-test-clef-2, see RESULTS.md
        },
        "llm2jev": llm2jev_block(),
        "clef_flash": clef_block(intent_ledger),
        "elephant": elephant_block(),
        "clef_2": clef2_block(),
        "decisions": decisions_block(),
        "controls": controls_block(),
        "multiplicity": multiplicity_block(),
        "encoder": {
            "config": load("results/kev-encoder/mbl-s1/config.json"),
            "temperature": rnd(
                load("results/kev-encoder/mbl-s1/temperature.json")["temperature"], 2
            ),
        },
        "kev": kev_block,
        "confusions": {
            "ledgar": {"errors": ledgar_errors, "pairs": ledgar_pairs},
            "banking77": {"errors": banking_errors, "pairs": banking_pairs},
            "pin_examples": pin_examples,
        },
        "intents": {
            "banking77": {
                "n": b77["n"],
                "acc": pct(b77["metrics"]["accuracy"]),
                "ci": [pct(x) for x in b77["ci95"]["micro_f1"]],
                "ece": rnd(b77["metrics"]["ece"], 3),
                **PUBLISHED["banking77"],
            },
            "clinc150": {
                "n": clinc["n"],
                "in_scope": pct(clinc["metrics"]["in_scope_accuracy"]),
                "in_scope_ci": [pct(x) for x in clinc["ci95"]["in_scope_accuracy"]],
                "oos_recall": pct(clinc["metrics"]["oos_recall"]),
                "oos_ci": [pct(x) for x in clinc["ci95"]["oos_recall"]],
                "oos_precision": pct(clinc["metrics"]["oos_precision"]),
                "acc": pct(clinc["metrics"]["accuracy"]),
                "ece": rnd(clinc["metrics"]["ece"], 3),
                **PUBLISHED["clinc150"],
            },
        },
    }


def llm2jev_block() -> dict:
    """Intent results and the serving check for LLM2Jev (Qwen3.5-4B, prompted)."""
    jev = load("analysis/intents-jev-vs-llm2jev.json")
    kev = load("analysis/intents-kev4b-vs-llm2jev.json")["paired"]["kev4b_vs_llm2jev"]
    intents = {}
    for t in ("banking77", "clinc150"):
        src = jev["sources"]["llm2jev"][t]
        m = src["metrics"]
        intents[t] = {
            "acc": pct(m["accuracy"]),
            "ci": [pct(x) for x in src["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            "conf": pct(m["mean_confidence"]),
            "top3": pct(m["top3_accuracy"]),
            **({"oos_recall": pct(m["oos_recall"])} if "oos_recall" in m else {}),
            **{
                f"d_{key}": {
                    "d": pct(pair[t]["delta_micro_f1"]),
                    "ci": [pct(x) for x in pair[t]["delta_micro_f1_ci95"]],
                }
                for key, pair in (("jev", jev["paired"]["jev_vs_llm2jev"]), ("kev", kev))
            },
        }
    bench = load("results/llm2jev/jevbench/summary.json")
    return {
        "intents": intents,
        # published: LLM2Jev's docs/jevbench.md at commit a4aafa8
        "jevbench": {"correct": bench["n_correct"], "n": bench["n_scorable"], "published": 76.2},
    }


def clef_block(jev_intents: dict) -> dict:
    """Clef-flash intent results, the Cloudflare comparison and the training-split probe."""
    jev = load("analysis/intents-jev-vs-clef-flash.json")
    kev = load("analysis/intents-kev4b-vs-clef-flash.json")["paired"]["kev4b_vs_clef_flash"]
    index = load("analysis/decision-index-check.json")["sources"]["clef-flash"]
    intents = {}
    for t in ("banking77", "clinc150"):
        src = jev["sources"]["clef_flash"][t]
        m = src["metrics"]
        intents[t] = {
            "acc": pct(m["accuracy"]),
            "ci": [pct(x) for x in src["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            "conf": pct(m["mean_confidence"]),
            "macro_f1": pct(index[t]["macro_f1"]),
            "macro_f1_ci": [pct(x) for x in index[t]["macro_f1_ci95"]],
            "cloudflare": pct(index[t]["cloudflare_macro_f1"]),
            **(
                {
                    "in_scope": pct(m["in_scope_accuracy"]),
                    "oos_recall": pct(m["oos_recall"]),
                    "oos_precision": pct(m["oos_precision"]),
                }
                if "oos_recall" in m
                else {}
            ),
            **{
                f"d_{key}": {
                    "d": pct(pair[t]["delta_micro_f1"]),
                    "ci": [pct(x) for x in pair[t]["delta_micro_f1_ci95"]],
                }
                for key, pair in (("jev", jev["paired"]["jev_vs_clef_flash"]), ("kev", kev))
            },
        }
    # Jev's two largest BANKING77 confusions: how many of those queries Clef-flash gets right.
    clef = ledger("results/clef-flash-intents-test/predictions.jsonl")
    codes = get_task("banking77").codes
    conventions = []
    for gold, wrong in (
        ("get_physical_card", "change_pin"),
        ("order_physical_card", "get_physical_card"),
    ):
        ids = [
            i
            for i, r in jev_intents.items()
            if r["task"] == "banking77"
            and codes[r["gold"][0]] == gold
            and codes[r["prediction"][0]] == wrong
        ]
        right = sum(clef[i]["prediction"] == clef[i]["gold"] for i in ids)
        conventions.append({"gold": gold, "jev": wrong, "n": len(ids), "clef_right": right})
    probe = load("analysis/clef-flash-train-probe.json")
    rows = {
        f"{model}/{t}": {
            "train": pct(v["train_acc"]),
            "train_ci": [pct(x) for x in v["train_ci95"]],
            "test": pct(v["test_acc"]),
            "gap": pct(v["train_minus_test"]),
            "gap_ci": [pct(x) for x in v["train_minus_test_ci95"]],
        }
        for model, tasks in probe["models"].items()
        for t, v in tasks.items()
    }
    did = {
        t: {"d": pct(v["clef_gap_minus_jev_gap"]), "ci": [pct(x) for x in v["ci95"]]}
        for t, v in probe["difference_in_differences"].items()
    }
    return {
        "intents": intents,
        "conventions": conventions,
        "probe": {
            "rows": rows,
            "did": did,
            "n": probe["models"]["clef-flash"]["banking77"]["train_n"],
        },
    }


def elephant_block() -> dict:
    """Intent results for elephant-1 (no Cloudflare-style reported figures, no training probe)."""
    jev = load("analysis/intents-jev-vs-elephant.json")
    kev = load("analysis/intents-kev4b-vs-elephant.json")["paired"]["kev4b_vs_elephant"]
    index = load("analysis/decision-index-check.json")["sources"]["elephant-1"]
    intents = {}
    for t in ("banking77", "clinc150"):
        src = jev["sources"]["elephant"][t]
        m = src["metrics"]
        intents[t] = {
            "acc": pct(m["accuracy"]),
            "ci": [pct(x) for x in src["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            "conf": pct(m["mean_confidence"]),
            "macro_f1": pct(index[t]["macro_f1"]),
            "macro_f1_ci": [pct(x) for x in index[t]["macro_f1_ci95"]],
            **(
                {
                    "in_scope": pct(m["in_scope_accuracy"]),
                    "oos_recall": pct(m["oos_recall"]),
                    "oos_precision": pct(m["oos_precision"]),
                }
                if "oos_recall" in m
                else {}
            ),
            **{
                f"d_{key}": {
                    "d": pct(pair[t]["delta_micro_f1"]),
                    "ci": [pct(x) for x in pair[t]["delta_micro_f1_ci95"]],
                }
                for key, pair in (("jev", jev["paired"]["jev_vs_elephant"]), ("kev", kev))
            },
        }
    return {"intents": intents}


def clef2_block() -> dict:
    """Intent results, the card's reported macro-F1 and the training-split probe for Clef-2."""
    jev = load("analysis/intents-jev-vs-clef-2.json")
    kev = load("analysis/intents-kev4b-vs-clef-2.json")["paired"]["kev4b_vs_clef_2"]
    cf = load("analysis/intents-clef-flash-vs-clef-2.json")["paired"]["clef_flash_vs_clef_2"]
    cf_src = load("analysis/intents-clef-flash-vs-clef-2.json")["sources"]["clef_flash"]
    index = load("analysis/decision-index-check.json")["sources"]["clef-2"]
    probe = load("analysis/clef-2-train-probe.json")
    intents = {}
    for t in ("banking77", "clinc150"):
        src = jev["sources"]["clef_2"][t]
        m = src["metrics"]
        intents[t] = {
            "acc": pct(m["accuracy"]),
            "ci": [pct(x) for x in src["ci95"]["micro_f1"]],
            "ece": rnd(m["ece"], 3),
            "conf": pct(m["mean_confidence"]),
            "cf_acc": pct(cf_src[t]["metrics"]["accuracy"]),
            "macro_f1": pct(index[t]["macro_f1"]),
            "macro_f1_ci": [pct(x) for x in index[t]["macro_f1_ci95"]],
            "card_macro_f1": pct(index[t]["cloudflare_macro_f1"]),
            **(
                {
                    "in_scope": pct(m["in_scope_accuracy"]),
                    "oos_recall": pct(m["oos_recall"]),
                    "oos_precision": pct(m["oos_precision"]),
                }
                if "oos_recall" in m
                else {}
            ),
            **{
                f"d_{key}": {
                    "d": pct(pair[t]["delta_micro_f1"]),
                    "ci": [pct(x) for x in pair[t]["delta_micro_f1_ci95"]],
                }
                for key, pair in (("jev", jev["paired"]["jev_vs_clef_2"]), ("kev", kev), ("cf", cf))
            },
        }
    probe_rows = {
        t: {
            "train": pct(probe["models"]["clef-2"][t]["train_acc"]),
            "gap": pct(probe["models"]["clef-2"][t]["train_minus_test"]),
            "gap_ci": [pct(x) for x in probe["models"]["clef-2"][t]["train_minus_test_ci95"]],
            "did": pct(probe["difference_in_differences"][t]["clef_gap_minus_jev_gap"]),
            "did_ci": [pct(x) for x in probe["difference_in_differences"][t]["ci95"]],
        }
        for t in ("banking77", "clinc150")
    }
    return {"intents": intents, "probe": probe_rows}


def decisions_ledger() -> list[dict]:
    return [json.loads(line) for line in (ROOT / "results/decisions-full/predictions.jsonl").open()]


def decisions_cost() -> float:
    """Computed from input tokens at the documented $0.10 per 1M; the API returns no cost field."""
    tokens = sum(
        r["response"]["usage"]["input_tokens"] for r in decisions_ledger() if "response" in r
    )
    return rnd(tokens * 0.10 / 1e6, 2)


def decisions_block() -> dict:
    """Refusal counts and run totals for the OpenAI Decisions API run."""
    sens = load("analysis/decisions-refusal-sensitivity.json")["tasks"]["unfair_tos"]
    last = {r["id"]: r for r in decisions_ledger()}
    ok = [r for r in last.values() if r["status"] == "ok"]
    refused = collections.Counter()
    refused_rows = collections.Counter()
    for r in ok:
        n = sum(a["type"] == "refusal" for a in r["response"]["answers"])
        refused[r["task"]] += n
        refused_rows[r["task"]] += n > 0
    tokens = sum(
        r["response"]["usage"]["input_tokens"] for r in decisions_ledger() if "response" in r
    )
    return {
        "scored": len(ok),
        "failed": len(last) - len(ok),
        "refused_answers": sum(refused.values()),
        "refused_rows": sum(refused_rows.values()),
        "refused_rows_unfair": refused_rows["unfair_tos"],
        "unfair_rows": sum(1 for r in last.values() if r["task"] == "unfair_tos"),
        "input_tokens_m": rnd(tokens / 1e6, 1),
        # Decisions' lead over Jev (= −(Jev − Decisions)) with refused rows dropped, and under
        # the opposite bound (every refused label applied).
        "unfair_sensitivity": {
            "d": pct(-sens["drop_rows"]["jev_minus_decisions"]["micro_f1"]),
            "ci": [
                pct(-x) for x in sens["drop_rows"]["jev_minus_decisions"]["micro_f1_ci95"][::-1]
            ],
            "applied_d": pct(-sens["impute_1"]["jev_minus_decisions"]["micro_f1"]),
            "applied_ci": [
                pct(-x) for x in sens["impute_1"]["jev_minus_decisions"]["micro_f1_ci95"][::-1]
            ],
        },
    }


def controls_block() -> dict:
    """Redraw, context and prompt controls (analysis/PREREG-controls.md), paired μ-F1 in points."""

    def pair(path: str, key: str) -> dict:
        out = {}
        for task, v in load(path)["paired"][key].items():
            out[task] = {
                "n": v["n"],
                "d": pct(v["delta_micro_f1"]),
                "ci": [pct(x) for x in v["delta_micro_f1_ci95"]],
                "dm": pct(v["delta_macro_f1"]),
                "cim": [pct(x) for x in v["delta_macro_f1_ci95"]],
            }
        return out

    ctx = "analysis/control-jev-context.json"
    arms = "analysis/control-jev-vs-luna-arms.json"
    return {
        "jev_redraw": pair("analysis/control-jev-redraw.json", "jev_redraw_vs_jev"),
        "jev_context": pair(ctx, "jev_bertctx_vs_jev_redraw"),
        "jev_context_vs_bert": pair(ctx, "jev_bertctx_vs_bert"),
        "luna_redraw": pair("analysis/control-luna-redraw.json", "luna_redraw_vs_luna"),
        "luna_prompt": pair("analysis/control-luna-prompt.json", "luna_perlabel_vs_luna_redraw"),
        "jev_vs_luna_redraw": pair(arms, "jev_vs_luna_redraw"),
        "jev_vs_luna_perlabel": pair(arms, "jev_vs_luna_perlabel"),
        "context_kept": {
            t: pct(v["kept_fraction_of_chars"])
            for t, v in json.loads((ROOT / "analysis" / "bertctx-context.json").read_text()).items()
        },
    }


MODEL_NAMES = {
    "jev": "Jev",
    "bert": "BERT",
    "luna": "Luna",
    "luna-chat": "Luna",
    "kev4b": "Kev-4B",
    "llm2jev": "LLM2Jev",
    "clef_flash": "Clef-flash",
    "elephant": "elephant-1",
    "decisions": "Decisions",
}


def multiplicity_block() -> dict:
    m = load("analysis/multiplicity.json")
    return {
        "family": m["family_size"],
        "ci_excludes_zero": m["ci_excludes_zero"],
        "holm_rejects": m["holm_p_boot_rejects"],
        "lost": [
            {
                "a": MODEL_NAMES[r["a"]],
                "b": MODEL_NAMES[r["b"]],
                "task": r["task"],
                "label": TASK_LABELS.get(r["task"], r["task"]),
                "d": pct(r["delta_micro_f1"]),
                "p": rnd(r["holm_p_boot"], 3),
            }
            for r in m["ci_excludes_zero_but_not_holm"]
        ],
    }


def main() -> None:
    data = build()
    template = (ROOT / "report" / "template.html").read_text()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "report" / "findings.html"
    out.write_text(template.replace("/*__DATA__*/null", payload))
    print(f"wrote {out} ({out.stat().st_size:,} bytes)")
    print("means", data["means"])


if __name__ == "__main__":
    main()
