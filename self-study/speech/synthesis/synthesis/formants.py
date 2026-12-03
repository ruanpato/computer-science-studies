"""Bip-Bop, the kitchen robot: a formant synthesiser written from scratch, the second half of a voice without data.

Each phone has a target: the first three resonances of the vocal tract, how much of the sound comes from the vocal
folds and how much from turbulent air, and a duration. The targets are joined by straight lines, and the sound is
made in frames of 5 ms:

- a train of pulses at the pitch goes through one resonator after another, one per formant (the cascade);
- white noise goes through one resonator at the frequency where the turbulence is loudest.

The formants are round values typical of an adult voice, chosen here and not measured on anybody. The result is a
robot, on purpose: it needs no model, and gives the other voices something to be compared with.
"""

from dataclasses import dataclass, replace

import numpy as np
from scipy.signal import lfilter

from synthesis.phones import GLIDES, NASAL, VOWELS, Phone, Word
from synthesis.siblings import synth

RATE = 22_050
FRAME = RATE // 200  # samples in a frame of 5 ms
BANDWIDTHS = (70.0, 100.0, 150.0, 250.0)
FOURTH = 3600.0  # the fourth formant stays in place
TRANSITION = 0.04  # seconds that two targets take to meet
PAUSES = {",": 0.18, ";": 0.25, ":": 0.25, "…": 0.4, ".": 0.35, "!": 0.35, "?": 0.35}


@dataclass(frozen=True)
class Target:
    formants: tuple[float, float, float]
    voice: float  # amplitude of the vocal folds, 0 to 1
    seconds: float
    noise: float = 0.0  # amplitude of the turbulence, 0 to 1
    peak: float = 1500.0  # where the turbulence is loudest, and how wide its band is
    width: float = 1000.0


_ORAL = {
    "a": (750.0, 1350.0, 2550.0),
    "é": (570.0, 1850.0, 2600.0),
    "e": (400.0, 2050.0, 2650.0),
    "i": (290.0, 2250.0, 3000.0),
    "ó": (570.0, 950.0, 2500.0),
    "o": (410.0, 850.0, 2450.0),
    "u": (320.0, 750.0, 2400.0),
}
_LIPS, _TEETH = (270.0, 900.0, 2250.0), (280.0, 1700.0, 2650.0)
_PALATE, _THROAT = (270.0, 2150.0, 2900.0), (280.0, 1500.0, 2300.0)

TARGETS: dict[str, tuple[Target, ...]] = {
    **{v: (Target(f, 1.0, 0.085),) for v, f in _ORAL.items()},
    # A nasal vowel is weaker, has a blurred first formant and ends in the murmur of the nose.
    **{
        nasal: (
            Target((_ORAL[v][0] * 0.9, *_ORAL[v][1:]), 0.8, 0.09),
            Target((270.0, *_ORAL[v][1:]), 0.35, 0.04),
        )
        for v, nasal in NASAL.items()
        if v not in "éó"
    },
    "j": (Target(_ORAL["i"], 0.75, 0.05),),
    "w": (Target(_ORAL["u"], 0.75, 0.05),),
    # Plosives: the closed mouth, then the burst.
    "p": (Target(_LIPS, 0, 0.07), Target(_LIPS, 0, 0.015, 0.25, 900, 900)),
    "b": (Target(_LIPS, 0.2, 0.055), Target(_LIPS, 0.4, 0.01, 0.12, 900, 900)),
    "t": (Target(_TEETH, 0, 0.07), Target(_TEETH, 0, 0.018, 0.4, 4200, 1800)),
    "d": (Target(_TEETH, 0.2, 0.05), Target(_TEETH, 0.4, 0.01, 0.2, 4200, 1800)),
    "k": (Target(_THROAT, 0, 0.07), Target(_THROAT, 0, 0.025, 0.4, 1900, 600)),
    "g": (Target(_THROAT, 0.2, 0.05), Target(_THROAT, 0.4, 0.015, 0.2, 1900, 600)),
    "tx": (Target(_PALATE, 0, 0.055), Target(_PALATE, 0, 0.07, 0.6, 3000, 1000)),
    "dj": (Target(_PALATE, 0.2, 0.04), Target(_PALATE, 0.4, 0.05, 0.35, 3000, 1000)),
    "f": (Target(_LIPS, 0, 0.09, 0.2, 3000, 6000),),
    "v": (Target(_LIPS, 0.4, 0.06, 0.1, 3000, 6000),),
    "s": (Target(_TEETH, 0, 0.1, 0.55, 6000, 1800),),
    "z": (Target(_TEETH, 0.35, 0.07, 0.35, 6000, 1800),),
    "x": (Target(_PALATE, 0, 0.1, 0.6, 2900, 1000),),
    "zh": (Target(_PALATE, 0.35, 0.07, 0.35, 2900, 1000),),
    "h": (Target((500.0, 1300.0, 2400.0), 0, 0.075, 0.35, 1300, 900),),
    "m": (Target((260.0, 1000.0, 2200.0), 0.4, 0.07),),
    "n": (Target((260.0, 1600.0, 2600.0), 0.4, 0.06),),
    "nh": (Target((260.0, 2100.0, 2900.0), 0.4, 0.08),),
    "l": (Target((360.0, 1250.0, 2700.0), 0.55, 0.055),),
    "lh": (Target((300.0, 2000.0, 2800.0), 0.55, 0.075),),
    "r": (Target((350.0, 1500.0, 2500.0), 0.3, 0.025),),
}


