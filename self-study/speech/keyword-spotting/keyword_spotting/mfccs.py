"""From a clip to the numbers that a network reads: a matrix of MFCCs, one column for every 20 ms.

The MFCCs are those of ../signal-processing. A clip of one second gives 13 coefficients in 51 frames; the matrix,
read row by row, is a vector of 663 numbers. Each number is standardised with the mean and the standard deviation it
has in the training set.
"""

from collections.abc import Sequence
from dataclasses import asdict, dataclass

import numpy as np

from keyword_spotting.clips import LENGTH, RATE, Clip
from keyword_spotting.siblings import features


@dataclass(frozen=True)
class Recipe:
    """The parameters of the extraction, saved with a model so that a recording is treated as the training was."""

    n_mfcc: int = 13
    n_fft: int = 512  # 32 ms
    hop: int = 320  # 20 ms
    n_mels: int = 40
    fmin: float = 20.0

    @property
    def shape(self) -> tuple[int, int]:
        """Coefficients by frames of one clip: a centred frame every `hop` samples, the first one at sample 0."""
        return self.n_mfcc, 1 + LENGTH // self.hop

    def stages(self, samples: np.ndarray) -> features.Features:
        return features.extract(samples, RATE, **asdict(self))

    def matrix(self, samples: np.ndarray) -> np.ndarray:
        return self.stages(samples).mfcc

    def matrices(self, clips: Sequence[Clip]) -> np.ndarray:
        """One matrix per clip, in an array of clips by coefficients by frames."""
        found = np.empty((len(clips), *self.shape), dtype=np.float32)
        for i, clip in enumerate(clips):
            found[i] = self.matrix(clip.samples)
        return found


@dataclass(frozen=True)
class Scaler:
    """x' = (x - mean) / std for each coefficient of each frame, with the mean and the std of the training set."""

    mean: np.ndarray
    std: np.ndarray

    @classmethod
    def of(cls, matrices: np.ndarray) -> "Scaler":
        values = matrices.astype(np.float64)
        return cls(values.mean(axis=0), np.maximum(values.std(axis=0), 1e-6))

    def apply(self, matrices: np.ndarray) -> np.ndarray:
        return (matrices - self.mean) / self.std
