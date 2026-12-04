"""Draws whole runs with Graphviz, reads the SVG images back and compares them with what the programs print.

The program writes the DOT files and render.sh draws them, as a person would do it. The classes and the ids of the
DOT files are in the SVG too, so an image tells which edges it highlights.
"""

import base64
import html
import re
import shutil
import subprocess
import unittest
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent.parent
FOLDER = HERE / "build" / "drawings-test"
GRAPHS = HERE.parent
BREAD = "../shortest-paths/graphs/bread-round.graph"
MARKET = "../shortest-paths/graphs/goblin-market.graph"
PERMITS = "../shortest-paths/graphs/permit-office.graph"
MUSEUM = "graphs/night-museum.graph"
SVG = "{http://www.w3.org/2000/svg}"
NEGATIVE_CYCLE = 1


def command(*words):
    """Runs a command in the folder of the work. The caller looks at how it ended."""
    return subprocess.run([*map(str, words)], cwd=HERE, capture_output=True, text=True, check=False)


def run(*arguments, code=0):
    """Runs the program and returns what it prints."""
    done = command("build/graph_drawings", *arguments)
    assert done.returncode == code and not done.stderr, f"{arguments}: {done.returncode} {done.stderr}"
    return done.stdout


class Image:
    """An SVG image of a step: the position, the style and the text of each vertex, and the style of each edge."""

    def __init__(self, path):
        self.vertices, self.edges = {}, {}
        for group in ElementTree.parse(path).getroot().iter(SVG + "g"):
            kind, _, style = group.get("class", "").partition(" ")
            texts = [text.text.strip() for text in group.iter(SVG + "text")]
            if kind == "node":
                first = group.find(SVG + "text")
                self.vertices[group.find(SVG + "title").text] = (style, texts, (first.get("x"), first.get("y")))
            elif kind == "edge":
                self.edges[group.get("id")] = (style, re.split("--|->", group.find(SVG + "title").text), texts)

    def positions(self):
        return {vertex: position for vertex, (_, _, position) in self.vertices.items()}

    def names(self, style):
        """The edges with a style, each as the names of its ends in alphabetical order."""
        name = {vertex: texts[0] for vertex, (_, texts, _) in self.vertices.items()}
        return sorted(
            tuple(sorted(name[end] for end in ends)) for found, ends, _ in self.edges.values() if found == style
        )


def draw(*arguments, code=0):
    """Runs the program with --dot and then render.sh. Returns what the program printed, and the images."""
    shutil.rmtree(FOLDER, ignore_errors=True)
    printed = run(*arguments, "--dot", FOLDER, code=code)
    rendered = command("sh", "render.sh", FOLDER)
    assert rendered.returncode == 0 and not rendered.stderr, rendered.stderr
    drawings = sorted(FOLDER.glob("frame-*.dot"))
    assert f"Wrote {len(drawings)} drawing" in printed
    return printed, [Image(drawing.with_suffix(".svg")) for drawing in drawings]


def pairs(text, separator):
    """ "a -> b, b -> c" as pairs of names in alphabetical order."""
    return sorted(tuple(sorted(pair.split(separator))) for pair in text.split(", ") if separator in pair)


