def decide(support: float, threshold: float) -> tuple[str, float]:
    """Confidence is the distance from the threshold mapped to 0.5-1.0.

    It is NOT a calibrated probability.
    """
    if support >= threshold:
        margin = (support - threshold) / max(1 - threshold, 1e-9)
        return "Supported", 0.5 + 0.5 * min(margin, 1.0)
    margin = (threshold - support) / max(threshold, 1e-9)
    return "Not supported", 0.5 + 0.5 * min(margin, 1.0)
