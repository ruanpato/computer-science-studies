"""Runs the two models with the libraries tokenizers and transformers and writes transformers.json. It runs once.

The libraries are not in the python image. From the root of the repository, with the network, the files of the README in data/
and a folder for the libraries (about 120 MB once installed):

    mkdir -p build/transformers
    docker run --rm -v "$PWD":/work -w /work/self-study/nlp/dense-retrieval computer-science-studies/python \
        sh -c 'uv pip install --no-cache --no-deps --only-binary :all: --require-hashes \
                   --target /work/build/transformers -r reference/requirements.txt &&
               PYTHONPATH=/work/build/transformers python reference/run_transformers.py'

The repository has the weights and the tokens alone, so the sizes of the model are given here by hand, from dense/qwen.py: with
a wrong one, transformers would not load the weights. Only this file imports the libraries.
"""

import json
import random
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

import tokenizers
import torch
import transformers
from safetensors.torch import load_file

from dense import paths
from dense.answers import conversation, prompt
from dense.passages import gazette, juristcu
from dense.qwen import Config
from dense.reference import NEW_TOKENS, PROMPTS, SAVED, TEXTS, digest, odd_texts
from dense.tokens import Subwords


def tokens_of(dataset, statements: list[str], odd: list[str]) -> dict:
    """The tokens of the statements of the collection and of the odd texts. The tests have the odd ones alone."""
    library = tokenizers.Tokenizer.from_file(str(dataset.path))
    ours = Subwords.read(dataset.path)
    texts = statements + odd
    theirs = [library.encode(text, add_special_tokens=False).ids for text in texts]
    return {
        "examples": [library.encode(t, add_special_tokens=False).ids for t in TEXTS],
        "texts": len(texts),
        "tokens": sum(len(row) for row in theirs),
        "odd sha256": digest(theirs[len(statements) :]),
        "different": sum(
            ours.encode(text) != row for text, row in zip(texts, theirs, strict=True)
        ),
    }


def model() -> transformers.Qwen2ForCausalLM:
    c = Config()
    made = transformers.Qwen2ForCausalLM(
        transformers.Qwen2Config(
            vocab_size=c.vocabulary,
            hidden_size=c.width,
            intermediate_size=c.inner,
            num_hidden_layers=c.layers,
            num_attention_heads=c.heads,
            num_key_value_heads=c.shared,
            max_position_embeddings=c.context,
            rms_norm_eps=c.epsilon,
            rope_parameters={"rope_type": "default", "rope_theta": c.turn},
            tie_word_embeddings=True,
        )
    ).float()
    found = made.load_state_dict(load_file(paths.LANGUAGE_MODEL.path), strict=False)
    assert found.missing_keys in ([], ["lm_head.weight"]) and not found.unexpected_keys
    made.tie_weights()
    return made.eval()


@torch.inference_mode()
def answers() -> list[dict]:
    tokens, language = Subwords.read(paths.LANGUAGE_TOKENS.path), model()
    stop = tokens.special["<|im_end|>"]
    passages = gazette().passages
    found = []
    for question, some in PROMPTS:
        ids = conversation(tokens, prompt(question, [passages[i] for i in some]))
        scores = language(torch.tensor([ids])).logits[0, -1]
        best = torch.topk(scores, 5)
        written = language.generate(
            torch.tensor([ids]),
            attention_mask=torch.ones(1, len(ids)),
            max_new_tokens=NEW_TOKENS,
            do_sample=False,
            eos_token_id=stop,
            pad_token_id=stop,
        )[0, len(ids) :].tolist()
        found.append(
            {
                "question": question,
                "tokens": len(ids),
                "best": best.indices.tolist(),
                "scores": [round(value, 4) for value in best.values.tolist()],
                "written": written[: written.index(stop)] if stop in written else written,
            }
        )  # fmt: skip
    return found


def main() -> None:
    texts = [passage.text for passage in juristcu().passages]
    odd = odd_texts(random.Random(162), 2000)
    saved = {
        "versions": {m.__name__: m.__version__ for m in (tokenizers, transformers, torch)},
        "sentence tokens": tokens_of(paths.SENTENCE_TOKENS, texts, odd),
        "language tokens": tokens_of(paths.LANGUAGE_TOKENS, texts, odd),
        "answers": answers(),
    }  # fmt: skip
    SAVED.write_text(
        json.dumps(saved, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(saved, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main()
