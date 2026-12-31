"""Fine-tune a small transformer on sentence pairs: python -m hd.train [--quick]"""
import argparse
import json
import time

import torch
from torch.utils.data import DataLoader
from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                          get_linear_schedule_with_warmup, set_seed)

from hd import config
from hd.data import load_splits
from hd.text import evidence, sentences, windows


def sentence_examples(rows: list[dict]) -> list[tuple[str, str, int]]:
    """A sentence is unsupported (0) if it overlaps a labelled span, else 1."""
    out = []
    for row in rows:
        wins = windows(row["source"])
        for start, end, sent in sentences(row["answer"]):
            bad = any(s < end and e > start for s, e, _ in row["spans"])
            out.append((evidence(wins, sent), sent, int(not bad)))
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true")
    p.add_argument("--base", default=config.BASE_MODEL)
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--lr", type=float, default=2e-5)
    args = p.parse_args()
    if args.quick:
        args.epochs = 1
    set_seed(config.SEED)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    splits = load_splits(args.quick)
    train, val = sentence_examples(splits["train"]), sentence_examples(splits["val"])
    tok = AutoTokenizer.from_pretrained(args.base)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.base, num_labels=2, id2label={0: "unsupported", 1: "supported"},
        label2id={"unsupported": 0, "supported": 1}).to(device)

    cut = sum(len(tok(a, b)["input_ids"]) > config.MAX_LENGTH for a, b, _ in train + val)
    print(f"train pairs={len(train)} val pairs={len(val)} cut off={cut}")

    def collate(batch):
        a, b, y = zip(*batch)
        enc = tok(list(a), list(b), padding=True, truncation=True,
                  max_length=config.MAX_LENGTH, return_tensors="pt")
        enc["labels"] = torch.tensor(y)
        return enc

    loader = DataLoader(train, batch_size=args.batch, shuffle=True, collate_fn=collate,
                        generator=torch.Generator().manual_seed(config.SEED))
    val_loader = DataLoader(val, batch_size=args.batch, collate_fn=collate)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    steps = len(loader) * args.epochs
    sched = get_linear_schedule_with_warmup(opt, steps // 10, steps)
    scaler = torch.amp.GradScaler(device, enabled=device == "cuda")

    best = float("inf")
    out = config.artifacts_dir(args.quick) / "model"
    for epoch in range(args.epochs):
        model.train()
        for batch in loader:
            batch = batch.to(device)
            with torch.autocast(device, enabled=device == "cuda"):
                loss = model(**batch).loss
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            opt.zero_grad()
        model.eval()
        with torch.no_grad():
            val_loss = sum(model(**b.to(device)).loss.item() for b in val_loader) / len(val_loader)
        print(f"epoch {epoch + 1}: val loss {val_loss:.4f}")
        if val_loss < best:  # keep the best epoch
            best = val_loss
            model.save_pretrained(out)
            tok.save_pretrained(out)
            info = {"version": f"finetuned:{args.base}:{time.strftime('%Y%m%d-%H%M%S')}",
                    "seed": config.SEED, "epoch": epoch + 1, "val_loss": val_loss,
                    "quick": args.quick, "train_pairs": len(train), "cut_off_pairs": cut}
            (out / "train_info.json").write_text(json.dumps(info, indent=2))
    print("saved", out)


if __name__ == "__main__":
    main()
