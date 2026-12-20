"""Play audio on this computer. Everything else works without this module, including in a browser."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from .synth import to_wav


def play(samples: np.ndarray, voice_name: str = "default") -> None:
    data = to_wav(samples, voice_name)
    if sys.platform == "win32":
        import winsound

        winsound.PlaySound(data, winsound.SND_MEMORY)
        return
    command = next((c for c in ("afplay", "paplay", "aplay") if shutil.which(c)), None)
    if not command:
        raise ValueError("no audio player found; use `beepslang say --out file.wav` instead")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "beeps.wav"
        path.write_bytes(data)
        subprocess.run([command, str(path)], check=True)
