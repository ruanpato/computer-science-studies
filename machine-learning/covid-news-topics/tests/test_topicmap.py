"""The map: distances by hand, points that keep them, and a page that holds words and numbers only."""

import json
import re
import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.spatial.distance import jensenshannon

from newstopics import gibbs
from newstopics.labels import Label
from newstopics.model import build, prepare
from newstopics.synthetic import SAMPLE_LIMITS, SAMPLE_SETTINGS, two_subjects
from newstopics.topicmap import distances, jensen_shannon, scale, write_map


class Distances(unittest.TestCase):
    def test_equal_and_disjoint_distributions(self) -> None:
        p, q = np.array([0.5, 0.5, 0, 0]), np.array([0, 0, 0.25, 0.75])
        self.assertEqual(jensen_shannon(p, p), 0)
        self.assertAlmostEqual(jensen_shannon(p, q), 1)

    def test_the_same_as_scipy(self) -> None:
        topics = np.random.default_rng(4).dirichlet(np.ones(20), size=5)
        table = distances(topics)
        for a in range(5):
            for b in range(5):
                expected = jensenshannon(topics[a], topics[b], base=2)
                self.assertAlmostEqual(table[a, b], expected, places=7)

    def test_points_of_a_plane_come_back_up_to_a_turn(self) -> None:
        plane = np.array([[0, 0], [3, 0], [0, 4], [3, 4], [1, 1]], dtype=float)
        table = np.linalg.norm(plane[:, None] - plane[None], axis=2)
        points, share = scale(table)
        found = np.linalg.norm(points[:, None] - points[None], axis=2)
        np.testing.assert_allclose(found, table, atol=1e-9)
        self.assertAlmostEqual(share, 1)


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        corpus = prepare(two_subjects()[0], SAMPLE_LIMITS)
        cls.model = build(corpus, gibbs.Settings(2, 102, **SAMPLE_SETTINGS))
        cls.labels = [Label("Baths </script>", tuple(cls.model.top()[0]), "why"), None]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "map.html"
            write_map(cls.model, cls.labels, path)
            cls.page = path.read_text(encoding="utf-8")
        line = re.search(r"^const DATA = (.*);$", cls.page, re.MULTILINE)
        assert line is not None
        cls.data = json.loads(line.group(1))

    def test_the_circles_hold_every_document(self) -> None:
        topics = self.data["topics"]
        self.assertEqual([t["documents"] for t in topics], self.model.sizes)
        self.assertEqual(sum(t["documents"] for t in topics), self.data["documents"])

    def test_only_words_numbers_weeks_and_labels(self) -> None:
        self.assertEqual(
            set(self.data),
            {"collection", "documents", "kept", "shown", "share", "topics", "weeks"},
        )
        self.assertEqual(
            set(self.data["topics"][0]),
            {"number", "documents", "npmi", "label", "x", "y", "words"},
        )
        self.assertLessEqual(set(self.data["share"]), set(self.model.words))

    def test_every_word_any_position_of_the_slider_needs_is_there(self) -> None:
        for t, topic in enumerate(self.data["topics"]):
            held = {word for word, _ in topic["words"]}
            for step in range(11):
                self.assertLessEqual(set(self.model.relevant(t, step / 10, 20)), held)

    def test_a_label_cannot_close_the_script(self) -> None:
        self.assertEqual(self.page.count("</script>"), 1)
        self.assertEqual(self.data["topics"][0]["label"], "Baths </script>")

    def test_nothing_comes_from_the_network(self) -> None:
        self.assertEqual(
            re.findall(r"https?://[^\"]+", self.page), ["http://www.w3.org/2000/svg"]
        )
        self.assertNotRegex(self.page, r"\b(src|href|import|fetch)\b")


if __name__ == "__main__":
    unittest.main()
