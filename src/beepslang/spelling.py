"""Spelling suggestions, ranked by how alike the beeps sound rather than how alike the letters look."""

import re

from .lexicon import Phoneme, lexicon, phonology

INSERT_OR_DELETE = 0.9


def _beeps(text: str) -> list[Phoneme]:
    """As many phonemes as can be found; tolerates letters the language doesn't have."""
    known = phonology().by_letters
    pattern = "|".join(sorted(known, key=len, reverse=True))
    return [known[m] for m in re.findall(pattern, text.lower())]


def sound_distance(a: list[Phoneme], b: list[Phoneme]) -> float:
    row = [j * INSERT_OR_DELETE for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        previous, row = row, [i * INSERT_OR_DELETE]
        for j, y in enumerate(b, 1):
            row.append(
                min(
                    previous[j] + INSERT_OR_DELETE,
                    row[-1] + INSERT_OR_DELETE,
                    previous[j - 1] + phonology().distance(x, y),
                )
            )
    return row[-1]


def suggest(text: str, limit: int = 3, cutoff: float = 1.5) -> list[str]:
    beeps = _beeps(text)
    scored = sorted((sound_distance(beeps, phonology().split(x.form)), x.form) for x in lexicon().lexemes)
    return [form for distance, form in scored[:limit] if distance <= cutoff]
