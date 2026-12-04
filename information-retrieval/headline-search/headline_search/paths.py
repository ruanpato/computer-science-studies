"""Where the headlines are. What the scraper printed, the collection and its index stay in data/, which Git
ignores; samples/ has the invented headlines."""

from pathlib import Path

from ptindex.paths import DATA, ROOT, RULES, STOPWORDS

WORK = Path(__file__).resolve().parent.parent
BUILD = WORK / "build"
SAMPLES = WORK / "samples"
SAMPLE_COLLECTION = SAMPLES / "headlines.csv"
SAMPLE_QUERIES = SAMPLES / "queries.csv"
SAMPLE_JUDGEMENTS = SAMPLES / "judgements.csv"
SAMPLE_SAME_NEWS = SAMPLES / "same-news.csv"

SCRAPER = ROOT / "self-study" / "news-scraper"
HEADLINES = DATA / "headlines"
CAPTURES = HEADLINES / "captures"
COLLECTION = HEADLINES / "headlines.csv"
INDEX = HEADLINES / "index"

FETCH = f"uv run tools/fetch_dataset.py {RULES.name} {STOPWORDS.name}"
