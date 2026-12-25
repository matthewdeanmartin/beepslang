# beepslang

[Product page](https://matthewdeanmartin.github.io/beepslang/)

A language that could be used by robots, androids, or other sentient machines without proper voice synthesis.

It is an engineered language for 2026: robots, the internet, numbers, logic, language models, and some of the
human world. People are meant to be able to learn it by ear.

- **24 beeps**: 6 manners (noisy, buzzy or pure; short or long) times 4 contours (flat, rise, fall, warble).
  No tones. Pitch is relative, and how high a beep is never matters.
- **Two scripts, one language**: letters (`baichi`) and digits (`31-61-14-52`) spell the same beeps.
- **At most 750 words**, so each one covers a lot of ground.
- **Analytic**: words never change shape. Grammar words do the work.
- **Verb-final, modifiers first**, with a case word after every argument.
- **Grammar words never look like content words.** Grammar words have one syllable or start with a vowel, content
  words have two syllables and start with a consonant, and names have three or more.

## Try it

    uv sync
    uv run beepslang lookup robot
    uv run beepslang gloss -k "robot AGT file UND delete DONE." --free "The robot deleted the file."
    uv run beepslang say -k "robot AGT file UND delete DONE."
    uv run beepslang check -k --tree "red REL light MANY UND shine ONGOING."
    uv run beepslang lorem --seed 7
    uv run beepslang quiz

`-k` means the text is written in dictionary keys instead of beep letters. Keep anything you want to keep in keys:
they stay the same when the words are recoined.

## Change how it sounds

Word forms are generated. The same data files always give the same words.

| To change | Edit | Then |
|---|---|---|
| One ugly word | nothing | `uv run beepslang reroll robot` |
| All the words | `seed`, shapes or weights in `coining.toml` | `uv run beepslang coin` |
| Which beeps count as alike | `[distance]` in `phonology.toml` | `uv run beepslang coin` |
| The sound of the voice | `voices.toml` | nothing |
| Words and meanings | `content_words.toml`, `function_words.toml` | `uv run beepslang coin` |

`coin --seed 5` previews another seed without saving it. Rerolls and new words never disturb the other words:
`coinlog.txt` remembers the order words were coined in. `coin --fresh` forgets that history and starts over.
These files are in `src/beepslang/data`; `forms.toml` and `coinlog.txt` are generated.

## Grammar in one minute

| Pattern | Example | Meaning |
|---|---|---|
| doer AGT, thing UND, verb | `robot AGT file UND delete DONE` | The robot deleted the file |
| no doer: it just happens | `port UND open DONE` | The door opened |
| add a doer to any state: cause it | `robot AGT port UND open DONE` | The robot opened the door |
| describe a noun: clause REL noun | `red REL light` | red light |
| math: both operands, then the operator | `2 SEP 3 PLUS UND 5 COP` | 2 + 3 = 5 |
| condition first | `N UND prime IF, N UND 1 THAN greater` | If n is prime, n is greater than 1 |
| how you know, at the end | `computer UND dead TOLD` | The server is down, I'm told |

The full grammar is `grammar.lark`. It is allowed to be ambiguous; `check` reports how many readings a sentence has.

`beepslang relex` guards against English in disguise. It scores how much our glosses read like their English
translations, next to glosses of a few Mandarin, Japanese and Toki Pona sentences.

## Development

`make test`, `make lint`, `make format`. Developed on Python 3.15 and kept compatible with 3.14, which is what
Pyodide runs, because the plan is an Angular site that runs this package in the browser.
