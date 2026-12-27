"""Generate the sound effects of the game, so there is no license to worry about.

Run from the project root, inside the activated 'quintlas' environment:
    python scripts/build_sounds.py
"""

import wave
from pathlib import Path

import numpy as np

SOUNDS_DIR = Path(__file__).resolve().parents[1] / "resources" / "sounds"
SAMPLE_RATE = 44_100

# name: (volume, notes as (start in seconds, length in seconds, frequency in hertz))
SOUNDS = {
    "right": (0.50, [(0.00, 0.16, 659.3), (0.09, 0.34, 987.8)]),
    "wrong": (0.55, [(0.00, 0.22, 233.1), (0.16, 0.42, 174.6)]),
    "perfect": (0.50, [(0.00, 0.20, 523.3), (0.10, 0.20, 659.3),
                       (0.20, 0.20, 784.0), (0.30, 0.60, 1046.5)]),
    "tick": (0.35, [(0.00, 0.07, 1318.5)]),
}


def make_note(seconds: float, frequency: float) -> np.ndarray:
    time = np.arange(round(seconds * SAMPLE_RATE)) / SAMPLE_RATE
    # quieter overtones make the plain beep warmer
    tone = sum(np.sin(2 * np.pi * frequency * factor * time) * strength
               for factor, strength in ((1, 1.0), (2, 0.30), (3, 0.12)))
    fade_in = np.minimum(time / 0.005, 1)  # without it the start would click
    fade_out = np.minimum((seconds - time) / 0.02, 1)
    return tone * np.exp(-4 * time / seconds) * fade_in * fade_out


def make_sound(volume: float, notes: list[tuple[float, float, float]]) -> np.ndarray:
    length = max(start + seconds for start, seconds, _ in notes)
    samples = np.zeros(round(length * SAMPLE_RATE) + 1)
    for start, seconds, frequency in notes:
        note = make_note(seconds, frequency)
        first = round(start * SAMPLE_RATE)
        samples[first:first + len(note)] += note
    return samples / np.abs(samples).max() * volume


def main() -> None:
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    for name, (volume, notes) in SOUNDS.items():
        samples = (make_sound(volume, notes) * 32767).astype("<i2")
        with wave.open(str(SOUNDS_DIR / f"{name}.wav"), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(SAMPLE_RATE)
            file.writeframes(samples.tobytes())
        print(f"{name}.wav  {len(samples) / SAMPLE_RATE:.2f} s")


if __name__ == "__main__":
    main()
