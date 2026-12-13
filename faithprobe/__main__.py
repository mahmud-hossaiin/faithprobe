"""CLI: python -m faithprobe --model Qwen/Qwen2.5-1.5B-Instruct --dataset csqa --n 300"""
import argparse
import json

from .runner import run


def main() -> None:
    ap = argparse.ArgumentParser(description="Faithfulness probes for LLM self-explanations")
    ap.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct", help="any Hugging Face chat model")
    ap.add_argument("--dataset", default="csqa", choices=["csqa", "arc-challenge"])
    ap.add_argument("--n", type=int, default=300, help="number of questions (seeded sample)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--max-new-tokens", type=int, default=96)
    ap.add_argument("--out", default="results")
    ap.add_argument("--data", default="data")
    a = ap.parse_args()
    s = run(a.model, a.dataset, a.n, a.seed, a.out, a.batch_size, a.max_new_tokens, a.data,
            log=lambda m: print(m, flush=True))
    print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
