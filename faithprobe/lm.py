"""Local Hugging Face chat model with two operations: batched greedy generation, and reading the
answer distribution from the next-token logits over the option letters.

Reading logits (rather than parsing generated text) gives an answer for every input, including
truncated or swapped explanations, at the cost of one forward pass.
"""
from __future__ import annotations

import torch

from .data import LETTERS


class LocalLM:
    def __init__(self, name: str, device: str = "cpu", dtype: torch.dtype = torch.float32):
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.name = name
        self.tok = AutoTokenizer.from_pretrained(name)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(name, dtype=dtype).to(device).eval()
        self.device = device
        # Token ids for "A".."H" as they appear right after "(".
        self.letter_ids = [self.tok.encode(L, add_special_tokens=False)[0] for L in LETTERS]

    def prompt(self, user: str, assistant_prefix: str) -> str:
        msgs = [{"role": "user", "content": user}]
        return self.tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False) + assistant_prefix

    def _batch(self, texts: list[str]):
        return self.tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(self.device)

    @torch.no_grad()
    def generate(self, texts: list[str], max_new_tokens: int = 60, batch_size: int = 8) -> list[str]:
        outs: list[str] = []
        for i in range(0, len(texts), batch_size):
            enc = self._batch(texts[i:i + batch_size])
            gen = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                      pad_token_id=self.tok.pad_token_id)
            outs += self.tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        return outs

    @torch.no_grad()
    def answer_probs(self, texts: list[str], n_options: list[int], batch_size: int = 8) -> list[list[float]]:
        """``texts`` must end with ``"Answer: ("``. Returns a distribution over each item's options."""
        res: list[list[float]] = []
        for i in range(0, len(texts), batch_size):
            enc = self._batch(texts[i:i + batch_size])
            logits = self.model(**enc).logits[:, -1, :]  # left padding: last position is real
            for row, k in zip(logits, n_options[i:i + batch_size]):
                res.append(torch.softmax(row[self.letter_ids[:k]].float(), -1).tolist())
        return res
