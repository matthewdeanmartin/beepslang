"""Reading text, parsing it, and checking grammar.

Text comes in three notations, all equivalent:
  letters  tiku ...            what people read and type (Arabic numerals are allowed)
  digits   12-52-13-53 ...     the same beeps as numbers, manner then contour
  keys     robot AGT move.     dictionary keys. Use this to store text: it survives recoining.
Names are capitalised and have three or more syllables in letters; in keys they are written =Matiju.
"""

import re
from dataclasses import dataclass, field
from functools import lru_cache
from math import prod

from lark import Lark, Token, Tree
from lark.exceptions import UnexpectedEOF, UnexpectedInput
from lark.lexer import Lexer
from lark.parsers.earley_forest import SymbolNode
from lark.visitors import CollapseAmbiguities

from .lexicon import Lexeme, lexicon, phonology, read_data
from .spelling import suggest

TOKEN = re.compile(r"-?\d+(?:\.\d+)?(?![\d-])|[^\s,.]+|[,.]")
MAX_READINGS = 200  # past this, only the preferred reading is checked
NUMERAL = re.compile(r"-?\d+(\.\d+)?")
CLASS_NAMES = {
    "NOUN": "a noun", "VERB": "a verb", "NAME": "a name", "COMMA": "a comma", "CASE": "a case word (AGT, UND, ...)",
    "AUX": "an auxiliary (NOT, DONE, ...)", "MOOD": "a mood word (Q, DO, ...)", "EVID": "an evidence word",
    "DIGIT": "a digit", "MATHOP": "a math operator", "SUBORD": "a clause linker (IF, BECAUSE, ...)",
    "CCONJ": "a clause joiner (THEN, BUT, ...)", "NCONJ": "a noun joiner (AND, OR, XOR)", "QUANT": "a quantifier",
    "PRON": "a pronoun", "DEM": "a pointer word (THIS, THAT)",
}  # fmt: skip


@dataclass(frozen=True)
class Word:
    cls: str  # the grammar terminal
    form: str  # letters, or "," for a comma
    lexeme: Lexeme | None = None

    @property
    def key(self) -> str:
        return self.lexeme.key if self.lexeme else f"={self.form}" if self.cls == "NAME" else self.form

    @property
    def digits(self) -> str:
        return self.form if self.cls == "COMMA" else phonology().to_digits(self.form)


class SpellingError(ValueError):
    def __init__(self, word: str, reason: str, suggestions: list[str]):
        self.word, self.suggestions = word, suggestions
        hint = f" Did you mean {', '.join(suggestions)}?" if suggestions else ""
        super().__init__(f"{word}: {reason}.{hint}")


class GrammarError(ValueError):
    def __init__(self, message: str, position: int):
        self.position = position
        super().__init__(message)


def _of(lexeme: Lexeme) -> Word:
    return Word(lexeme.cls, lexeme.form, lexeme)


def _numeral(text: str) -> list[Word]:
    keys = ["NEGATIVE" if c == "-" else "POINT" if c == "." else f"D{c}" for c in text]
    return [_of(lexicon().by_key[k]) for k in keys]


def _name(text: str) -> Word:
    try:
        phonemes = phonology().split(text)
    except ValueError as e:
        raise SpellingError(text, f"not a pronounceable name ({e})", []) from None
    if sum(p.kind == "V" for p in phonemes) < 3:
        raise SpellingError(
            text, "a name needs three or more syllables, so it can't be mistaken for a word", []
        )
    return Word("NAME", text.capitalize())


def _read_word(text: str, keys: bool) -> Word:
    if keys:
        if text.startswith("="):
            return _name(text[1:])
        if text in lexicon().by_key:
            return _of(lexicon().by_key[text])
        raise SpellingError(text, "not a dictionary key", [x.key for x in lexicon().lookup(text)[:3]])
    if re.fullmatch(r"\d\d(-\d\d)+", text):
        try:
            text = phonology().from_digits(text)
        except ValueError as e:
            raise SpellingError(text, str(e), []) from None
    if text.lower() in lexicon().by_form:
        return _of(lexicon().by_form[text.lower()])
    try:
        syllables = sum(p.kind == "V" for p in phonology().split(text))
    except ValueError as e:
        raise SpellingError(text, str(e), suggest(text)) from None
    if syllables >= 3:
        return _name(text)
    raise SpellingError(text, "no such word", suggest(text))


def read(text: str, keys: bool = False) -> list[list[Word]]:
    """Split text into sentences of words. Raises SpellingError on the first bad word."""
    sentences: list[list[Word]] = [[]]
    for item in TOKEN.findall(text):
        if item == ".":
            sentences.append([])
        elif item == ",":
            sentences[-1].append(Word("COMMA", ","))
        elif NUMERAL.fullmatch(item):
            sentences[-1] += _numeral(item)
        else:
            sentences[-1].append(_read_word(item, keys))
    return [s for s in sentences if s]


