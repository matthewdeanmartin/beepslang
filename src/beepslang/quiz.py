"""Listening quiz: are these two beeps the same? Finds the contrasts people can't hear."""

import json
import random
import time
from collections import Counter
from pathlib import Path

import numpy as np

from .lexicon import phonology
from .player import play
from .synth import beep, silence, voice


def pick_pairs(count: int, seed: int | None = None) -> list[tuple[str, str]]:
    """Half identical pairs, half different, favouring the ones we expect to be hardest."""
    rng = random.Random(seed)
    phon = phonology()
    different = [(a, b) for a in phon.phonemes for b in phon.phonemes if a != b]
    weights = [1 / phon.distance(a, b) ** 3 for a, b in different]
    pairs = rng.choices(different, weights, k=count // 2)
    pairs += [(p, p) for p in rng.choices(phon.phonemes, k=count - len(pairs))]
    rng.shuffle(pairs)
    return [(a.letters, b.letters) for a, b in pairs]


def summarize(results: list[dict]) -> str:
    wrong = [r for r in results if r["said_same"] != (r["a"] == r["b"])]
    missed = Counter(" / ".join(sorted((r["a"], r["b"]))) for r in wrong if r["a"] != r["b"])
    lines = [f"{len(results) - len(wrong)} of {len(results)} right."]
    if missed:
        lines.append("Different beeps that sounded the same:")
        lines += [f"  {pair}  x{n}" for pair, n in missed.most_common()]
        lines.append(
            "If a pair keeps showing up, lower its number under [distance] in phonology.toml and recoin."
        )
    return "\n".join(lines)


def run(count: int, seed: int | None, voice_name: str, log: Path) -> None:
    v = voice(voice_name)
    by_letters = phonology().by_letters
    results = []
    print("You'll hear two beeps. Type s for same, d for different, Enter to replay, q to quit.\n")
    for number, (a, b) in enumerate(pick_pairs(count, seed), 1):
        pad = silence(0.1, v)
        sound = np.concatenate([pad, beep(by_letters[a], v), silence(0.5, v), beep(by_letters[b], v), pad])
        reply = ""
        while reply not in ("s", "d", "q"):
            play(sound, voice_name)
            reply = input(f"{number}/{count} same or different? ").strip().lower()
        if reply == "q":
            break
        results.append({"a": a, "b": b, "said_same": reply == "s", "voice": voice_name, "at": time.time()})
        print("  right" if (reply == "s") == (a == b) else f"  wrong: {a}, {b}")
    if results:
        with log.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in results)
        print("\n" + summarize(results) + f"\nSaved to {log}.")
