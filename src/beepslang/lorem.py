"""Lorem ipsum: random sentences generated from the parser's own grammar rules."""

import random
from collections import defaultdict
from functools import lru_cache
from math import inf

from .lexicon import lexicon, phonology
from .syntax import Word, _name, _of, check, parser

MAX_DEPTH = 14


@lru_cache
def _rules() -> tuple[dict, dict]:
    """Expansions of each rule, and the least depth needed to finish each one."""
    rules = defaultdict(list)
    for rule in parser().rules:
        rules[rule.origin.name].append([(s.name, s.is_term) for s in rule.expansion])
    depth = dict.fromkeys(rules, inf)

    def cost(expansion):
        return max((0 if term else depth[name] for name, term in expansion), default=0)

    while True:
        updated = {name: 1 + min(map(cost, options)) for name, options in rules.items()}
        if updated == depth:
            return dict(rules), depth
        depth = updated


def _word(cls: str, rng: random.Random) -> Word:
    if cls == "COMMA":
        return Word("COMMA", ",")
    if cls == "NAME":
        by_kind = {k: [p.letters for p in phonology().phonemes if p.kind == k] for k in "CV"}
        return _name("".join(rng.choice(by_kind[k]) for k in "CVCVCV"))
    return _of(rng.choice(lexicon().of_class(cls)))


def _expand(name: str, rng: random.Random, budget: int) -> list[Word]:
    rules, depth = _rules()
    options = rules[name]
    costs = [max((0 if term else depth[n] for n, term in e), default=0) for e in options]
    # Prefer short expansions, and only allow ones that can finish within the remaining depth.
    floor = min(costs)
    weights = [0.45 ** len(e) if c <= max(budget, floor) else 0 for e, c in zip(options, costs)]
    out = []
    for child, is_term in rng.choices(options, weights)[0]:
        out += [_word(child, rng)] if is_term else _expand(child, rng, budget - 1)
    return out


def lorem(count: int = 5, seed: int | None = None, shortest: int = 4, longest: int = 14) -> list[list[Word]]:
    """Random sentences that pass the grammar checker. The same seed gives the same text."""
    rng = random.Random(seed)
    out = []
    while len(out) < count:
        sentence = _expand("statement", rng, MAX_DEPTH)
        if shortest <= len(sentence) <= longest and not check(sentence).problems:
            out.append(sentence)
    return out
