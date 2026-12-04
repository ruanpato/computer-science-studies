"""A whistled language, the synthetic stand-in for spoken commands: each word is a melody, and each speaker whistles
it in a register, a tempo and a timbre of their own.

Bip-Bop, the kitchen robot of ../signal-processing, obeys four whistles: coffee, lights, music and stop. The
neighbourhood has other sounds, which must not make coffee. Everything comes from seeds, so a clip is the same every
time it is made, and its right answer is known.
"""

import hashlib
from dataclasses import dataclass

import numpy as np

from keyword_spotting.clips import LENGTH, NOBODY, RATE, SILENCE, Clip, Task

# A melody is a list of notes: the first and the last frequency in Hz (0 for a pause) and the length in seconds.
COMMANDS = {
    "coffee": [(1500, 500, 0.45)],
    "lights": [(500, 1500, 0.45)],
    "music": [(600, 1400, 0.22), (1400, 600, 0.22)],
    "stop": [(900, 900, 0.12), (0, 0, 0.08), (900, 900, 0.12)],
}
OTHERS = {
    "doorbell": [(1250, 1250, 0.2), (950, 950, 0.28)],
    "kettle": [(2000, 2000, 0.5)],
    "owl": [(420, 400, 0.45)],
    "parrot": [(1800, 2200, 0.07), (2200, 1800, 0.07)] * 3,
}
# No training set has this one: it tells what happens to a word that nobody taught.
UNHEARD = {"trombone": [(700, 350, 0.55)]}
MELODIES = {**COMMANDS, **OTHERS, **UNHEARD}
TASK = Task(tuple(COMMANDS))


@dataclass(frozen=True)
class Whistler:
    register: float  # multiplies every frequency
    tempo: float  # multiplies every length
    overtones: tuple[float, float]  # amplitudes of the second and the third harmonics
    loudness: float
    hiss: float  # standard deviation of the noise of the room


def _rng(*parts: object) -> np.random.Generator:
    """A generator that depends only on the text of its parts, and not on the order in which clips are made."""
    digest = hashlib.sha256("/".join(map(str, parts)).encode()).digest()
    return np.random.default_rng(int.from_bytes(digest[:8], "little"))


def whistler(number: int) -> Whistler:
    rng = _rng("whistler", number)
    return Whistler(
        register=float(2 ** rng.uniform(-0.25, 0.25)),
        tempo=float(rng.uniform(0.8, 1.2)),
        overtones=(float(rng.uniform(0, 0.4)), float(rng.uniform(0, 0.2))),
        loudness=float(rng.uniform(0.1, 0.5)),
        hiss=float(10 ** rng.uniform(-3.5, -2)),
    )


def melody(
    notes: list[tuple[float, float, float]],
    register: float = 1.0,
    tempo: float = 1.0,
    overtones: tuple[float, float] = (0.2, 0.1),
) -> np.ndarray:
    """The notes one after the other, with a phase that never jumps and 10 ms fades at both ends of each note."""
    frequency, envelope = [], []
    for start, end, seconds in notes:
        count = round(seconds * tempo * RATE)
        frequency.append(np.linspace(start, end, count) * register)
        edge = np.minimum(np.arange(count), np.arange(count)[::-1]) / (0.01 * RATE)
        envelope.append(np.minimum(1.0, edge) * (start > 0))
    phase = 2 * np.pi * np.cumsum(np.concatenate(frequency)) / RATE
    wave = np.sin(phase)
    for k, amplitude in enumerate(overtones, start=2):
        wave += amplitude * np.sin(k * phase)
    return np.concatenate(envelope) * wave / (1 + sum(overtones))


def whistle(word: str, speaker: int, take: int = 0) -> Clip:
    """One second of a speaker whistling a word; another take has another start, pitch and speed, all close."""
    who = whistler(speaker)
    rng = _rng("take", word, speaker, take)
    sound = melody(
        MELODIES[word],
        who.register * rng.uniform(0.97, 1.03),
        who.tempo * rng.uniform(0.95, 1.05),
        who.overtones,
    )
    samples = rng.normal(0, who.hiss, LENGTH)
    middle = (LENGTH - sound.shape[0]) // 2
    start = middle + int(rng.integers(-min(middle, 1600), min(middle, 1600) + 1))
    samples[start : start + sound.shape[0]] += who.loudness * sound
    return Clip(
        f"{word}/w{speaker:03d}_{take}", word, f"w{speaker:03d}", samples.astype("f4")
    )


def quiet(number: int) -> Clip:
    """One second of a room where nobody whistles: hiss, with the hum of Geladão, the old fridge, in some rooms."""
    rng = _rng("quiet", number)
    samples = rng.normal(0, 10 ** rng.uniform(-3.5, -1.5), LENGTH)
    if number % 2:
        t = np.arange(LENGTH) / RATE + rng.uniform(0, 1)
        for frequency, amplitude in ((60, 0.3), (120, 0.15), (180, 0.08)):
            samples += amplitude * 0.3 * np.sin(2 * np.pi * frequency * t)
    return Clip(f"{SILENCE}/{number:03d}", SILENCE, NOBODY, samples.astype("f4"))


def neighbourhood(
    people: range, takes: int, words: tuple[str, ...] = (*COMMANDS, *OTHERS)
) -> list[Clip]:
    """Every person whistling every word `takes` times, and as many clips of silence as of one word."""
    clips = [
        whistle(word, person, take)
        for person in people
        for word in words
        for take in range(takes)
    ]
    first = people.start * takes
    return clips + [quiet(first + i) for i in range(len(people) * takes)]