def _targets(words: list[Word]) -> tuple[list[Target], list[float]]:
    """The targets of a whole text and the pitch at each one."""
    silence = Target(_ORAL["a"], 0.0, 0.1)
    targets, pitches = [silence], [120.0]
    phrase: list[tuple[Phone, Target]] = []

    def close(mark: str) -> None:
        """The pitch falls along the phrase, each stress lifts it, and the end of a question rises."""
        nonlocal phrase
        stresses = [k for k, (phone, _) in enumerate(phrase) if phone.stressed]
        tail = stresses[-1] if stresses else len(phrase)
        for k, (phone, target) in enumerate(phrase):
            pitch = 128.0 - 28.0 * k / max(len(phrase), 1) + 14.0 * phone.stressed
            if mark == "?" and k >= tail:
                pitch = 150.0 + 35.0 * (k - tail + 1) / (len(phrase) - tail)
            targets.append(target)
            pitches.append(pitch)
        targets.append(replace(silence, seconds=PAUSES.get(mark, 0.2)))
        pitches.append(pitches[-1])
        phrase = []

    for word in words:
        for phone in word.phones:
            longer = 1.45 if phone.stressed else 1.0
            for target in TARGETS[phone.symbol]:
                phrase.append((phone, replace(target, seconds=target.seconds * longer)))
        if word.pause:
            close(word.pause)
    if phrase:
        close("")
    return targets, pitches


def _tracks(targets: list[Target], pitches: list[float]) -> np.ndarray:
    """One row per frame: the three formants, the two amplitudes, the peak and width of the noise, and the pitch.

    Formants and pitch go from the middle of one target to the middle of the next within TRANSITION. The amplitudes
    change in a quarter of that, or the bursts would be lost.
    """
    values = np.array(
        [
            [*t.formants, t.voice, t.noise, t.peak, t.width, f0]
            for t, f0 in zip(targets, pitches, strict=True)
        ]
    )
    ends = np.cumsum([t.seconds for t in targets])
    times = np.arange(int(ends[-1] * RATE / FRAME)) * FRAME / RATE
    index = np.minimum(np.searchsorted(ends, times, side="right"), len(targets) - 1)
    tracks = values[index]
    for columns, width in (([0, 1, 2, 7], TRANSITION), ([3, 4], TRANSITION / 4)):
        half = max(int(width * RATE / FRAME / 2), 1)
        window = np.ones(2 * half + 1) / (2 * half + 1)
        for column in columns:
            padded = np.pad(tracks[:, column], half, mode="edge")
            tracks[:, column] = np.convolve(padded, window, mode="valid")
    return tracks


def synthesise(words: list[Word], seed: int = 121) -> np.ndarray:
    """The samples of the words at RATE, in [-1, 1]; the noise is the same for the same seed."""
    if not words:
        return np.zeros(0)
    tracks = _tracks(*_targets(words))
    noise = np.random.default_rng(seed).standard_normal(tracks.shape[0] * FRAME)
    pitch = np.repeat(tracks[:, 7], FRAME)
    cycles = np.floor(np.cumsum(pitch) / RATE)
    pulses = np.diff(cycles, prepend=0.0)
    # Two poles near 1 round the pulses, as the folds do: the source loses 12 dB per octave, and the lips give 6 back.
    pulses = lfilter([1.0, -1.0], [1.0, -1.9, 0.9025], pulses)
    voiced = np.zeros_like(noise)
    hiss = np.zeros_like(noise)
    states = [np.zeros(2) for _ in range(5)]
    for k, (f1, f2, f3, voice, air, peak, width, _) in enumerate(tracks):
        here = slice(k * FRAME, (k + 1) * FRAME)
        sound = voice * pulses[here]
        for at, (formant, band) in enumerate(
            zip((f1, f2, f3, FOURTH), BANDWIDTHS, strict=True)
        ):
            b, a = synth.resonator(formant, band, RATE)
            sound, states[at] = lfilter(b, a, sound, zi=states[at])
        voiced[here] = sound
        b, a = synth.resonator(peak, width, RATE)
        turbulence, states[4] = lfilter(b, a, air * noise[here], zi=states[4])
        # The resonator has gain 1 at 0 Hz: this gives every band about the same loudness.
        hiss[here] = turbulence / np.sqrt(RATE / width) / abs(_gain(b, a, peak))
    loud = np.max(np.abs(voiced)) or 1.0
    mixed = voiced / loud + 1.2 * hiss
    return 0.9 * mixed / np.max(np.abs(mixed))


def _gain(b: np.ndarray, a: np.ndarray, frequency: float) -> complex:
    z = np.exp(-2j * np.pi * frequency / RATE)
    return b[0] / (a[0] + a[1] * z + a[2] * z * z)


assert set(TARGETS) >= {*VOWELS, *GLIDES}
