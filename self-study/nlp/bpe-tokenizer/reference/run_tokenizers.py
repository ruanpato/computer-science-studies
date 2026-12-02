"""Trains the BPE of the library tokenizers on the texts of this work and writes tokenizers.json. It runs once.

The library is not in the python image. From the root of the repository, with the network, the treebank in data/ and
a folder for the library (about 3.4 MB to download):

    mkdir -p build/tokenizers
    docker run --rm -v "$PWD":/work -w /work/self-study/nlp/bpe-tokenizer computer-science-studies/python \
        sh -c 'uv pip install --no-cache --no-deps --only-binary :all: --require-hashes \
                   --target /work/build/tokenizers -r reference/requirements.txt &&
               PYTHONPATH=/work/build/tokenizers python reference/run_tokenizers.py'

The library receives the pieces of bpe/pieces.py one by one, and its own cut of the text is off; "cut" says in how
many test sentences the two cuts differ. Only this file imports the library.
"""

import json
import sys
from collections.abc import Mapping
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

import tokenizers
from tokenizers import models, pre_tokenizers, trainers

from bpe.corpus import Parts, load_sample, load_treebank
from bpe.pieces import count_pieces, split_pieces
from bpe.reference import (
    SAMPLE_MERGES,
    SAVED,
    TREEBANK_MERGES,
    digest,
    random_corpora,
)
from bpe.storage import escape


def byte_characters() -> list[str]:
    """The character that the library writes for each byte: itself when it is printable, or one from U+0100 on."""
    printable = {*range(0x21, 0x7F), *range(0xA1, 0xAD), *range(0xAE, 0x100)}
    others = iter(range(0x100, 0x200))
    return [chr(b) if b in printable else chr(next(others)) for b in range(256)]


CHARACTERS = byte_characters()
BYTE_OF = {character: value for value, character in enumerate(CHARACTERS)}


def token_bytes(token: str) -> bytes:
    return bytes(BYTE_OF[character] for character in token)


def learn(pieces: Mapping[bytes, int], merges: int, min_count: int = 2):
    """The tokenizer of the library and the lines of its merges, written as this work writes them."""
    tokenizer = tokenizers.Tokenizer(models.BPE())
    tokenizer.pre_tokenizer = pre_tokenizers.ByteLevel(
        add_prefix_space=False, use_regex=False
    )
    trainer = trainers.BpeTrainer(
        vocab_size=256 + merges,
        min_frequency=min_count,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        special_tokens=[],
        show_progress=False,
    )
    tokenizer.train_from_iterator(
        (piece.decode() for piece, times in pieces.items() for _ in range(times)),
        trainer,
    )
    learned = json.loads(tokenizer.to_str())["model"]["merges"]
    lines = [" ".join(escape(token_bytes(side)) for side in merge) for merge in learned]
    return tokenizer, lines


def results(parts: Parts, merges: int) -> tuple[dict, list[str], list[str]]:
    tokenizer, lines = learn(count_pieces(parts.train), merges)
    tokens = [
        [
            escape(token_bytes(token))
            for piece in split_pieces(text)
            for token in tokenizer.encode(piece).tokens
        ]
        for text in parts.test
    ]
    written = [" ".join(text) for text in tokens]
    numbers = {
        "merges": len(lines),
        "merges_sha256": digest(lines),
        "test_tokens": sum(map(len, tokens)),
        "test_sha256": digest(written),
    }
    return numbers, lines, written


def main() -> None:
    empty, _ = learn({}, 0)
    numbers = empty.get_vocab()
    sample, sample_merges, sample_tokens = results(load_sample(), SAMPLE_MERGES)
    treebank, _, _ = results(load_treebank(), TREEBANK_MERGES)
    own_cut = pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=True)
    test = load_treebank().test
    different = sum(
        [token_bytes(piece).decode() for piece, _ in own_cut.pre_tokenize_str(text)]
        != split_pieces(text)
        for text in test
    )
    data = {
        "library": {
            "name": "tokenizers",
            "version": tokenizers.__version__,
            "licence": "Apache-2.0",
        },
        "byte_order": [numbers[character] for character in CHARACTERS],
        "sample": sample | {"merge_lines": sample_merges, "test_lines": sample_tokens},
        "treebank": treebank,
        "random_sha256": digest(
            " | ".join(learn(corpus, 1000, 1)[1]) for corpus in random_corpora()
        ),
        "cut": {"test_sentences": len(test), "different": different},
    }
    text = json.dumps(data, ensure_ascii=False, indent=1)
    SAVED.write_text(text + "\n", encoding="utf-8", newline="\n")
    print(f"{SAVED}: {sample['merges']} and {treebank['merges']} merges")


if __name__ == "__main__":
    main()
