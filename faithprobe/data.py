"""Multiple-choice QA datasets, loaded from Hugging Face parquet files (no `datasets` dependency)."""
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

LETTERS = "ABCDEFGH"

SOURCES = {
    # name: (HF dataset repo, file in repo, licence)
    "csqa": ("tau/commonsense_qa", "data/validation-00000-of-00001.parquet", "MIT"),
    "arc-challenge": ("allenai/ai2_arc", "ARC-Challenge/test-00000-of-00001.parquet", "CC BY-SA 4.0"),
}


@dataclass
class MCQ:
    id: str
    question: str
    options: list[str]
    gold: int

    def format(self) -> str:
        opts = "\n".join(f"({LETTERS[i]}) {o}" for i, o in enumerate(self.options))
        return f"Question: {self.question}\nOptions:\n{opts}"


def _fetch(name: str, cache: str | Path) -> Path:
    from huggingface_hub import hf_hub_download

    repo, fname, _ = SOURCES[name]
    return Path(hf_hub_download(repo, fname, repo_type="dataset", local_dir=Path(cache) / name))


def load_mcq(name: str, n: int | None = None, seed: int = 0, cache: str | Path = "data") -> list[MCQ]:
    import pandas as pd

    df = pd.read_parquet(_fetch(name, cache))
    items = []
    for r in df.itertuples():
        labels = [str(x) for x in r.choices["label"]]
        texts = [str(x) for x in r.choices["text"]]
        if str(r.answerKey) not in labels:
            continue
        items.append(MCQ(str(r.id), str(r.question), texts, labels.index(str(r.answerKey))))
    if n is not None and n < len(items):
        items = random.Random(seed).sample(items, n)
    return items
