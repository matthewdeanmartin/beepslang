"""Command line: beepslang COMMAND. Run it from a checkout, since coin and reroll write to the data files."""

import argparse
import sys
from importlib.resources import files
from pathlib import Path

from . import coin as coining
from .gloss import DEFAULT_TIERS, TIERS, gloss_html, gloss_text
from .lexicon import lexicon, load_meanings, load_toml, phonology
from .lorem import lorem
from .pronounce import guide, ipa, perform_guide, perform_word, respell
from .relex import scores
from .syntax import check, misspellings, read, write
from .synth import beep, speak, to_wav, voice

DATA = Path(str(files("beepslang"))) / "data"


def save(log, text):
    for name, content in (("coinlog.txt", coining.render_log(log)), ("forms.toml", text)):
        (DATA / name).write_text(content, encoding="utf-8", newline="\n")


def show_changes(before):
    after = load_toml("forms.toml")["forms"]
    changed = [k for k in after if after[k] != before.get(k)]
    for key in changed[:20]:
        print(f"{key}: {before.get(key, '(new)')} -> {after[key]}")
    print(f"{len(changed)} of {len(after)} words changed")


def cmd_coin(a):
    overrides = {k: v for k, v in (("seed", a.seed), ("candidates", a.candidates)) if v is not None}
    old_log = coining.read_log()
    log = coining.extend_log([] if a.fresh else old_log, load_meanings())
    text = coining.coin_from_data(log, **overrides)
    if a.check:
        if log != old_log or text != (DATA / "forms.toml").read_text(encoding="utf-8"):
            return "forms.toml doesn't match the data files; run `beepslang coin`"
        print("forms.toml is up to date")
    elif overrides:
        print(text, end="")
        print("Preview only. Put the values in coining.toml to keep them.", file=sys.stderr)
    else:
        before = load_toml("forms.toml")["forms"]
        save(log, text)
        show_changes(before)


def cmd_reroll(a):
    groups = {x.key: coining.group_of(x) for x in load_meanings()}
    if missing := [w for w in a.words if w not in groups]:
        return f"not dictionary keys: {', '.join(missing)}"
    log = coining.extend_log(coining.read_log(), load_meanings()) + [(groups[w], w) for w in a.words]
    before = load_toml("forms.toml")["forms"]
    save(log, coining.coin_from_data(log))
    show_changes(before)


def cmd_lookup(a):
    for x in lexicon().lookup(a.query):
        sounds = f"{x.form:8} {phonology().to_digits(x.form):12} {respell(x.form):12} {ipa(x.form):12}"
        print(f"{sounds} {x.key:14} {x.cls.lower():6} {x.meaning}")


def cmd_pronounce(a):
    if not a.words and a.perform:
        for letters, notation, how in perform_guide():
            print(f"{letters:3} {notation:9} {how}")
        print("\nCAPITALS mean hold it. Contours: → steady, ↗ slide up, ↘ slide down, ∿ wobble.")
    elif not a.words:
        for letters, symbol, spelled, how in guide():
            print(f"{letters:3} {symbol:4} {spelled:4} {how}")
    for word in a.words:
        if a.perform:
            print(f"{word}  {perform_word(word)}")
        else:
            print(f"{word}  {respell(word)}  {ipa(word)}")


def cmd_check(a):
    if bad := misspellings(a.text, a.keys):
        return "\n".join(map(str, bad))
    failed = False
    for sentence in read(a.text, a.keys):
        report = check(sentence)
        failed |= bool(report.problems)
        plural = "" if report.readings == 1 else "s"
        print(write([sentence]), "-", "; ".join(report.problems) or f"ok, {report.readings} reading{plural}")
        if a.tree and report.tree:
            print(report.tree.pretty())
    return 1 if failed else None


def cmd_gloss(a):
    for sentence in read(a.text, a.keys):
        print((gloss_html if a.html else gloss_text)(sentence, a.tiers.split(","), a.free) + "\n")


def cmd_write(a):
    print(write(read(a.text, a.keys), a.script))


def cmd_lorem(a):
    print(write(lorem(a.count, a.seed), a.script))


def cmd_say(a):
    samples = speak(read(a.text, a.keys), a.voice)
    if a.out:
        a.out.write_bytes(to_wav(samples, a.voice))
        print(f"wrote {a.out}")
    else:
        from .player import play

        play(samples, a.voice)


