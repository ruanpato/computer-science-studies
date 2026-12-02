"""Trains gensim on the texts of this work, with the same settings, and writes its measures to gensim.json. It runs once,
outside the tests.

gensim is not in the python image and has no package for its Python 3.14, so this runs in the image of Python 3.13, with the
NumPy and the SciPy of the python image. From the root of the repository, with the network and a folder for the packages
(about 79 MB to download, besides the image):

    ./run self-study/nlp/word-embeddings run train               # writes the clean text of Wikipedia in build/
    docker run --rm -v "$PWD":/work -w /work/self-study/nlp/word-embeddings docker.io/library/python:3.13-slim-trixie \
        sh -c 'pip install --no-cache-dir --no-deps --target /work/build/gensim -r reference/requirements.txt &&
               PYTHONPATH=/work/build/gensim python reference/run_gensim.py'

On the invented text gensim runs on one thread and gives the same vectors again. On Wikipedia it uses four threads, which
write over each other, so another run gives slightly different numbers.
"""

import json
import sys
import tempfile
from pathlib import Path
from time import perf_counter

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

import gensim
import numpy as np
from gensim.models import KeyedVectors, Word2Vec

from wordvec.corpora import read
from wordvec.evaluation import group_cosines, purity, solve
from wordvec.runs import PLANS, groups_of, learn, relations_of
from wordvec.vectors import Vectors

WORDS = (
    "paris",
    "física",
    "guitarra",
    "janeiro",
    "azul",
    "cavalo",
    "chuva",
    "planeta",
)


def run(corpus: str, model: str, threads: int) -> dict:
    plan = PLANS[corpus]
    settings = plan.settings
    sentences = read(corpus, plan.words, print)
    began = perf_counter()
    trained = Word2Vec(
        sentences,
        vector_size=settings.size,
        window=settings.window,
        min_count=plan.min_count,
        sg=int(model == "skipgram"),
        negative=settings.negatives,
        ns_exponent=0.75,
        sample=settings.subsample,
        epochs=settings.epochs,
        # One rate for both models: gensim gives each neighbour of CBOW the whole gradient of the mean.
        alpha=settings.rate,
        min_alpha=settings.last_rate,
        seed=settings.seed,
        workers=threads,
    )
    seconds = perf_counter() - began
    vectors = Vectors(tuple(trained.wv.index_to_key), np.array(trained.wv.vectors))
    groups = groups_of(corpus)
    same, different = group_cosines(vectors, groups)
    measures = {
        "corpus": corpus,
        "model": model,
        "threads": threads,
        "seconds": round(seconds, 1),
        "vocabulary": len(vectors),
        "same_group": round(same, 4),
        "different_groups": round(different, 4),
        "purity": round(purity(vectors, groups), 4),
        "analogies": {
            score.relation: [score.asked, score.solved, score.within, score.baseline]
            for score in solve(vectors, relations_of(corpus))
        },
        "neighbours": {
            word: [found for found, _ in vectors.neighbours(word, 10)]
            for word in (WORDS if corpus != "village" else ("pastel", "patinho"))
            if word in vectors
        },
    }
    print(json.dumps(measures, ensure_ascii=False))
    return measures


def same_file() -> dict:
    """Whether gensim reads the file that this work writes, and the other way round, number by number."""
    vectors, _ = learn(PLANS["village"], checkpoints=0)
    with tempfile.TemporaryDirectory() as folder:
        mine, theirs = Path(folder) / "mine.txt", Path(folder) / "theirs.txt"
        vectors.save(mine)
        read_by_gensim = KeyedVectors.load_word2vec_format(str(mine), binary=False)
        read_by_gensim.save_word2vec_format(str(theirs), binary=False)
        read_back = Vectors.load(theirs)
    return {
        "gensim_reads_this_work": read_by_gensim.index_to_key == list(vectors.words)
        and bool(np.array_equal(read_by_gensim.vectors, vectors.matrix)),
        "this_work_reads_gensim": read_back.words == vectors.words
        and bool(np.array_equal(read_back.matrix, vectors.matrix)),
    }


def main() -> None:
    files = same_file()
    print(files)
    corpora = sys.argv[1:] or ["village", "wikipedia"]
    runs = [
        run(corpus, model, 1 if corpus == "village" else 4)
        for corpus in corpora
        for model in ("skipgram", "cbow")
    ]
    path = WORK / "reference" / "gensim.json"
    data = {
        "gensim": gensim.__version__,
        "numpy": np.__version__,
        "python": sys.version.split()[0],
        "files": files,
        "runs": runs,
    }
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    main()
