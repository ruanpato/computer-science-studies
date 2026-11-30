"""The discrete Fourier transform from its definition, the radix-2 fast Fourier transform, and
Bluestein's algorithm for the other lengths.

X[k] = sum_n x[n] e^{-2 pi i k n / N}. Every function works on the last axis, so a stack of frames is
transformed in one call. A length that is a power of two takes the iterative Cooley-Tukey algorithm,
O(N log N); a short length of another kind takes the definition, O(N^2); a long one takes Bluestein's
algorithm, which turns the DFT into a convolution done with power-of-two FFTs, O(N log N).
"""

SHORT = 64

import numpy as np


def dft(x: np.ndarray) -> np.ndarray:
    """The DFT by its definition: the product with the N x N matrix of e^{-2 pi i k n / N}."""
    x = np.asarray(x, dtype=np.complex128)
    n = x.shape[-1]
    k = np.arange(n)
    # k * n mod N keeps the angles small, so the matrix is exact to rounding for large N too.
    matrix = np.exp(-2j * np.pi * (np.outer(k, k) % n) / n)
    return x @ matrix.T


def _bit_reversed(n: int) -> np.ndarray:
    bits = n.bit_length() - 1
    indices = np.arange(n)
    reversed_ = np.zeros(n, dtype=np.int64)
    for _ in range(bits):
        reversed_ = (reversed_ << 1) | (indices & 1)
        indices >>= 1
    return reversed_


def bluestein(x: np.ndarray) -> np.ndarray:
    """The DFT of any length N as a convolution, by the identity kn = (k^2 + n^2 - (k - n)^2) / 2:

        X[k] = c[k] sum_n (x[n] c[n]) conj(c[k - n]),   c[m] = e^{-pi i m^2 / N}.

    The sum is a linear convolution of a = x c with b = conj(c) over m = -(N - 1) .. N - 1, done by
    power-of-two FFTs of size M >= 2N - 1. m^2 is taken modulo 2N, the period of c, to keep the angles small.
    """
    x = np.asarray(x, dtype=np.complex128)
    n = x.shape[-1]
    m = np.arange(n)
    chirp = np.exp(-1j * np.pi * ((m * m) % (2 * n)) / n)
    size = 1
    while size < 2 * n - 1:
        size *= 2
    a = np.zeros((*x.shape[:-1], size), dtype=np.complex128)
    a[..., :n] = x * chirp
    b = np.zeros(size, dtype=np.complex128)
    b[:n] = np.conj(chirp)
    b[size - n + 1 :] = np.conj(chirp[1:][::-1])  # the negative lags, wrapped around
    convolution = ifft(fft(a) * fft(b))
    return chirp * convolution[..., :n]


def fft(x: np.ndarray) -> np.ndarray:
    """The DFT of the last axis: radix-2 decimation in time for a power of two, the definition for a short
    length of another kind, and Bluestein's algorithm for a long one.

    After the input is put in bit-reversed order, each stage joins pairs of blocks of size h into blocks
    of size 2h with the butterfly E[k] + w^k O[k], E[k] - w^k O[k], where w = e^{-2 pi i / 2h}.
    """
    x = np.asarray(x, dtype=np.complex128)
    n = x.shape[-1]
    if n == 0:
        raise ValueError("the transform of an empty signal")
    if n & (n - 1):
        return dft(x) if n <= SHORT else bluestein(x)
    lead = x.shape[:-1]
    blocks = x[..., _bit_reversed(n)]
    size = 2
    while size <= n:
        half = size // 2
        twiddle = np.exp(-2j * np.pi * np.arange(half) / size)
        blocks = blocks.reshape(*lead, n // size, size)
        even = blocks[..., :half]
        odd = blocks[..., half:] * twiddle
        blocks = np.concatenate([even + odd, even - odd], axis=-1)
        size *= 2
    return blocks.reshape(*lead, n)


def ifft(spectrum: np.ndarray) -> np.ndarray:
    """The inverse DFT, x[n] = (1/N) sum_k X[k] e^{2 pi i k n / N}, by conjugating the forward one."""
    spectrum = np.asarray(spectrum, dtype=np.complex128)
    return np.conj(fft(np.conj(spectrum))) / spectrum.shape[-1]


def rfft(x: np.ndarray, n: int | None = None) -> np.ndarray:
    """The bins 0 to N/2 of the DFT of a real signal, zero-padded or cut to n samples first.

    The other bins carry no information: for real x, X[N - k] is the conjugate of X[k].
    """
    x = np.asarray(x, dtype=np.float64)
    if n is not None:
        x = _fit(x, n)
    return fft(x)[..., : x.shape[-1] // 2 + 1]


def irfft(spectrum: np.ndarray, n: int) -> np.ndarray:
    """The real signal of n samples whose bins 0 to n/2 are the given ones."""
    spectrum = np.asarray(spectrum, dtype=np.complex128)
    bins = n // 2 + 1
    spectrum = _fit(spectrum, bins)
    mirrored = np.conj(spectrum[..., 1 : (n + 1) // 2][..., ::-1])
    return ifft(np.concatenate([spectrum, mirrored], axis=-1)).real


def _fit(x: np.ndarray, n: int) -> np.ndarray:
    have = x.shape[-1]
    if have >= n:
        return x[..., :n]
    padding = [(0, 0)] * (x.ndim - 1) + [(0, n - have)]
    return np.pad(x, padding)


def frequencies(rate: float, n_fft: int) -> np.ndarray:
    """The frequency in Hz of each bin of rfft: k * rate / n_fft for k = 0 .. n_fft / 2."""
    return np.arange(n_fft // 2 + 1) * rate / n_fft
