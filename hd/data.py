"""Download RAGTruth and build leakage-free splits: python -m hd.data"""
import hashlib
import json
import random

import requests

from hd import config

FILES = ("response.jsonl", "source_info.jsonl")


def download() -> None:
    config.DATA_DIR.mkdir(exist_ok=True)
    for name in (*FILES, "LICENSE"):
        path = config.DATA_DIR / name
        if path.exists():
            continue
        url = f"{config.RAGTRUTH_URL}/{'' if name == 'LICENSE' else 'dataset/'}{name}"
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        path.write_bytes(response.content)


def _read(name: str) -> list[dict]:
    with open(config.DATA_DIR / name, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def source_text(info) -> str:
    """QA and data-to-text sources are dicts; summaries are plain strings."""
    if isinstance(info, str):
        return info
    if "passages" in info:
        return f"Question: {info['question']}\n{info['passages']}"
    return json.dumps(info, ensure_ascii=False)


def build(responses: list[dict], sources: list[dict]) -> dict[str, list[dict]]:
    """Official test set is kept. Validation is 15% of train passages."""
    by_id = {s["source_id"]: s for s in sources}
    examples = []
    for r in responses:
        if r["quality"] != "good":  # drop truncated answers and wrong refusals
            continue
        src = by_id[r["source_id"]]
        text = source_text(src["source_info"])
        examples.append({
            "id": r["id"],
            "group": hashlib.sha256(text.encode()).hexdigest(),  # identical text = same group
            "task": src["task_type"],
            "source": text,
            "answer": r["response"],
            "spans": [(x["start"], x["end"], x["label_type"]) for x in r["labels"]],
            "label": int(bool(r["labels"])),  # 1 = NOT supported
            "official": r["split"],
        })
    test_groups = {e["group"] for e in examples if e["official"] == "test"}
    train_groups = sorted({e["group"] for e in examples} - test_groups)
    random.Random(config.SEED).shuffle(train_groups)
    val_groups = set(train_groups[:int(0.15 * len(train_groups))])
    splits = {"train": [], "val": [], "test": []}
    for e in examples:
        name = ("test" if e["group"] in test_groups
                else "val" if e["group"] in val_groups else "train")
        splits[name].append(e)
    return splits


def load_splits(quick: bool = False) -> dict[str, list[dict]]:
    download()
    splits = build(_read(FILES[0]), _read(FILES[1]))
    if quick:
        rng = random.Random(config.SEED)
        for name, n_groups in (("train", 40), ("val", 15), ("test", 15)):
            keep = set(rng.sample(sorted({e["group"] for e in splits[name]}), n_groups))
            splits[name] = [e for e in splits[name] if e["group"] in keep][:n_groups * 3]
    return splits


if __name__ == "__main__":
    for name, rows in load_splits().items():
        print(f"{name}: {len(rows)} answers, {len({r['group'] for r in rows})} passages, "
              f"{sum(r['label'] for r in rows)} not supported")
