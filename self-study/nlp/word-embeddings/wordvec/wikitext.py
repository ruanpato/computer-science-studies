"""The articles of a Wikipedia dump as plain paragraphs: the XML read as a stream, and the markup taken away.

The markup of a wiki nests: a template may hold links that hold templates. Each rule below removes or replaces the
innermost pieces and runs again until nothing changes, so that no real parser is needed. What is not running text (tables,
lists, captions, references and the closing sections with links) is dropped.
"""

import bz2
import html
import re
from collections.abc import Iterator
from pathlib import Path
from xml.etree import ElementTree

# Elements whose content is not text, with the content, and elements without content.
BLOCKS = re.compile(
    r"<(ref|math|gallery|table|timeline|code|syntaxhighlight|source|pre|nowiki|score|imagemap|chem)\b[^<>]*?"
    r"(?:/>|>.*?</\1\s*>)",
    re.DOTALL | re.IGNORECASE,
)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
BREAK = re.compile(
    r"</?(?:br|p|div|li|td|tr|center|blockquote|poem)\b[^<>]*>", re.IGNORECASE
)
TAG = re.compile(r"</?[a-zA-Z][^<>]*>")
TEMPLATE = re.compile(r"\{\{[^{}]*\}\}")
TABLE = re.compile(r"\{\|(?:(?!\{\||\|\}).)*\|\}", re.DOTALL)
LINK = re.compile(r"\[\[([^\[\]]*)\]\]")
EXTERNAL = re.compile(r"\[(?:https?:)?//[^\s\]]+\s*([^\]]*)\]")
ADDRESS = re.compile(r"https?://\S+")
QUOTES = re.compile(r"'{2,}")
HEADING = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$")
# Links to these namespaces are pictures, sounds and categories, and not words of the sentence.
NAMESPACES = re.compile(
    r"^\s*:?\s*(?:ficheiro|arquivo|imagem|file|image|categoria|category|multimédia|media)\s*:",
    re.IGNORECASE,
)
LAST_SECTIONS = re.compile(
    r"^(?:refer[êe]ncias|notas|ver também|ligações externas|bibliografia|leitura|fontes|galeria|discografia)",
    re.IGNORECASE,
)


def until_stable(pattern: re.Pattern[str], replacement, text: str) -> str:
    while True:
        text, changes = pattern.subn(replacement, text)
        if not changes:
            return text


def _link(match: re.Match[str]) -> str:
    inside = match.group(1)
    return "" if NAMESPACES.match(inside) else inside.rpartition("|")[2]


def paragraphs(markup: str) -> list[str]:
    """The paragraphs of running text of an article."""
    text = COMMENT.sub("", markup)
    text = BLOCKS.sub("", text)
    text = until_stable(TEMPLATE, "", text)
    text = until_stable(TABLE, "", text)
    text = until_stable(LINK, _link, text)
    text = EXTERNAL.sub(r"\1", text)
    text = ADDRESS.sub("", TAG.sub("", BREAK.sub(" ", text)))
    text = html.unescape(QUOTES.sub("", text)).replace("\xa0", " ")
    kept, level = [], 0  # `level` is the one of the closing section being skipped, or 0
    for line in text.split("\n"):
        heading = HEADING.match(line.strip())
        if heading:
            depth = len(heading.group(1))
            if level == 0 or depth <= level:
                level = depth if LAST_SECTIONS.match(heading.group(2)) else 0
            continue
        line = line.strip()
        if level or not line or line[0] in "*#;:|!{}=[]":
            continue
        kept.append(" ".join(line.split()))
    return kept


def articles(path: Path) -> Iterator[tuple[str, str]]:
    """The title and the markup of each article of a dump compressed with bzip2, without redirects and without the pages
    of other namespaces (talk, templates, help). One page is in memory at a time."""
    with bz2.open(path) as file:
        events = ElementTree.iterparse(file, events=("start", "end"))
        _, root = next(events)
        for event, element in events:
            if event == "start" or not element.tag.endswith("}page"):
                continue
            space = element.tag[: -len("page")]
            if (
                element.findtext(f"{space}ns") == "0"
                and element.find(f"{space}redirect") is None
            ):
                markup = element.findtext(f"{space}revision/{space}text") or ""
                yield element.findtext(f"{space}title") or "", markup
            root.clear()
