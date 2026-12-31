"""Tune on validation, report on test: python -m hd.evaluate [--quick]"""
import argparse
import json
import time
from collections import Counter

from hd import config, db
from hd.data import load_splits
from hd.metrics import best_threshold, prf
from hd.scorers import DEVICE, build_scorer

START, END = "<!-- RESULTS START -->", "<!-- RESULTS END -->"


def run(scorer, rows):
    scores, cuts, seconds = [], [], []
    scorer.score("warm up.", "warm up.")
    for row in rows:  # one answer at a time, like the API
        t0 = time.perf_counter()
        support, cut = scorer.score(row["source"], row["answer"])
        seconds.append(time.perf_counter() - t0)
        scores.append(support)
        cuts.append(cut)
    return scores, cuts, 1000 * sum(seconds) / len(seconds)


def error_report(name, rows, preds, scores, cuts) -> str:
    wrong = [i for i, r in enumerate(rows) if preds[i] != r["label"]]
    out = [f"## {name}", f"Mistakes: {len(wrong)} of {len(rows)}", "",
           "| Task | Mistakes | Total |", "|---|---|---|"]
    total, bad = Counter(r["task"] for r in rows), Counter(rows[i]["task"] for i in wrong)
    out += [f"| {t} | {bad[t]} | {total[t]} |" for t in sorted(total)]
    missed = Counter(s[2] for i in wrong if rows[i]["label"] for s in rows[i]["spans"])
    out += ["", f"Span types in missed hallucinations: {dict(missed)}",
            f"Mistakes on cut-off inputs: {sum(cuts[i] for i in wrong)}", ""]
    for kind, label in (("False alarm", 0), ("Missed hallucination", 1)):
        # most confident mistakes first
        picks = sorted((i for i in wrong if rows[i]["label"] == label),
                       key=lambda i: scores[i], reverse=bool(label))[:3]
        for i in picks:
            r = rows[i]
            marked = [r["answer"][a:b] for a, b, _ in r["spans"]]
            out += [f"### {kind}: response {r['id']} ({r['task']}, score {scores[i]:.3f})",
                    f"**Source (first 600 chars):** {r['source'][:600]!r}", "",
                    f"**Answer:** {r['answer'][:900]!r}", "",
                    f"**Annotated spans:** {marked}", ""]
    return "\n".join(out)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true")
    p.add_argument("--methods", nargs="+", default=["similarity", "nli", "finetuned"])
    args = p.parse_args()
    art = config.artifacts_dir(args.quick)
    art.mkdir(parents=True, exist_ok=True)
    reports = config.ROOT / ("reports-quick" if args.quick else "reports")
    reports.mkdir(exist_ok=True)
    splits = load_splits(args.quick)
    val, test = splits["val"], splits["test"]

    settings, errors = {}, ["# Error analysis (test set)", ""]
    table = [f"Device: {DEVICE}. Test answers: {len(test)}. Positive class: not supported.", "",
             "| Method | Precision | Recall | F1 | ms/answer | Cut off (test) | Threshold |",
             "|---|---|---|---|---|---|---|"]
    db.init()
    for name in args.methods:
        scorer = build_scorer(name, art)
        val_scores, _, _ = run(scorer, val)
        threshold = best_threshold([r["label"] for r in val], val_scores)
        scores, cuts, ms = run(scorer, test)
        preds = [int(s < threshold) for s in scores]
        m = prf([r["label"] for r in test], preds)
        settings[name] = {"threshold": threshold, "version": scorer.version,
                          "val_f1": prf([r["label"] for r in val],
                                        [int(s < threshold) for s in val_scores])["f1"]}
        db.save_eval(scorer.version, "test", len(test), args.quick, sum(cuts),
                     {**m, "ms_per_answer": ms, "threshold": threshold})
        table.append(f"| {name} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} "
                     f"| {ms:.1f} | {sum(cuts)} | {threshold:.3f} |")
        errors.append(error_report(name, test, preds, scores, cuts))
        print(table[-1])

    # the served method is picked by validation F1, never by test results
    settings["default"] = max(args.methods, key=lambda n: settings[n]["val_f1"])
    (art / "thresholds.json").write_text(json.dumps(settings, indent=2))
    (reports / "results.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    (reports / "errors.md").write_text("\n".join(errors), encoding="utf-8")
    readme = config.ROOT / "README.md"
    if not args.quick and len(args.methods) == 3 and readme.exists():
        text = readme.read_text(encoding="utf-8")
        head, rest = text.split(START)
        tail = rest.split(END)[1]
        readme.write_text(head + START + "\n" + "\n".join(table) + "\n" + END + tail,
                          encoding="utf-8")
    print("wrote", reports)


if __name__ == "__main__":
    main()
