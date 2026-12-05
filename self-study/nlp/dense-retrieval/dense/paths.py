"""Where the two models are, and the check of each file against its SHA-256. The collection belongs to ptindex and the word
vectors to wordvec."""

from pathlib import Path

from ptindex.paths import DATA, ROOT, Dataset
from retrieval.paths import DATASETS as COLLECTION_DATASETS

WORK = Path(__file__).resolve().parents[1]
BUILD = WORK / "build"
SAMPLES = WORK / "samples"
WORD_VECTORS = ROOT / "self-study" / "nlp" / "word-embeddings" / "build" / "wikipedia-skipgram.txt"  # fmt: skip

SENTENCE_MODEL = Dataset(
    "granite-embedding-model",
    DATA / "granite-embedding-model" / "model.onnx",
    "68e592b160673d30250824c1116bc6ab33f70efb22b97c9e1d7ce1e69c1c9d70",
    "the model that turns a text into a vector",
)
SENTENCE_TOKENS = Dataset(
    "granite-embedding-tokenizer",
    DATA / "granite-embedding-tokenizer" / "tokenizer.json",
    "4f2842d568e2724370aec203652a42ac783c7937f8347a1a2cc7506d71f1582f",
    "the tokens of the model that turns a text into a vector",
)
LANGUAGE_MODEL = Dataset(
    "qwen2-5-instruct-model",
    DATA / "qwen2-5-instruct-model" / "model.safetensors",
    "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe",
    "the weights of the language model",
)
LANGUAGE_TOKENS = Dataset(
    "qwen2-5-instruct-tokenizer",
    DATA / "qwen2-5-instruct-tokenizer" / "tokenizer.json",
    "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539",
    "the tokens of the language model",
)
SENTENCE = (SENTENCE_MODEL, SENTENCE_TOKENS)
LANGUAGE = (LANGUAGE_MODEL, LANGUAGE_TOKENS)


def fetch_command(*datasets: Dataset) -> str:
    return "uv run tools/fetch_dataset.py " + " ".join(d.name for d in datasets)


FETCH_ALL = fetch_command(*COLLECTION_DATASETS, *SENTENCE, *LANGUAGE)
