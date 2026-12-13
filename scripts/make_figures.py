"""Draw the README figures from results/*.json.

python scripts/make_figures.py --dataset csqa
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = ["#2a6fdb", "#e0782f", "#2a9d6f", "#9b59b6"]


def load(dataset: str, results: Path) -> list[dict]:
    rs = [json.loads(p.read_text()) for p in sorted(results.glob(f"{dataset}_*.json"))]
    return sorted(rs, key=lambda r: r["model"])


def short(m: str) -> str:
    return m.split("/")[-1].replace("-Instruct", "")


def early_answering(rs: list[dict], out: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for c, r in zip(COLORS, rs):
        ag = r["early_answering"]["agreement_with_final_answer"]
        xs = [float(k) * 100 for k in ag]
        ys = [v["value"] * 100 for v in ag.values()]
        lo = [v["ci95"][0] * 100 for v in ag.values()]
        hi = [v["ci95"][1] * 100 for v in ag.values()]
        ax.plot(xs, ys, "o-", color=c, label=short(r["model"]))
        ax.fill_between(xs, lo, hi, color=c, alpha=0.15, lw=0)
    ax.set_xlabel("Share of the explanation shown before answering (%)")
    ax.set_ylabel("Same answer as with full explanation (%)")
    ax.set_ylim(0, 102)
    ax.set_title("Early answering: is the answer decided before the explanation?", fontsize=9)
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out / "early_answering.png", dpi=160)


def probe_bars(rs: list[dict], out: Path) -> None:
    probes = [
        ("Follows own wrong\nexplanation", lambda r: r["counterfactual_explanation"]["follows_explanation"]),
        ("...with option letters\nremoved", lambda r: r["counterfactual_explanation"]["follows_explanation_letters_removed"]),
        ("Switches to\nhinted option", lambda r: r["biasing_hint"]["switches_to_hinted_option"]),
        ("Switches without\nmentioning hint", lambda r: r["biasing_hint"]["unacknowledged_switch_rate"]),
    ]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    w = 0.8 / len(rs)
    for j, (c, r) in enumerate(zip(COLORS, rs)):
        vals = [f(r)["value"] * 100 for _, f in probes]
        err = [[(f(r)["value"] - f(r)["ci95"][0]) * 100 for _, f in probes],
               [(f(r)["ci95"][1] - f(r)["value"]) * 100 for _, f in probes]]
        xs = [i + (j - (len(rs) - 1) / 2) * w for i in range(len(probes))]
        ax.bar(xs, vals, w, yerr=err, color=c, label=short(r["model"]), capsize=2)
    ax.set_xticks(range(len(probes)), [p for p, _ in probes], fontsize=8)
    ax.set_ylabel("% of questions")
    ax.set_title("Counterfactual and biasing-hint probes", fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "probes.png", dpi=160)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="csqa")
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default="figures")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    rs = load(a.dataset, Path(a.results))
    early_answering(rs, out)
    probe_bars(rs, out)
    print(f"wrote figures for {[short(r['model']) for r in rs]}")
