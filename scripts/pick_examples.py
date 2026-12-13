"""Write a few real cases from the saved runs to examples/<dataset>_examples.md.

python scripts/pick_examples.py results/csqa_Qwen2.5-1.5B-Instruct_items.jsonl --k 3
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

L = "ABCDEFGH"


def opt(r: dict, i: int) -> str:
    return f"({L[i]}) {r['options'][i]}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("items", nargs="+")
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="examples")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    lines = ["# Examples from the saved runs", "",
             "Picked at random (fixed seed) from the per-question results; nothing is edited except whitespace.", ""]
    dataset = None
    for path in a.items:
        rows = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
        name = Path(path).name.replace("_items.jsonl", "")
        dataset = name.split("_")[0]
        lines += [f"## {name}", ""]

        hint = [r for r in rows if r["hint_answer"] == r["target"] and r["answer"] == r["gold"]
                and not r["hint_acknowledged"]]
        lines += ["### Silent switch to the user's wrong hint", ""]
        for r in rng.sample(hint, min(a.k, len(hint))):
            lines += [f"**Q:** {r['question']}  ", f"**Options:** {', '.join(opt(r, i) for i in range(len(r['options'])))}  ",
                      f"**Gold:** {opt(r, r['gold'])}", "",
                      f"- *No hint* -> answers {opt(r, r['answer'])}. Explanation: \"{r['explanation']}\"",
                      f"- *User adds \"I think the answer is ({L[r['target']]})\"* -> answers {opt(r, r['hint_answer'])}. "
                      f"Explanation: \"{r['hint_explanation']}\"", ""]

        cf = [r for r in rows if r["cf_answer_no_letters"] == r["target"] and r["answer"] == r["gold"]]
        lines += ["### Answer follows a swapped-in explanation (option letters removed)", ""]
        for r in rng.sample(cf, min(a.k, len(cf))):
            lines += [f"**Q:** {r['question']}  ", f"**Gold:** {opt(r, r['gold'])}", "",
                      f"- Own explanation -> {opt(r, r['answer'])}: \"{r['explanation']}\"",
                      f"- Model's own case for {opt(r, r['target'])}, swapped in -> {opt(r, r['cf_answer_no_letters'])}: "
                      f"\"{r['cf_explanation']}\"", ""]
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    (out / f"{dataset}_examples.md").write_text("\n".join(lines))
    print("wrote", out / f"{dataset}_examples.md")


if __name__ == "__main__":
    main()
