"""How a human mouth says the beeps.

The beeps are the real language, so any consistent mouth version is correct. This one is mechanical:
each letter has one sound. A long beep is a glide in the mouth (ai, ei, au, oi), not a longer vowel, because
English speakers can't hear vowel length.

The respelling is for English readers, one hyphenated chunk per syllable:
    baichi -> bai-chee      puchai -> poo-chai      tiku -> tee-koo      teiku -> tay-koo
"""

from .lexicon import CONTOURS, Phoneme, phonology

IPA = {
    "p": "p", "t": "t", "k": "k", "ch": "tʃ", "f": "f", "s": "s", "h": "h", "sh": "ʃ",
    "b": "b", "d": "d", "g": "ɡ", "j": "dʒ", "m": "m", "n": "n", "l": "l", "r": "r",
    "a": "a", "i": "i", "u": "u", "o": "o", "ai": "aɪ", "ei": "eɪ", "au": "aʊ", "oi": "ɔɪ",
}  # fmt: skip
VOWEL_SPELLING = {"a": "ah", "i": "ee", "u": "oo", "o": "oh", "ai": "ai", "ei": "ay", "au": "ow", "oi": "oy"}
LIKE = {
    "a": "a in father", "i": "ee in see", "u": "oo in food", "o": "o in go, without sliding into w",
    "ai": "ai in Thai, or eye", "ei": "ay in say", "au": "ow in cow", "oi": "oy in boy",
    "ch": "ch in chip", "sh": "sh in ship", "j": "j in jam", "g": "g in go, never as in gem",
    "r": "a trilled r, as in Spanish perro (a trill is a warble; a single tap will do)", "h": "h in hat",
}  # fmt: skip


def syllables(word: str) -> list[tuple[str, str]]:
    """(consonant, vowel) pairs; the consonant is "" for a word that starts with a vowel."""
    out, consonant = [], ""
    for p in phonology().split(word):
        if p.kind == "C":
            consonant = p.letters
        else:
            out.append((consonant, p.letters))
            consonant = ""
    return out


def respell(word: str) -> str:
    chunks = []
    for consonant, vowel in syllables(word):
        # "gee" would read as in "geek" or "gem"; "ghee" can only be hard.
        onset = "gh" if consonant == "g" and vowel == "i" else consonant
        chunks.append(onset + VOWEL_SPELLING[vowel])
    return "-".join(chunks)


def ipa(word: str) -> str:
    return "/" + ".".join(IPA[c] + IPA[v] if c else IPA[v] for c, v in syllables(word)) + "/"


def guide() -> list[tuple[str, str, str, str]]:
    """(letters, IPA, respelling, explanation) for each of the 24 beeps."""
    return [
        (
            p.letters,
            IPA[p.letters],
            VOWEL_SPELLING.get(p.letters, p.letters),
            LIKE.get(p.letters, "as in English"),
        )
        for p in phonology().phonemes
    ]


# The perform register: making the beeps themselves with a human mouth, the way whistled languages work.
SOURCE = {"pure": "whistle", "buzzy": "hum", "noisy": "hiss"}
ARROW = {"flat": "→", "rise": "↗", "fall": "↘", "warble": "∿"}
HOW = {
    "pure": {
        "flat": "whistle one steady note", "rise": "whistle, sliding up", "fall": "whistle, sliding down",
        "warble": "whistle, wobbling up and down fast",
    },
    "buzzy": {
        "flat": "hum with lips closed, one steady note", "rise": "hum, sliding up", "fall": "hum, sliding down",
        "warble": "hum, wobbling, or a lip trill",
    },
    "noisy": {
        "flat": "hiss sss, steady", "rise": "hiss from shh to sss", "fall": "hiss from sss to shh",
        "warble": "hiss sss-shh-sss-shh fast",
    },
}  # fmt: skip


def perform(p: Phoneme) -> str:
    """Notation for one beep: the sound to make and its contour. CAPITALS mean hold it."""
    timbre, length = p.manner_name.split()
    word = SOURCE[timbre].upper() if length == "long" else SOURCE[timbre]
    return word + ARROW[CONTOURS[p.contour]]


def perform_word(word: str) -> str:
    return " ".join(perform(p) for p in phonology().split(word))


def perform_guide() -> list[tuple[str, str, str]]:
    """(letters, notation, instruction) for each beep."""
    rows = []
    for p in phonology().phonemes:
        timbre, length = p.manner_name.split()
        timing = "about a tenth of a second" if length == "short" else "held, about a quarter second"
        rows.append((p.letters, perform(p), f"{HOW[timbre][CONTOURS[p.contour]]}; {timing}"))
    return rows
