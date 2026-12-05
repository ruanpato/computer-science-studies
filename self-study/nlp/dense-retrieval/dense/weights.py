"""The weights of a model in the format safetensors: eight bytes with the length of a JSON header, the header, which has the
type, the shape and the place of each tensor, and then the numbers."""

import json
import math
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

# The type in the file, the one that NumPy reads its bytes with, and the one that PyTorch sees in them.
TYPES = {
    "F32": (np.float32, torch.float32),
    "F16": (np.float16, torch.float16),
    "BF16": (np.int16, torch.bfloat16),  # NumPy has no such type; the bits are the same
}


def read(path: Path) -> dict[str, Tensor]:
    """Every tensor of a file, as 32-bit floats."""
    with open(path, "rb") as file:
        length = int.from_bytes(file.read(8), "little")
        if length > path.stat().st_size - 8:
            raise ValueError(f"{path} is not a file of weights, or it was cut")
        header = json.loads(file.read(length))
    header.pop("__metadata__", None)
    data = np.memmap(path, dtype=np.uint8, mode="r", offset=8 + length)
    found = {}
    for name, entry in header.items():
        start, end = entry["data_offsets"]
        kind, seen = TYPES[entry["dtype"]]
        if math.prod(entry["shape"]) * np.dtype(kind).itemsize != end - start:
            raise ValueError(f"{path}: {name} does not have the size of its shape")
        numbers = np.array(data[start:end]).view(kind)
        found[name] = (
            torch.from_numpy(numbers).view(seen).float().reshape(entry["shape"])
        )
    return found
