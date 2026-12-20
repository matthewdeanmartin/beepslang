import re
from itertools import pairwise

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from beepslang import coin as coining
from beepslang.gloss import gloss_html, gloss_text
from beepslang.lexicon import MAX_LEXEMES, lexicon, load_meanings, load_toml, phonology, read_data
from beepslang.lorem import lorem
from beepslang.pronounce import guide, ipa, perform_guide, perform_word, respell
from beepslang.relex import englishness, examples, scores
from beepslang.syntax import GrammarError, SpellingError, check, parse, read, readings, write
from beepslang.synth import listen, speak

words = st.lists(
    st.tuples(*[st.sampled_from([p for p in phonology().phonemes if p.kind == k]) for k in "CV"]),
    min_size=1,
    max_size=4,
).map(lambda syllables: "".join(p.letters for pair in syllables for p in pair))


@given(words)
def test_letters_and_digits_are_lossless(word):
    assert phonology().from_digits(phonology().to_digits(word)) == word


@pytest.mark.parametrize("bad", ["tikx", "tk", "tae", "tik", "sharo c"])
def test_unpronounceable_words_are_refused(bad):
    with pytest.raises(ValueError):
        phonology().split(bad)


def test_forms_are_reproducible():
    log = coining.read_log()
    assert coining.extend_log(log, load_meanings()) == log
    assert coining.coin_from_data(log) == read_data("forms.toml")


def test_a_reroll_or_a_new_word_changes_nothing_else():
    log, params = coining.read_log()[:200], load_toml("coining.toml")
    base = coining.coin(log, phonology(), params)
    later = coining.coin([*log, ("core", "AGT"), ("content", "brand_new")], phonology(), params)
    assert {k for k in later if later[k] != base.get(k)} == {"AGT", "brand_new"}
    assert later["AGT"] not in base.values()
    assert coining.coin(log, phonology(), params | {"seed": 1}) != base


def test_shapes_that_blur_grammar_and_content_are_refused():
    for shapes in ({"grammar": ["CVCV"]}, {"content": ["CV"]}, {"content": ["CVCVCV"]}):
        with pytest.raises(ValueError):
            coining.check_shapes(shapes)


def test_lexicon_is_bounded_and_grammar_words_never_look_like_content():
    lexemes = lexicon().lexemes
    assert len(lexemes) <= MAX_LEXEMES
    assert len(lexicon().by_form) == len(lexicon().by_key) == len(lexemes)
    for x in lexemes:
        beeps = phonology().split(x.form)
        syllables = sum(p.kind == "V" for p in beeps)
        assert (syllables == 2 and beeps[0].kind == "C") == (not x.is_grammar), x


def test_every_grammar_class_is_used_by_the_grammar_and_vice_versa():
    declared = set(" ".join(re.findall(r"^%declare (.*)$", read_data("grammar.lark"), re.MULTILINE)).split())
    assert declared - {"NAME", "COMMA"} == {x.cls for x in lexicon().lexemes}


def test_verb_frames_are_known():
    assert {x.frame for x in lexicon().of_class("VERB")} == {"a", "t", "q", "u"}


@pytest.mark.parametrize("example", examples(), ids=lambda e: e["en"])
def test_corpus_is_grammatical_in_every_script(example):
    sentences = read(example["keys"], keys=True)
    for sentence in sentences:
        report = check(sentence)
        assert not report.problems
        assert 1 <= report.readings <= 4
    assert read(write(sentences, "letters")) == sentences
    assert read(write(sentences, "digits")) == sentences
    assert read(write(sentences, "keys"), keys=True) == sentences


@pytest.mark.parametrize(
    "keys, complaint",
    [
        ("robot AGT.", "too early"),
        ("robot delete.", "can't go here"),
        ("robot AGT file UND beep.", "takes no UND"),
        ("robot AGT human AGT move.", "two AGT"),
        ("robot AGT machine COP.", "nobody is acting"),
        ("rain UND happen QUOT AGT move.", "can't go here"),
        ("robot AGT rain UND happen QUOT move.", "can't take a QUOT"),
        ("2 SEP 3 UND big.", "can't go here"),
    ],
)
def test_bad_grammar_is_explained(keys, complaint):
    problems = check(read(keys, keys=True)[0]).problems
    assert any(complaint in p for p in problems), problems


def test_structural_ambiguity_is_counted_and_commas_remove_it():
    vague, clear = (
        "robot AGT delete REL human UND see.",
        "robot AGT, delete REL human UND see.",
    )
    assert readings(read(vague, keys=True)[0]) > 1
    assert readings(read(clear, keys=True)[0]) == 1


def test_checker_looks_past_a_senseless_first_reading():
    # One reading gives "see" two UND arguments; the other has the human deleting the file.
    report = check(read("robot AGT, file UND delete REL human UND see.", keys=True)[0])
    assert report.readings == 2
    assert not report.problems


def test_misspelling_suggests_the_nearest_sounding_word():
    robot = lexicon().by_key["robot"].form
    beeps = phonology().split(robot)
    # The same last vowel, but short instead of long or the other way round.
    last = beeps[-1]
    other = next(p for p in phonology().phonemes if p.kind == "V" and p.contour == last.contour and p != last)
    wrong = "".join(p.letters for p in beeps[:-1]) + other.letters
    if wrong not in lexicon().by_form:
        with pytest.raises(SpellingError) as e:
            read(wrong)
        assert robot in e.value.suggestions