class DrawnRuns(unittest.TestCase):
    """Each sample run draws without a word from Graphviz, keeps every vertex in its place, and ends with the answer."""

    def check(self, images):
        for image in images:
            self.assertEqual(image.positions(), images[0].positions())
            self.assertEqual(image.edges.keys(), images[0].edges.keys())

    def test_searches_end_with_their_tree(self):
        for search in ("bfs", "dfs"):
            for graph, start in ((MUSEUM, "Door"), (MUSEUM, "Vault"), (BREAD, "Mill"), (PERMITS, None)):
                start = start or re.search(r"(?m)^(?:vertex|edge) (\S+)", (HERE / graph).read_text()).group(1)
                with self.subTest(search=search, graph=graph, start=start):
                    printed, images = draw(search, graph, start)
                    self.check(images)
                    tree = pairs(re.search("(?m)^Tree: (.*)$", printed).group(1), " -> ")
                    self.assertTrue(tree)
                    self.assertEqual(images[-1].names("tree"), tree)
                    reached = re.search("(?m)^Order: (.*)$", printed).group(1).split(", ")
                    done = [texts[0] for style, texts, _ in images[-1].vertices.values() if style == "visited"]
                    self.assertEqual(sorted(done), sorted(reached))

    def test_spanning_trees_end_with_the_edges_that_the_program_lists(self):
        for arguments in (("prim", BREAD, "Mill"), ("kruskal", BREAD), ("prim", MUSEUM, "Door"), ("kruskal", MUSEUM)):
            with self.subTest(arguments=arguments):
                printed, images = draw(*arguments)
                self.check(images)
                tree = [tuple(sorted(edge)) for edge in re.findall(r"(?m)^  (\S+) -- (\S+) +\d+$", printed)]
                self.assertEqual(images[-1].names("tree"), sorted(tree))

    def test_paths_end_with_the_path_that_the_program_prints(self):
        for graph, start, end, steps in ((BREAD, "Bakery", "Swamp", True), (BREAD, "Dragon-Cave", "Bakery", False)):
            with self.subTest(graph=graph, start=start, end=end):
                printed, images = draw("path", graph, start, end, *(["--steps"] if steps else []))
                self.check(images)
                self.assertEqual(len(images) > 1, steps)
                path = re.search("(?m)^Path: (.*)$", printed).group(1).split(" -> ")
                self.assertEqual((path[0], path[-1]), (start, end))
                edges = sorted(tuple(sorted(edge)) for edge in pairwise(path))
                self.assertEqual(images[-1].names("selected"), edges)
                weights = [int(texts[0]) for style, _, texts in images[-1].edges.values() if style == "selected"]
                self.assertIn(f"costs {sum(weights)}\n", printed)

    def test_a_negative_cycle_is_drawn_instead_of_the_path(self):
        printed, images = draw("path", MARKET, "Purse", "Crown", "--steps", code=NEGATIVE_CYCLE)
        self.check(images)
        cycle = re.search("(?m)^Negative cycle: (.*)$", printed).group(1).split(" -> ")
        edges = sorted(tuple(sorted(edge)) for edge in pairwise(cycle))
        self.assertEqual(images[-1].names("selected"), edges)

    def test_names_with_characters_of_dot_and_html_come_out_as_they_are(self):
        names = ['"quoted"', "back\\nslash", "&amp;", "<b>bold</b>", "Pão-de-queijo", "]};", "*/", 12 * "W", 8 * "猫"]
        graph = FOLDER.parent / "names.graph"
        lines = [f"edge {a} {b}" for a, b in pairwise(names)]
        graph.write_text("directed\n" + "\n".join(lines) + "\n", encoding="utf-8")
        for arguments in (("dfs", graph, names[0]), ("path", graph, names[0], names[-1], "--steps")):
            _, images = draw(*arguments)
            self.check(images)
            for image in images:
                self.assertEqual([texts[0] for _, texts, _ in image.vertices.values()], names)
        page = (FOLDER / "frames.html").read_text(encoding="utf-8")
        self.assertIn(html.escape(f"Shortest path from {names[0]} to {names[-1]}", quote=True), page)
        captions = html.unescape("\n".join(re.findall("<figcaption>(.*)</figcaption>", page)))
        for name in names:
            self.assertIn(name, captions)


