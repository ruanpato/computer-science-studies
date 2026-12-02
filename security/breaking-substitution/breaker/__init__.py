"""Breaks the substitution cipher of security/huffman-and-substitution by the frequencies of Portuguese.

That work is not installed anywhere: its folder is put on the import path here, so that coding.substitution is
the cipher under attack and not a copy of it.
"""

import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK.parent.parent
CIPHER_WORK = WORK.parent / "huffman-and-substitution"

if str(CIPHER_WORK) not in sys.path:
    sys.path.append(str(CIPHER_WORK))