@pytest.mark.parametrize(
    "word, said, symbols",
    [
        ("baichi", "bai-chee", "/baɪ.tʃi/"),
        ("puchai", "poo-chai", "/pu.tʃaɪ/"),
        ("goimei", "goy-may", "/ɡɔɪ.meɪ/"),
        ("giro", "ghee-roh", "/ɡi.ro/"),
    ],
)
def test_pronunciation(word, said, symbols):
    assert (respell(word), ipa(word)) == (said, symbols)


@given(words, words)
def test_respellings_never_collide(a, b):
    assert (respell(a) == respell(b)) == (a == b)


def test_perform_notation_is_unique_and_covers_every_beep():
    rows = perform_guide()
    assert [r[0] for r in rows] == [p.letters for p in phonology().phonemes]
    assert len({r[1] for r in rows}) == 24
    assert perform_word("baichi") == "hum→ WHISTLE→ hiss∿ whistle↗"


def test_pronunciation_guide_covers_every_beep():
    assert [row[0] for row in guide()] == [p.letters for p in phonology().phonemes]


def test_names_need_three_syllables():
    assert read("=Matiju", keys=True)[0][0].cls == "NAME"
    with pytest.raises(SpellingError):
        read("=Tiku", keys=True)


def test_numerals_are_digit_words():
    assert [w.key for w in read("-3.5")[0]] == ["NEGATIVE", "D3", "POINT", "D5"]


@settings(max_examples=25, deadline=None)
@given(st.integers(0, 10**6))
def test_lorem_is_grammatical_and_repeatable(seed):
    text = lorem(2, seed)
    assert text == lorem(2, seed)
    for sentence in text:
        assert not check(sentence).problems
    assert read(write(text, "digits")) == text


@pytest.mark.parametrize("voice", [v for v in load_toml("voices.toml")])
def test_audio_decodes_back_to_the_same_beeps(voice):
    every = [[w] for w in read(" ".join(lexicon().by_form))[0]]
    heard = listen(speak(every, voice), voice)
    assert heard == [s[0].form for s in every]


def test_audio_survives_some_noise():
    sentences = read("robot AGT file UND delete DONE.", keys=True)
    audio = speak(sentences)
    # Noise only where there is sound: the segmenter relies on clean gaps.
    noisy = audio + (np.abs(audio) > 1e-3) * np.random.default_rng(0).normal(0, 0.05, len(audio))
    assert listen(noisy) == [w.form for w in sentences[0]]


def test_gloss_lines_up():
    sentence = read("robot AGT file UND delete DONE.", keys=True)[0]
    digits, letters, gloss, classes, _ = gloss_text(sentence, free="x").splitlines()
    for a, b in ((digits, letters), (letters, gloss), (gloss, classes)):
        starts = [[m.start() for m in re.finditer(r"\S+", line)] for line in (a, b)]
        assert starts[0] == starts[1]
    assert "<b>" not in gloss_html(sentence, free="<b>")


def test_relex_detector():
    assert englishness("the robot delete the file", "The robot deleted the file.") == 1
    result = scores()
    assert result["English relex (control)"] > 0.9
    # The alarm: we should read no more like English than real languages do.
    assert result["beepslang"] < 0.6


def test_export_writes_data_and_audio_for_the_site(tmp_path):
    import json

    from beepslang.export import export

    counts = export(tmp_path)
    assert counts == {"beeps": 24, "words": len(lexicon().lexemes), "examples": len(examples())}
    words = json.loads((tmp_path / "data" / "lexicon.json").read_text(encoding="utf-8"))
    assert all((tmp_path / "static" / w["audio"]).exists() for w in words)
    first = json.loads((tmp_path / "data" / "examples.json").read_text(encoding="utf-8"))[0]
    assert len(first["rows"][0]) == len(first["tiers"])
    # Every word of every example has a clip and a slot in the sentence audio, in order.
    for example in json.loads((tmp_path / "data" / "examples.json").read_text(encoding="utf-8")):
        for sentence, rows in zip(example["words"], example["rows"]):
            assert len(sentence) == len(rows[0])
            spans = [(w["start"], w["end"]) for w in sentence if w["audio"]]
            assert all(0 <= a < b for a, b in spans)
            assert all(b1 <= a2 for (_, b1), (a2, _) in pairwise(spans))


def test_word_timings_match_the_audio():
    from beepslang.synth import speak_timed

    sentences = read("robot AGT, file UND delete DONE.", keys=True)
    samples, timings = speak_timed(sentences)
    rate = load_toml("voices.toml")["default"]["sample_rate"]
    for word, span in zip(sentences[0], timings[0]):
        if word.cls == "COMMA":
            assert span is None
            continue
        start, end = (round(t * rate) for t in span)
        assert np.abs(samples[start : start + 50]).max() > 0  # sound starts right at the word
        if start:
            assert np.abs(samples[start - 50 : start]).max() == 0  # after silence
        assert end <= len(samples)


def test_empty_sentence():
    with pytest.raises(GrammarError):
        parse([])
