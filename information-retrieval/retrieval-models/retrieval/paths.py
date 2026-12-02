"""Where the queries and the judgements are. The documents and their index belong to ptindex."""

from pathlib import Path

from ptindex.paths import COLLECTION, DATA, INDEX, RULES, STOPWORDS, Dataset

WORK = Path(__file__).resolve().parent.parent
SAMPLE_QUERIES = WORK / "samples" / "queries.csv"
SAMPLE_JUDGEMENTS = WORK / "samples" / "judgements.csv"
BUILD = WORK / "build"

QUERIES = Dataset(
    "juristcu-queries",
    DATA / "juristcu-queries" / "query.csv",
    "47a585390b7ea8615710302484223164a702b5a1f0a9a978239e1581fa9f3f64",
    "the query file of the JurisTCU collection",
)
JUDGEMENTS = Dataset(
    "juristcu-judgements",
    DATA / "juristcu-judgements" / "qrel.csv",
    "f13ce8d99ecbb61400af8f77b9cf96c735c3bd2ccdeaac8345891f828a914118",
    "the relevance judgements of the JurisTCU collection",
)
DATASETS = (COLLECTION, RULES, STOPWORDS, QUERIES, JUDGEMENTS)
FETCH_ALL = "uv run tools/fetch_dataset.py " + " ".join(d.name for d in DATASETS)

__all__ = [
    "BUILD",
    "COLLECTION",
    "DATASETS",
    "FETCH_ALL",
    "INDEX",
    "JUDGEMENTS",
    "QUERIES",
    "SAMPLE_JUDGEMENTS",
    "SAMPLE_QUERIES",
]