def misspellings(text: str, keys: bool = False) -> list[SpellingError]:
    """Every bad word, rather than just the first."""
    out = []
    for item in TOKEN.findall(text):
        if item not in (",", ".") and not NUMERAL.fullmatch(item):
            try:
                _read_word(item, keys)
            except SpellingError as e:
                out.append(e)
    return out


def write(sentences: list[list[Word]], script: str = "letters") -> str:
    """Words back to text, in "letters", "digits" or "keys"."""
    attribute = {"letters": "form", "digits": "digits", "keys": "key"}[script]
    return " ".join(" ".join(getattr(w, attribute) for w in s).replace(" ,", ",") + "." for s in sentences)


class _WordLexer(Lexer):
    def __init__(self, lexer_conf):
        pass

    def lex(self, data):
        for i, word in enumerate(data):
            yield Token(word.cls, word.key, start_pos=i)


@lru_cache
def parser(ambiguity: str = "resolve") -> Lark:
    return Lark(
        read_data("grammar.lark"),
        parser="earley",
        lexer=_WordLexer,
        ambiguity=ambiguity,
        maybe_placeholders=False,
    )


def parse(sentence: list[Word]) -> Tree:
    """The preferred reading of one sentence. Raises GrammarError."""
    if not sentence:
        raise GrammarError("empty sentence", 0)
    try:
        return parser().parse(sentence)
    except UnexpectedInput as e:
        at_end = isinstance(e, UnexpectedEOF)
        position = len(sentence) if at_end else e.token.start_pos
        expected = sorted({CLASS_NAMES.get(str(t), str(t)) for t in e.expected})
        where = "the sentence stops too early" if at_end else f"{sentence[position].key} can't go here"
        hint = f"; expected {' or '.join(expected)}" if 0 < len(expected) <= 8 else ""
        raise GrammarError(f"word {position + 1}: {where}{hint}", position) from None


def readings(sentence: list[Word]) -> int:
    """How many different parses the sentence has."""
    memo: dict[int, int] = {}

    def count(node) -> int:
        if not isinstance(node, SymbolNode):
            return 1
        if id(node) not in memo:
            memo[id(node)] = sum(
                prod(count(c) for c in packed.children if c is not None) for packed in node.children
            )
        return memo[id(node)]

    return count(parser("forest").parse(sentence))


@dataclass
class Report:
    sentence: list[Word]
    tree: Tree | None = None
    readings: int = 0
    problems: list[str] = field(default_factory=list)


def check(sentence: list[Word]) -> Report:
    """Parse, then check that each verb gets arguments it can use."""
    report = Report(sentence)
    try:
        report.tree = parse(sentence)
    except GrammarError as e:
        report.problems.append(str(e))
        return report
    report.readings = readings(sentence)
    report.problems = _check_tree(report.tree)
    if report.problems and 1 < report.readings <= MAX_READINGS:
        # The parser's favourite reading makes no sense, so see whether another one does.
        for tree in CollapseAmbiguities().transform(parser("explicit").parse(sentence)):
            if not _check_tree(tree):
                report.tree, report.problems = tree, []
                break
    return report


def _check_tree(tree: Tree) -> list[str]:
    clauses = tree.find_pred(lambda t: t.data in ("main", "clause"))
    return [problem for clause in clauses for problem in _check_clause(clause)]


def _check_clause(clause: Tree) -> list[str]:
    problems = []
    args = [c for c in clause.children if isinstance(c, Tree) and c.data == "arg"]
    cases = [a.children[-1].value for a in args if isinstance(a.children[-1], Token)]
    has_quote = len(cases) < len(args)
    predicate = clause.children[-1]
    verbs = [
        lexicon().by_key[t.value] for t in predicate.children if isinstance(t, Token) and t.type == "VERB"
    ]
    frames = {v.frame for v in verbs}
    name = " ".join(v.key for v in verbs) or "COP"
    for case in ("AGT", "UND"):
        if cases.count(case) > 1:
            problems.append(f"{name}: two {case} arguments; join them with AND")
    if "UND" in cases and frames == {"a"}:
        problems.append(f"{name}: is something its agent does alone, so it takes no UND")
    if "AGT" in cases and not verbs:
        problems.append("COP: nobody is acting, so use TOP or UND instead of AGT")
    if has_quote and "q" not in frames:
        problems.append(f"{name}: can't take a QUOT clause")
    return problems