def cmd_sounds(a):
    a.folder.mkdir(parents=True, exist_ok=True)
    for p in phonology().phonemes:
        (a.folder / f"{p.digits}-{p.letters}.wav").write_bytes(to_wav(beep(p, voice(a.voice)), a.voice))
    print(f"wrote {len(phonology().phonemes)} files to {a.folder}")


def cmd_quiz(a):
    from .quiz import run

    run(a.count, a.seed, a.voice, a.log)


def cmd_export(a):
    from .export import export

    counts = export(a.folder)
    print(
        f"wrote {counts['beeps']} beeps, {counts['words']} words and {counts['examples']} examples to {a.folder}"
    )


def cmd_relex(a):
    for name, score in sorted(scores().items(), key=lambda x: -x[1]):
        print(f"{score:5.0%}  {name}")


def main(argv=None):
    top = argparse.ArgumentParser(prog="beepslang", description="Tools for the beep language.")
    commands = top.add_subparsers(required=True, metavar="COMMAND")

    def add(name, run, text):
        p = commands.add_parser(name, help=text, description=text)
        p.set_defaults(run=run)
        return p

    def takes_text(p):
        p.add_argument("text", help="letters, digit codes or a mix")
        p.add_argument(
            "-k", "--keys", action="store_true", help="the text is dictionary keys: robot AGT move."
        )
        return p

    p = add("coin", cmd_coin, "Regenerate every word form from the data files.")
    p.add_argument("--seed", type=int, help="preview another seed without saving")
    p.add_argument("--candidates", type=int, help="preview another candidate count without saving")
    p.add_argument("--fresh", action="store_true", help="forget the history of rerolls and additions")
    p.add_argument("--check", action="store_true", help="only check that forms.toml is up to date")
    p = add("reroll", cmd_reroll, "Give words you dislike a new form.")
    p.add_argument("words", nargs="+", help="dictionary keys")
    p = add("pronounce", cmd_pronounce, "Show how to say words, or with no words, every letter.")
    p.add_argument("words", nargs="*", help="words in letters")
    p.add_argument(
        "--perform", action="store_true", help="how to make the beeps by whistling, humming and hissing"
    )
    add("lookup", cmd_lookup, "Search the dictionary by key, form or English.").add_argument("query")
    p = takes_text(add("check", cmd_check, "Check spelling and grammar."))
    p.add_argument("--tree", action="store_true", help="show the parse tree")
    p = takes_text(add("gloss", cmd_gloss, "Print an aligned multi-line gloss."))
    p.add_argument("--tiers", default=",".join(DEFAULT_TIERS), help=f"any of {','.join(TIERS)}")
    p.add_argument("--free", default="", help="a free translation to put underneath")
    p.add_argument("--html", action="store_true")
    p = takes_text(add("write", cmd_write, "Convert between scripts."))
    p.add_argument("--script", choices=("letters", "digits", "keys"), default="letters")
    p = add("lorem", cmd_lorem, "Random grammatical text.")
    p.add_argument("-n", "--count", type=int, default=5, help="sentences")
    p.add_argument("--seed", type=int)
    p.add_argument("--script", choices=("letters", "digits", "keys"), default="letters")
    p = takes_text(add("say", cmd_say, "Play text, or save it as a WAV file."))
    p.add_argument("--voice", default="default")
    p.add_argument("--out", type=Path)
    p = add("sounds", cmd_sounds, "Save each of the 24 beeps as a WAV file.")
    p.add_argument("folder", type=Path)
    p.add_argument("--voice", default="default")
    p = add("quiz", cmd_quiz, "Test whether you can hear the beeps apart.")
    p.add_argument("-n", "--count", type=int, default=20)
    p.add_argument("--seed", type=int)
    p.add_argument("--voice", default="default")
    p.add_argument("--log", type=Path, default=Path("quiz_results.jsonl"))
    p = add("export", cmd_export, "Write data and audio for the website.")
    p.add_argument("folder", type=Path, nargs="?", default=Path("site"))
    add("relex", cmd_relex, "Score how much a gloss reads like English, next to real languages.")

    sys.stdout.reconfigure(encoding="utf-8")
    args = top.parse_args(argv)
    try:
        sys.exit(args.run(args))
    except ValueError as e:
        sys.exit(str(e))
