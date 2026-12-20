"""Interlinear glosses: several aligned lines per sentence."""

from html import escape

from .pronounce import respell
from .syntax import Word

TIERS = {
    "digits": lambda w: w.digits,
    "letters": lambda w: w.form,
    "say": lambda w: w.form if w.cls == "COMMA" else respell(w.form),
    "gloss": lambda w: w.key.removeprefix("="),
    "class": lambda w: "" if w.cls == "COMMA" else w.cls.lower(),
    "meaning": lambda w: (
        w.lexeme.meaning.split(",")[0].split("|")[0].split(":")[0].strip() if w.lexeme else ""
    ),
}
DEFAULT_TIERS = ("digits", "letters", "gloss", "class")


def gloss_rows(sentence: list[Word], tiers=DEFAULT_TIERS) -> list[list[str]]:
    return [[TIERS[t](w) for w in sentence] for t in tiers]


def gloss_text(sentence: list[Word], tiers=DEFAULT_TIERS, free: str = "", width: int = 100) -> str:
    """Plain text, wrapped so that the lines stay aligned."""
    rows = gloss_rows(sentence, tiers)
    widths = [max(map(len, column)) for column in zip(*rows)]
    blocks, start = [], 0
    while start < len(widths):
        end, used = start + 1, widths[start]
        while end < len(widths) and used + 2 + widths[end] <= width:
            used += 2 + widths[end]
            end += 1
        lines = (
            "  ".join(c.ljust(w) for c, w in zip(row[start:end], widths[start:end])).rstrip() for row in rows
        )
        blocks.append("\n".join(lines))
        start = end
    return "\n\n".join(blocks) + (f"\n'{free}'" if free else "")


def gloss_html(sentence: list[Word], tiers=DEFAULT_TIERS, free: str = "") -> str:
    columns = "".join(
        '<span class="word">'
        + "".join(
            f'<span class="{tier}">{escape(cell) or "&nbsp;"}</span>' for tier, cell in zip(tiers, column)
        )
        + "</span>"
        for column in zip(*gloss_rows(sentence, tiers))
    )
    translation = f'<p class="free">{escape(free)}</p>' if free else ""
    return f'<div class="gloss">{columns}{translation}</div>'
