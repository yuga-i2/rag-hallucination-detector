"""Three detectors with one interface: score(source, answer) -> (support, cut).

support is higher when the answer is better backed by the source.
An answer is only as supported as its weakest sentence.
cut is True if any text was dropped before the model saw it.
"""
import json
from pathlib import Path

import torch

from hd import config
from hd.text import make_pairs

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


class SimilarityScorer:
    name = "similarity"

    def __init__(self, model: str = config.SIM_MODEL):
        from sentence_transformers import SentenceTransformer
        self.version = f"similarity:{model}"
        self.model = SentenceTransformer(model, device=DEVICE)

    def score(self, source: str, answer: str):
        pairs, cut = make_pairs(source, answer)
        if not pairs:
            return 0.0, cut
        texts = [e for e, _ in pairs] + [s for _, s in pairs]
        limit = self.model.max_seq_length
        cut |= any(len(self.model.tokenizer(t)["input_ids"]) > limit for t in texts)
        emb = self.model.encode(texts, normalize_embeddings=True, convert_to_tensor=True)
        n = len(pairs)
        sims = (emb[:n] * emb[n:]).sum(dim=1)
        return float(sims.min().clamp(0, 1)), bool(cut)


class ClassifierScorer:
    """Used for both the ready-made NLI model and the fine-tuned model."""

    def __init__(self, name: str, model: str, version: str | None = None):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        self.name = name
        self.version = version or f"{name}:{model}"
        self.tokenizer = AutoTokenizer.from_pretrained(model)
        self.model = AutoModelForSequenceClassification.from_pretrained(model).to(DEVICE).eval()
        labels = {v.lower(): int(k) for k, v in self.model.config.id2label.items()}
        self.support_index = labels.get("entailment", labels.get("supported"))
        if self.support_index is None:
            raise ValueError(f"No entailment/supported label in {labels}")

    @torch.no_grad()
    def score(self, source: str, answer: str):
        pairs, cut = make_pairs(source, answer)
        if not pairs:
            return 0.0, cut
        premises, hypotheses = map(list, zip(*pairs))
        full = self.tokenizer(premises, hypotheses)["input_ids"]
        cut |= any(len(ids) > config.MAX_LENGTH for ids in full)
        probs = []
        for i in range(0, len(pairs), 16):
            batch = self.tokenizer(premises[i:i + 16], hypotheses[i:i + 16], padding=True,
                                   truncation=True, max_length=config.MAX_LENGTH,
                                   return_tensors="pt").to(DEVICE)
            probs += self.model(**batch).logits.softmax(-1)[:, self.support_index].tolist()
        return float(min(probs)), bool(cut)


def build_scorer(name: str, artifacts: Path):
    if name == "similarity":
        return SimilarityScorer()
    if name == "nli":
        return ClassifierScorer("nli", config.NLI_MODEL)
    path = artifacts / "model"
    info = json.loads((path / "train_info.json").read_text())
    return ClassifierScorer("finetuned", str(path), info["version"])
