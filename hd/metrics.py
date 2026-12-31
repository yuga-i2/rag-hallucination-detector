"""Precision, recall and F1 with 'not supported' (label 1) as the positive class."""


def prf(labels: list[int], preds: list[int]) -> dict:
    tp = sum(y == 1 and p == 1 for y, p in zip(labels, preds))
    fp = sum(y == 0 and p == 1 for y, p in zip(labels, preds))
    fn = sum(y == 1 and p == 0 for y, p in zip(labels, preds))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def best_threshold(labels: list[int], support: list[float]) -> float:
    """Maximise F1. Call this with validation data only."""
    values = sorted(set(support))
    candidates = [(a + b) / 2 for a, b in zip(values, values[1:])] or values
    return max(
        candidates,
        key=lambda threshold: prf(
            labels, [int(score < threshold) for score in support]
        )["f1"],
    )
