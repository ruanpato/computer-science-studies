"""WAV files read and written from their bytes: the RIFF chunks, the fmt chunk and the samples.

A WAV file is a RIFF container: the 12 bytes "RIFF", the size and "WAVE", then chunks of a 4-byte name, a
4-byte little-endian size and the body, padded to an even length. The "fmt " chunk says how the samples
are stored; the "data" chunk holds them, interleaved by channel.
"""

import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np

PCM = 1
IEEE_FLOAT = 3
EXTENSIBLE = 0xFFFE


class WavError(ValueError):
    """A file that is not a WAV file this reader understands; the message says what was found."""


@dataclass(frozen=True)
class Wav:
    """The samples as floats in [-1, 1), one column per channel, and how the file stored them."""

    rate: int
    samples: np.ndarray
    bits: int
    encoding: str

    @property
    def channels(self) -> int:
        return self.samples.shape[1]

    @property
    def frames(self) -> int:
        return self.samples.shape[0]

    @property
    def duration(self) -> float:
        return self.frames / self.rate

    def mono(self) -> np.ndarray:
        """The mean of the channels, the signal the rest of the package works on."""
        return self.samples.mean(axis=1)


@dataclass(frozen=True)
class Format:
    tag: int
    channels: int
    rate: int
    block_align: int
    bits: int


def _parse_fmt(body: bytes) -> Format:
    if len(body) < 16:
        raise WavError(f"the fmt chunk has {len(body)} bytes; it needs at least 16")
    tag, channels, rate, _byte_rate, block_align, bits = struct.unpack_from(
        "<HHIIHH", body
    )
    if tag == EXTENSIBLE:
        if len(body) < 26:
            raise WavError("an extensible fmt chunk without its sub-format")
        tag = struct.unpack_from("<H", body, 24)[0]
    if channels < 1 or rate < 1:
        raise WavError(f"{channels} channels at {rate} Hz")
    return Format(tag, channels, rate, block_align, bits)


def _decode(raw: bytes, fmt: Format) -> np.ndarray:
    width = fmt.bits // 8
    if fmt.bits % 8 or width < 1 or fmt.block_align != width * fmt.channels:
        raise WavError(
            f"{fmt.bits} bits per sample in blocks of {fmt.block_align} bytes for {fmt.channels} channels"
        )
    usable = len(raw) - len(raw) % fmt.block_align
    data = np.frombuffer(raw[:usable], dtype=np.uint8)
    if fmt.tag == IEEE_FLOAT:
        if width not in (4, 8):
            raise WavError(f"floating-point samples of {fmt.bits} bits")
        values = data.view("<f4" if width == 4 else "<f8").astype(np.float64)
    elif fmt.tag == PCM:
        if width == 1:
            values = (data.astype(np.float64) - 128.0) / 128.0
        elif width == 2:
            values = data.view("<i2") / 32768.0
        elif width == 3:
            triples = data.reshape(-1, 3).astype(np.int32)
            joined = triples[:, 0] | (triples[:, 1] << 8) | (triples[:, 2] << 16)
            values = ((joined ^ 0x800000) - 0x800000) / float(1 << 23)
        elif width == 4:
            values = data.view("<i4") / float(1 << 31)
        else:
            raise WavError(f"integer samples of {fmt.bits} bits")
    else:
        raise WavError(
            f"format tag {fmt.tag}; only PCM (1) and IEEE float (3) are read"
        )
    return np.asarray(values, dtype=np.float64).reshape(-1, fmt.channels)


def parse(data: bytes) -> Wav:
    """The Wav held in the bytes of a file."""
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise WavError(
            f"the file starts with {data[:4]!r}...{data[8:12]!r}, not RIFF...WAVE"
        )
    fmt = None
    raw = None
    position = 12
    while position + 8 <= len(data):
        name = data[position : position + 4]
        size = struct.unpack_from("<I", data, position + 4)[0]
        body = data[position + 8 : position + 8 + size]
        if name == b"fmt ":
            fmt = _parse_fmt(body)
        elif name == b"data":
            raw = body
            if fmt is not None:
                break
        position += 8 + size + (size & 1)
    if fmt is None:
        raise WavError("no fmt chunk")
    if raw is None:
        raise WavError("no data chunk")
    encoding = "float" if fmt.tag == IEEE_FLOAT else "pcm"
    return Wav(fmt.rate, _decode(raw, fmt), fmt.bits, encoding)


def read(path: str | Path) -> Wav:
    return parse(Path(path).read_bytes())


def encode(rate: int, samples: np.ndarray) -> bytes:
    """A 16-bit PCM WAV file of the samples (one column per channel, or a 1-D mono signal)."""
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim == 1:
        samples = samples[:, None]
    channels = samples.shape[1]
    ints = np.clip(np.round(samples * 32768.0), -32768, 32767).astype("<i2")
    raw = ints.tobytes()
    block_align = 2 * channels
    fmt = struct.pack(
        "<HHIIHH", PCM, channels, rate, rate * block_align, block_align, 16
    )
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
    chunks += b"data" + struct.pack("<I", len(raw)) + raw + b"\0" * (len(raw) & 1)
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def write(path: str | Path, rate: int, samples: np.ndarray) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(rate, samples))
    return path
