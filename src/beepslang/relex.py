"""Relex detector: how much does a word-by-word gloss already read like the English translation?

The score is 2 * (longest run of shared words in the same order) / (words in gloss + words in English):
1.0 means the language is English in disguise. It is a smoke alarm, not a proof.
"""

import re

from .lexicon import load_toml
from .syntax import read

IRREGULAR = {
    "me": "i", "my": "i", "your": "you", "is": "be", "are": "be", "am": "be", "was": "be", "were": "be",
    "those": "that", "these": "this", "did": "do", "does": "do", "ran": "run", "found": "find", "made": "make",
    "wrote": "write", "said": "say", "knew": "know", "thought": "think", "sent": "send", "told": "tell",
}  # fmt: skip


def _stem(word: str) -> str:
    word = IRREGULAR.get(word, word)
    for suffix in ("ing", "ed", "es", "s", "e"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word.removesuffix(suffix)
    return word


def _words(text: str) -> list[str]:
    return [_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower().replace("_", " "))]


def englishness(gloss: str, english: str) -> float:
    a, b = _words(gloss), _words(english)
    row = [0] * (len(b) + 1)
    for x in a:
        previous, row = row, [0]
        for j, y in enumerate(b, 1):
            row.append(previous[j - 1] + 1 if x == y else max(previous[j], row[-1]))
    return 2 * row[-1] / (len(a) + len(b)) if a or b else 0.0


def examples() -> list[dict]:
    """The corpus: {"keys": ..., "en": ...}."""
    return load_toml("corpus.toml")["example"]


def scores() -> dict[str, float]:
    """Mean score of beepslang and of each comparison language in corpus.toml."""

    def mean(pairs):
        return sum(englishness(g, e) for g, e in pairs) / len(pairs)

    def plain(keys):  # numerals stay whole, names lose their marker
        read(keys, keys=True)  # fail loudly if the corpus uses a word that doesn't exist
        return keys.replace("=", "")

    out = {"beepslang": mean([(plain(x["keys"]), x["en"]) for x in examples()])}
    for name, pairs in load_toml("corpus.toml")["compare"].items():
        out[name] = mean(pairs)
    return out
