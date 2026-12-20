"""Phonemes, word lists and the coined forms, loaded from the data files."""

import tomllib
from dataclasses import dataclass, replace
from functools import cached_property, lru_cache
from importlib.resources import files

MAX_LEXEMES = 750
CONTOURS = ("flat", "rise", "fall", "warble")


def read_data(name: str) -> str:
    return files("beepslang").joinpath("data", name).read_text(encoding="utf-8")


def load_toml(name: str) -> dict:
    return tomllib.loads(read_data(name))


@dataclass(frozen=True)
class Phoneme:
    letters: str
    manner: int  # 0-5
    contour: int  # index into CONTOURS
    manner_name: str
    kind: str  # C or V

    @property
    def digits(self) -> str:
        return f"{self.manner + 1}{self.contour + 1}"


class Phonology:
    def __init__(self, spec: dict):
        self.phonemes = [
            Phoneme(letters, m, c, manner["name"], manner["kind"])
            for m, manner in enumerate(spec["manner"])
            for c, letters in enumerate(manner["letters"])
        ]
        self.by_letters = {p.letters: p for p in self.phonemes}
        self.by_digits = {p.digits: p for p in self.phonemes}
        self._weights = spec["distance"]

    def distance(self, a: Phoneme, b: Phoneme) -> float:
        """0 for the same beep, up to 1 for beeps nobody would confuse."""
        if a == b:
            return 0.0
        (timbre_a, length_a), (timbre_b, length_b) = a.manner_name.split(), b.manner_name.split()
        total = self._weights["timbre"] * (timbre_a != timbre_b)
        total += self._weights["length"] * (length_a != length_b)
        if a.contour != b.contour:
            low, high = sorted((a.contour, b.contour))
            total += self._weights[f"{CONTOURS[low]}_{CONTOURS[high]}"]
        return min(1.0, total)

    @cached_property
    def matrix(self) -> list[list[float]]:
        return [[self.distance(a, b) for b in self.phonemes] for a in self.phonemes]

    def split(self, word: str) -> list[Phoneme]:
        """Letters to phonemes. Raises ValueError unless it is a pronounceable CVCV-style word."""
        text, out = word.lower(), []
        while text:
            for size in (2, 1):
                if text[:size] in self.by_letters:
                    out.append(self.by_letters[text[:size]])
                    text = text[size:]
                    break
            else:
                raise ValueError(f"{word!r}: no beep for {text[0]!r}")
        kinds = "".join(p.kind for p in out)
        if "CC" in kinds or "VV" in kinds or not kinds.endswith("V"):
            raise ValueError(f"{word!r}: consonants and vowels must alternate, ending in a vowel")
        return out

    def to_digits(self, word: str) -> str:
        return "-".join(p.digits for p in self.split(word))

    def from_digits(self, code: str) -> str:
        try:
            return "".join(self.by_digits[d].letters for d in code.split("-"))
        except KeyError as e:
            raise ValueError(f"{code!r}: no beep numbered {e.args[0]}") from None


@dataclass(frozen=True)
class Lexeme:
    key: str
    cls: str  # grammar class such as CASE, or NOUN / VERB
    meaning: str
    domain: str
    frame: str = ""
    core: bool = False
    form: str = ""

    @property
    def is_grammar(self) -> bool:
        return self.cls not in ("NOUN", "VERB")


def load_meanings() -> list[Lexeme]:
    """Every lexeme, without its form, in file order."""
    out = []
    grammar = load_toml("function_words.toml")
    core = set(grammar.pop("core"))
    for cls, words in grammar.items():
        out += [Lexeme(k, cls, m, "grammar", core=k in core) for k, m in words.items()]
    content = load_toml("content_words.toml")
    for domain, words in content["noun"].items():
        out += [Lexeme(k, "NOUN", m, domain) for k, m in words.items()]
    for domain, words in content["verb"].items():
        for k, m in words.items():
            frame, meaning = m.split(":", 1)
            out.append(Lexeme(k, "VERB", meaning.strip(), domain, frame=frame))
    return out


class Lexicon:
    def __init__(self, lexemes: list[Lexeme]):
        self.lexemes = lexemes
        self.by_key = {x.key: x for x in lexemes}
        self.by_form = {x.form: x for x in lexemes}

    def of_class(self, cls: str) -> list[Lexeme]:
        return [x for x in self.lexemes if x.cls == cls]

    def lookup(self, query: str) -> list[Lexeme]:
        """Search keys and forms first, then English meanings."""
        q = query.lower()
        exact = [x for x in self.lexemes if q in (x.key.lower(), x.form)]
        return exact or [x for x in self.lexemes if q in x.meaning.lower()]


@lru_cache
def phonology() -> Phonology:
    return Phonology(load_toml("phonology.toml"))


@lru_cache
def lexicon() -> Lexicon:
    forms = load_toml("forms.toml")["forms"]
    return Lexicon([replace(x, form=forms[x.key]) for x in load_meanings()])
