"""The markup of Wikipedia taken away, the reader of a dump, and the first words of the real one."""

import bz2
import hashlib
import sys
import tempfile
import unittest
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wordvec.corpora import (
    WIKIPEDIA,
    checked,
    first_words,
    wikipedia_sentences,
    words_of,
)
from wordvec.wikitext import articles, paragraphs

ARTICLE = """{{Info/Ave
| nome = Pato Quincas
| imagem = {{!}} [[Ficheiro:Quincas.jpg|thumb]]
}}
[[Ficheiro:Lagoa.jpg|miniaturadaimagem|A [[lagoa]] de manhã]]
O '''pato Quincas''' é um [[Pato|pato]] da [[Vila Marreca]]<ref name="a">Jornal do Brejo, {{data|3|1}}.</ref>.<!-- mesmo? -->
Ele nada&nbsp;na lagoa,<ref name="b" /> canta e ''reclama'' do [https://example.org/ barulho]. {{carece de fontes}}

== Carreira ==
* primeiro item de uma lista
{| class="wikitable"
! ano !! corrida
|-
| 1999 || {{small|perdeu}}
|}
Perdeu a corrida de natação<br/>para um gato; foi {{convert|2|m}} por pouco.

== Ver também ==
Isto não é texto do artigo.
=== Ainda dentro ===
Nem isto.

== Vida pessoal ==
Gosta de [[bolo|bolos]] de fubá.

== Referências ==
Nada daqui entra.
[[Categoria:Patos]]
"""


def page(title: str, text: str, ns: int = 0, extra: str = "") -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;")
    return (
        f"<page><title>{title}</title><ns>{ns}</ns>{extra}"
        f"<revision><id>1</id><text>{text}</text></revision></page>"
    )


class MarkupTest(unittest.TestCase):
    def test_only_the_running_text_stays(self):
        self.assertEqual(
            paragraphs(ARTICLE),
            [
                "O pato Quincas é um pato da Vila Marreca.",
                "Ele nada na lagoa, canta e reclama do barulho.",
                "Perdeu a corrida de natação para um gato; foi por pouco.",
                "Gosta de bolos de fubá.",
            ],
        )

    def test_words_are_in_lower_case_without_numbers_and_punctuation(self):
        self.assertEqual(
            words_of("Em 1999, o guarda-chuva custou 3,5 patacas!"),
            ["em", "o", "guarda-chuva", "custou", "patacas"],
        )


class DumpTest(unittest.TestCase):
    def test_redirects_other_namespaces_and_repeated_sentences_are_skipped(self):
        dump = (
            '<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.10/"><siteinfo/>'
            + page("Quincas", "O pato nada. Ele canta & ri.")
            + page("Pato Quincas", "", extra='<redirect title="Quincas" />')
            + page("Discussão:Quincas", "Que pato!", ns=1)
            + page("Bigode", "O gato <ref>x</ref> dorme. O pato nada.")
            + "</mediawiki>"
        )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.xml.bz2"
            path.write_bytes(bz2.compress(dump.encode("utf-8")))
            self.assertEqual(
                list(articles(path)),
                [
                    ("Quincas", "O pato nada. Ele canta & ri."),
                    ("Bigode", "O gato <ref>x</ref> dorme. O pato nada."),
                ],
            )
            self.assertEqual(
                list(wikipedia_sentences(path)),
                [
                    ["o", "pato", "nada"],
                    ["ele", "canta", "ri"],
                    ["o", "gato", "dorme"],
                ],
            )

    def test_whole_sentences_are_taken_until_the_limit(self):
        sentences = [["a", "b"], ["c", "d", "e"], ["f", "g"]]
        self.assertEqual(list(first_words(sentences, 3)), sentences[:2])


@unittest.skipUnless(WIKIPEDIA.path.is_file(), "the text was not fetched")
class WikipediaTest(unittest.TestCase):
    def test_the_first_words_of_the_fetched_dump_are_always_the_same(self):
        path = checked(WIKIPEDIA)
        titles = [title for title, _ in islice(articles(path), 3)]
        sentences = list(first_words(wikipedia_sentences(path), 200_000))
        text = "\n".join(" ".join(sentence) for sentence in sentences)
        self.assertEqual(
            titles, ["Astronomia", "América Latina", "Albino Forjaz de Sampaio"]
        )
        self.assertEqual(len(sentences), 8229)
        self.assertEqual(
            hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "f0a861b0dd2b159150e7e496cd48fdccdf6db383a687ec7e1df78d91ac1510be",
        )


if __name__ == "__main__":
    unittest.main()
