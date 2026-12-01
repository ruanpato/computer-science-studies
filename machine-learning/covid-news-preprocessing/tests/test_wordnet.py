"""morphy on WordNet 3.0 compared with NLTK 3.10, word for word; runs only when WordNet has been fetched."""

import tarfile
import tempfile
import unittest
from pathlib import Path

from newsprep.lexicon import POS, Lemmatizer, read_wordnet
from newsprep.paths import WORDNET, DatasetChanged, available, checked

FETCHED = available(WORDNET)


def unpack_dict(folder: Path) -> Path:
    """The dict/ folder and the licence of the archive, for NLTK's reader, which needs plain files."""
    root = folder / "corpora" / "wordnet"
    root.mkdir(parents=True)
    with tarfile.open(WORDNET.path, "r:gz") as archive:
        for member in archive:
            name = member.name
            inside = name.removeprefix("WordNet-3.0/dict/")
            if member.isfile() and (
                ("/" not in inside and inside != name) or name == "WordNet-3.0/LICENSE"
            ):
                handle = archive.extractfile(member)
                assert handle is not None
                (root / Path(name).name).write_bytes(handle.read())
    return root


@unittest.skipUnless(FETCHED, f"WordNet 3.0 has not been fetched: {WORDNET.fetch}")
class AgainstNLTK(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        import nltk
        from nltk.corpus.reader.wordnet import WordNetCorpusReader
        from nltk.stem import WordNetLemmatizer

        cls.folder = tempfile.TemporaryDirectory()
        root = unpack_dict(Path(cls.folder.name))
        # NLTK 3.10 reads corpora only from the folders of nltk.data.path.
        nltk.data.path.insert(0, cls.folder.name)
        cls.reader = WordNetCorpusReader(str(root), None)
        cls.lexicon = read_wordnet()
        reader = cls.reader

        class Local(WordNetLemmatizer):
            def _morphy(self, form, pos, check_exceptions=True):
                return reader._morphy(form, pos, check_exceptions)

        cls.nltk_lemmatizer = Local()

    @classmethod
    def tearDownClass(cls) -> None:
        import nltk

        nltk.data.path.remove(cls.folder.name)
        cls.folder.cleanup()

    def words(self) -> list[str]:
        """Every form in the exception lists, every 3rd lemma, and every 5th lemma with each suffix the
        rules can detach, in a fixed order."""
        lemmas = sorted(self.lexicon.tagged)
        words = set(lemmas[::3])
        for pos in POS:
            words |= set(self.lexicon.exceptions[pos])
        for lemma in lemmas[::5]:
            for suffix in ("s", "es", "ies", "ves", "men", "ed", "ing", "er", "est"):
                words.add(lemma + suffix)
        return sorted(words)

    def test_the_lexicon_has_the_size_of_wordnet_3_0(self) -> None:
        self.assertEqual(
            self.lexicon.size(), {"n": 117798, "v": 11529, "a": 21479, "r": 4481}
        )
        self.assertEqual(
            {pos: len(table) for pos, table in self.lexicon.exceptions.items()},
            {"n": 2050, "v": 2401, "a": 1489, "r": 7},
        )

    def test_morphy_gives_the_lemmas_of_nltk_in_the_same_order(self) -> None:
        differences = []
        compared = 0
        for word in self.words():
            for pos in POS:
                compared += 1
                ours, theirs = (
                    self.lexicon.morphy(word, pos),
                    self.reader._morphy(word, pos),
                )
                if ours != theirs:
                    differences.append((word, pos, ours, theirs))
        self.assertGreater(compared, 300_000)
        self.assertEqual(differences[:10], [])

    def test_the_shortest_lemma_of_each_part_of_speech_is_nltk_lemmatize(self) -> None:
        for word in self.words()[::40]:
            for pos in POS:
                lemmas = self.lexicon.morphy(word, pos)
                ours = min(lemmas, key=len) if lemmas else word
                self.assertEqual(
                    ours, self.nltk_lemmatizer.lemmatize(word, pos), (word, pos)
                )

    def test_lemmas_of_words_common_in_the_news(self) -> None:
        lemmatizer = Lemmatizer(self.lexicon)
        expected = {
            "cases": "case",
            "died": "die",
            "children": "child",
            "hospitals": "hospital",
            "says": "say",
            "went": "go",
            "spreading": "spread",
            "care-workers": "care-worker",
            "covid-19": "covid-19",
        }
        self.assertEqual({w: lemmatizer.lemma(w) for w in expected}, expected)

    def test_a_changed_archive_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "WordNet-3.0.tar.gz"
            copy.write_bytes(WORDNET.path.read_bytes()[:-1])
            with self.assertRaisesRegex(DatasetChanged, "fetch it again"):
                checked(WORDNET, copy)


if __name__ == "__main__":
    unittest.main()
