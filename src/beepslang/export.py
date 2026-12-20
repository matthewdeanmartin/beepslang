"""Write everything the website needs: data files for Hugo, and audio for every beep, word and example."""

import hashlib
import json
from pathlib import Path

import numpy as np

from .gloss import gloss_rows
from .lexicon import CONTOURS, lexicon, phonology
from .pronounce import IPA, LIKE, VOWEL_SPELLING, ipa, perform, perform_guide, perform_word, respell
from .relex import examples, scores
from .syntax import check, read, write
from .synth import beep, speak, speak_timed, to_wav, voice

GLOSS_TIERS = ("letters", "say", "gloss")


def _write(path: Path, data: bytes | str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8", newline="\n")
    else:
        path.write_bytes(data)


def _json(path: Path, data) -> None:
    _write(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


PAD = 0.03  # seconds of silence kept around each clip, so it doesn't click


def _clip(samples: np.ndarray, voice_name: str = "default") -> tuple[bytes, float]:
    """WAV without the silence speak() leaves around the words, and how far the audio moved (seconds)."""
    rate = voice(voice_name)["sample_rate"]
    loud = np.flatnonzero(np.abs(samples) > 1e-4)
    first = int(loud[0]) if len(loud) else 0
    trimmed = samples[first : loud[-1] + 1] if len(loud) else samples
    pad = np.zeros(round(PAD * rate))
    return to_wav(np.concatenate([pad, trimmed, pad]), voice_name), round(PAD * rate) / rate - first / rate


def export(site: Path) -> dict[str, int]:
    """Write site/data/*.json and site/static/audio/. Returns counts of what was written."""
    data, audio = site / "data", site / "static" / "audio"
    performed = {letters: how for letters, _, how in perform_guide()}

    beeps = []
    for p in phonology().phonemes:
        timbre, length = p.manner_name.split()
        _write(audio / "beeps" / f"{p.digits}.wav", to_wav(beep(p, voice())))
        beeps.append({
            "letters": p.letters, "digits": p.digits, "timbre": timbre, "length": length,
            "contour": CONTOURS[p.contour], "ipa": IPA[p.letters],
            "say": VOWEL_SPELLING.get(p.letters, p.letters), "like": LIKE.get(p.letters, "as in English"),
            "perform": perform(p), "perform_how": performed[p.letters], "audio": f"audio/beeps/{p.digits}.wav",
        })  # fmt: skip
    _json(data / "beeps.json", beeps)

    words = []
    for x in lexicon().lexemes:
        _write(audio / "words" / f"{x.form}.wav", _clip(speak(read(x.form)))[0])
        words.append({
            "key": x.key, "form": x.form, "digits": phonology().to_digits(x.form), "say": respell(x.form),
            "ipa": ipa(x.form), "perform": perform_word(x.form), "cls": x.cls, "grammar": x.is_grammar,
            "domain": x.domain, "frame": x.frame, "meaning": x.meaning, "audio": f"audio/words/{x.form}.wav",
        })  # fmt: skip
    _json(data / "lexicon.json", words)

    sentences = []
    for example in examples():
        parsed = read(example["keys"], keys=True)
        for sentence in parsed:
            if problems := check(sentence).problems:
                raise ValueError(f"corpus example {example['keys']!r}: {'; '.join(problems)}")
        name = hashlib.sha1(example["keys"].encode()).hexdigest()[:12]
        samples, timings = speak_timed(parsed)
        wav, shift = _clip(samples)
        _write(audio / "sentences" / f"{name}.wav", wav)
        # For each word: its own clip, and where it is in the sentence audio, to highlight as it plays.
        columns = [
            [
                {
                    "audio": f"audio/words/{w.form}.wav",
                    "start": round(t[0] + shift, 3),
                    "end": round(t[1] + shift, 3),
                }
                if t
                else {"audio": "", "start": 0, "end": 0}
                for w, t in zip(sentence, sentence_timings)
            ]
            for sentence, sentence_timings in zip(parsed, timings)
        ]
        sentences.append({
            "topic": example["topic"], "keys": example["keys"], "en": example["en"],
            "letters": write(parsed), "digits": write(parsed, "digits"),
            "tiers": list(GLOSS_TIERS), "rows": [gloss_rows(s, GLOSS_TIERS) for s in parsed],
            "audio": f"audio/sentences/{name}.wav", "words": columns,
        })  # fmt: skip
    _json(data / "examples.json", sentences)
    _json(data / "relex.json", [{"name": k, "score": round(v, 3)} for k, v in scores().items()])
    return {"beeps": len(beeps), "words": len(words), "examples": len(sentences)}