class SameTreesAsTheOtherPrograms(unittest.TestCase):
    """The drawn trees are those that graph-search and minimum-spanning-tree print for the same files."""

    def test_the_orders_of_graph_search(self):
        compared = 0  # with an incidence matrix its depth-first search uses a priority queue, and has another order
        for session in sorted((GRAPHS / "graph-search/tests/graph_search").glob("*.in")):
            expected = session.with_suffix(".expected").read_text()
            depth_first = re.findall(r"Depth-first search:\n(.*)", expected)
            breadth_first = re.findall(r"Current node: (\d+)\nFrontier: \{(.*)\}", expected)
            incidence = session.name.startswith("incidence")
            for deep, (start, wide) in zip(depth_first, breadth_first, strict=True):
                orders = {"dfs": re.findall(r"\d+", deep), "bfs": [start, *re.findall(r"\d+", wide)]}
                for search, order in orders.items():
                    if search == "dfs" and incidence:
                        continue
                    printed = run(search, session, start)
                    self.assertIn(f"\nOrder: {', '.join(order)}\n", printed, f"{search} {session.name} {start}")
                    compared += 1
        self.assertGreaterEqual(compared, 8)

    def test_the_trees_of_minimum_spanning_tree(self):
        compared = 0
        for session in sorted((GRAPHS / "minimum-spanning-tree/tests/minimum_spanning_tree").glob("case_*.in")):
            expected = session.with_suffix(".expected").read_text()
            # The session asks for Kruskal's algorithm and then for Prim's, from each vertex.
            for block, name, cost in re.findall(
                r"Weight +\n((?:\d+ - \d+ +-?\d+\n)+)(Cost = |Cost: )(-?\d+)", expected
            ):
                edges = [tuple(map(int, row)) for row in re.findall(r"(\d+) - (\d+) +(-?\d+)", block)]
                arguments = ("kruskal", session) if name == "Cost = " else ("prim", session, edges[0][0])
                printed = run(*arguments)
                tree = [tuple(map(int, row)) for row in re.findall(r"(?m)^  (\d+) -- (\d+) +(-?\d+)$", printed)]
                # The two programs may write the ends of an edge the other way round.
                tidy = [(min(a, b), max(a, b), weight) for a, b, weight in edges]
                self.assertEqual([(min(a, b), max(a, b), weight) for a, b, weight in tree], tidy, arguments)
                self.assertRegex(printed, rf"(?m)^  in all +{cost}$")
                compared += 1
        self.assertGreaterEqual(compared, 20)


class Page(unittest.TestCase):
    """frames.html has all the images inside, in order, and nothing that comes from a network."""

    def test_the_page_has_every_image(self):
        _, images = draw("kruskal", BREAD)
        page = (FOLDER / "frames.html").read_text(encoding="utf-8")
        inside = re.findall(r'<img alt="([^"]*)" src="data:image/svg\+xml;base64,([^"]*)">', page)
        self.assertEqual(len(inside), len(images))
        for number, (caption, data) in enumerate(inside):
            self.assertEqual(base64.b64decode(data), (FOLDER / f"frame-{number:03}.svg").read_bytes())
            self.assertTrue(caption.startswith(f"Step {number + 1} of {len(images)}: "), caption)
        self.assertNotRegex(page, 'https?://|src="(?!data:)')
        ElementTree.fromstring(
            re.search("(?s)<h1>.*</figure>", page)
            .group(0)
            .join(("<body>", "</body>"))
            .replace('">' + "<figcaption>", '"/><figcaption>')
        )

    def test_render_says_what_is_wrong(self):
        for arguments, text in (((), "the command is"), (("build/nowhere",), "has no frame-000.dot")):
            done = command("sh", "render.sh", *arguments)
            self.assertEqual(done.returncode, 1)
            self.assertIn(text, done.stderr)

    def test_a_file_that_is_not_dot_stops_the_rendering(self):
        shutil.rmtree(FOLDER, ignore_errors=True)
        FOLDER.mkdir(parents=True)
        (FOLDER / "frame-000.dot").write_text("graph {\n  a -- \n")
        done = command("sh", "render.sh", FOLDER)
        self.assertEqual(done.returncode, 1)
        self.assertIn("Graphviz could not draw", done.stderr)
        self.assertFalse((FOLDER / "frames.html").exists())


if __name__ == "__main__":
    unittest.main()
