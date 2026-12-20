"""Turn beeps into sound, and sound made by the same voice back into beeps. Only needs NumPy."""

import io
import wave
from functools import lru_cache

import numpy as np

from .lexicon import CONTOURS, Phoneme, load_toml, phonology
from .syntax import Word


@lru_cache
def voice(name: str = "default") -> dict:
    voices = load_toml("voices.toml")
    if name not in voices:
        raise ValueError(f"no voice {name!r}; there are: {', '.join(voices)}")
    return voices["default"] | voices[name]


def silence(seconds: float, v: dict) -> np.ndarray:
    return np.zeros(round(seconds / v["tempo"] * v["sample_rate"]))


def beep(p: Phoneme, v: dict) -> np.ndarray:
    rate = v["sample_rate"]
    timbre = p.manner_name.split()[0]
    n = round(v["seconds"][p.manner_name] / v["tempo"] * rate)
    t = np.linspace(0, 1, n, endpoint=False)
    contour = CONTOURS[p.contour]
    if contour == "flat":
        octaves = np.zeros(n)
    elif contour == "warble":
        cycles = max(v["min_warbles"], v["warble_hz"] * n / rate)
        octaves = v["warble_octaves"] * np.sin(2 * np.pi * cycles * t)
    else:
        octaves = v["glide_octaves"] * (t - 0.5) * (1 if contour == "rise" else -1)
    hz = v["base_hz"] * 2**octaves
    phase = 2 * np.pi * np.cumsum(hz) / rate

    if timbre == "pure":
        sound = np.sin(phase)
    elif timbre == "buzzy":
        # Harmonics above the Nyquist limit would fold back as false pitches, so mute them.
        sound = sum(
            np.where(hz * k < rate / 2, np.sin(phase * k) / k, 0) for k in range(1, v["buzz_harmonics"] + 1)
        )
    else:
        # Hiss that follows the contour: slow random wobble multiplied onto the carrier.
        rng = np.random.default_rng(int(p.digits))  # the same beep always hisses the same way
        width = max(1, round(rate / v["noise_hz"] / 2))
        kernel = np.hanning(width + 2)
        wobble = [np.convolve(rng.standard_normal(n + len(kernel) - 1), kernel, "valid") for _ in range(2)]
        sound = wobble[0] * np.cos(phase) + wobble[1] * np.sin(phase)

    sound = sound / np.sqrt(np.mean(sound**2)) * 0.3 * v["gain"][timbre]
    fade = min(n // 4, round(0.006 * rate))
    ramp = np.linspace(0, 1, fade, endpoint=False)
    sound[:fade] *= ramp
    sound[n - fade :] *= ramp[::-1]
    return sound


def speak(sentences: list[list[Word]], voice_name: str = "default") -> np.ndarray:
    return speak_timed(sentences, voice_name)[0]


def speak_timed(
    sentences: list[list[Word]], voice_name: str = "default"
) -> tuple[np.ndarray, list[list[tuple[float, float] | None]]]:
    """The audio, and when each word starts and ends in it, in seconds. Commas get None."""
    v = voice(voice_name)
    out: list[np.ndarray] = []
    timings: list[list[tuple[float, float] | None]] = []
    length = 0

    def add(chunk):
        nonlocal length
        out.append(chunk)
        length += len(chunk)

    for sentence in sentences:
        timings.append([])
        for word in sentence:
            if word.cls == "COMMA":
                add(silence(v["comma_gap"] - v["word_gap"], v))
                timings[-1].append(None)
                continue
            start = length
            for p in phonology().split(word.form):
                add(beep(p, v))
                add(silence(v["phoneme_gap"], v))
            timings[-1].append((start / v["sample_rate"], length / v["sample_rate"]))
            add(silence(v["word_gap"], v))
        add(silence(v["sentence_gap"], v))
    return (np.concatenate(out) if out else np.zeros(0)), timings


def to_wav(samples: np.ndarray, voice_name: str = "default") -> bytes:
    v = voice(voice_name)
    pcm = (np.clip(samples * v["volume"], -1, 1) * 32767).astype("<i2")
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(v["sample_rate"])
        f.writeframes(pcm.tobytes())
    return buffer.getvalue()


def _runs(samples: np.ndarray, v: dict) -> list[tuple[int, int]]:
    """Start and end of each stretch of sound between silences of at least half a phoneme gap."""
    loud = np.flatnonzero(np.abs(samples) > 1e-3)
    if not len(loud):
        return []
    breaks = np.flatnonzero(np.diff(loud) > len(silence(v["phoneme_gap"], v)) / 2)
    starts = np.concatenate([[loud[0]], loud[breaks + 1]])
    ends = np.concatenate([loud[breaks], [loud[-1]]])
    return list(zip(starts.tolist(), (ends + 1).tolist()))


def _spectrogram(samples: np.ndarray, frames: int = 8, size: int = 512) -> np.ndarray:
    centres = np.linspace(0, len(samples), frames + 2)[1:-1].astype(int)
    padded = np.pad(samples, size)
    window = np.hanning(size)
    cut = [padded[c + size // 2 : c + size // 2 + size] * window for c in centres]
    spectrum = np.sqrt(np.abs(np.fft.rfft(cut, axis=1)))
    return spectrum / np.linalg.norm(spectrum)


def listen(samples: np.ndarray, voice_name: str = "default") -> list[str]:
    """Recover words (as letters) from audio spoken in a known voice."""
    v = voice(voice_name)
    templates = [(p, beep(p, v)) for p in phonology().phonemes]
    pictures = [(p, len(s), _spectrogram(s)) for p, s in templates]
    word_gap = len(silence((v["phoneme_gap"] + v["word_gap"]) / 2, v))
    words: list[str] = []
    previous_end = None
    for start, end in _runs(samples, v):
        picture = _spectrogram(samples[start:end])

        def mismatch(item, length=end - start, picture=picture):
            _, n, template = item
            return np.linalg.norm(template - picture) + abs(np.log(length / n))

        letters = min(pictures, key=mismatch)[0].letters
        if previous_end is None or start - previous_end > word_gap:
            words.append("")
        words[-1] += letters
        previous_end = end
    return words
