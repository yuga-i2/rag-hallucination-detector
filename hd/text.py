"""Turn a (source, answer) pair into (evidence, sentence) pairs."""
import re

from hd import config


def sentences(text: str) -> list[tuple[int, int, str]]:
    """Split into (start, end, sentence). Offsets let us match labelled spans."""
    pattern = r"\S.*?(?:[.!?](?=\s|$)|\n|$)"
    return [(m.start(), m.end(), m.group().strip())
            for m in re.finditer(pattern, text) if m.group().strip()]


def windows(source: str) -> list[str]:
    words = source.split()
    out = []
    for i in range(0, max(len(words), 1), config.STRIDE_WORDS):
        out.append(" ".join(words[i:i + config.WINDOW_WORDS]))
        if i + config.WINDOW_WORDS >= len(words):
            break
    return out


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))


def evidence(source_windows: list[str], sentence: str) -> str:
    """Keep the windows sharing most words with the sentence, in source order."""
    want = _tokens(sentence)
    ranked = sorted(range(len(source_windows)),
                    key=lambda i: -len(want & _tokens(source_windows[i])))
    return " ".join(source_windows[i] for i in sorted(ranked[:config.TOP_WINDOWS]))


def make_pairs(source: str, answer: str):
    """Return (pairs, cut) where cut is True if sentences were dropped."""
    wins = windows(source)
    sents = [s for _, _, s in sentences(answer)]
    cut = len(sents) > config.MAX_SENTENCES
    return [(evidence(wins, s), s) for s in sents[:config.MAX_SENTENCES]], cut
