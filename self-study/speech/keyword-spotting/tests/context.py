"""Puts the folder of the work in the path and fixes the threads of PyTorch."""

import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
if str(WORK) not in sys.path:
    sys.path.insert(0, str(WORK))

try:
    import torch

    torch.set_num_threads(1)
except ImportError:
    torch = None
