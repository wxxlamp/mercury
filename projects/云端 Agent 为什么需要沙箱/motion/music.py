"""Render the two original rehearsal stems. Run with the repository .venv."""
import math
from pathlib import Path
import wave

import numpy as np

SOUND = Path(__file__).parent / "public" / "sound"
RATE = 48000
BEAT = 60 / 96
BARS = [(50, 57, 64), (53, 60, 67), (48, 55, 62), (55, 62, 69)] * 2


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


def write_stem(name, samples):
    with wave.open(str(SOUND / name), "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes((samples.clip(-1, 1) * 32767).astype("<i2").tobytes())


def compose():
    bar_len = round(4 * BEAT * RATE)
    t = np.arange(bar_len) / RATE
    pad = np.zeros(bar_len * len(BARS))
    pulse = np.zeros_like(pad)
    for bar, chord in enumerate(BARS):
        start = bar * bar_len
        envelope = np.minimum(1, t / 0.28) * np.minimum(1, (4 * BEAT - t) / 0.38)
        pad[start:start + bar_len] = envelope * sum(
            0.09 * np.sin(2 * math.pi * pitch(note) * t) for note in chord
        )
        for beat, note in zip((0, 1.5, 3), (chord[1], chord[2], chord[1])):
            length = round(0.52 * RATE)
            local = np.arange(length) / RATE
            phase = 2 * math.pi * pitch(note + 12) * local
            pluck = (np.sin(phase) + 0.22 * np.sin(2 * phase)) * np.exp(-local * 13)
            offset = start + round(beat * BEAT * RATE)
            pulse[offset:offset + length] += 0.3 * pluck * np.minimum(1, local / 0.008)
    write_stem("持续音.wav", pad)
    write_stem("拨奏.wav", pulse)


if __name__ == "__main__":
    compose()
