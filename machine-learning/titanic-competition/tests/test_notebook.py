"""The notebook for Kaggle holds the package as it is in the repository, and its first cell writes it out."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from titanic import notebook


class NotebookTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "titanic.ipynb"
        self.cells = notebook.write(self.path, "boosting")
        self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_an_nbformat_4_notebook(self):
        self.assertEqual((self.data["nbformat"], self.data["nbformat_minor"]), (4, 5))
        self.assertEqual(len(self.data["cells"]), self.cells)
        self.assertEqual(len({c["id"] for c in self.data["cells"]}), self.cells)
        for cell in self.data["cells"]:
            self.assertIn(cell["cell_type"], ("markdown", "code"))

    def test_the_chosen_model_is_the_one_predicted(self):
        code = "".join(
            "".join(c["source"]) for c in self.data["cells"] if c["cell_type"] == "code"
        )
        self.assertIn("MODEL = 'boosting'", code)
        self.assertIn("'predict'", code)

    def test_the_first_cell_writes_the_package_byte_for_byte(self):
        source = "".join(self.data["cells"][1]["source"])
        previous, path = Path.cwd(), list(sys.path)
        os.chdir(self.tmp.name)
        try:
            code = compile(source, "cell-2", "exec")
            with contextlib.redirect_stdout(io.StringIO()):
                exec(code, {"__name__": "notebook_cell"})  # noqa: S102
        finally:
            os.chdir(previous)
            sys.path[:] = path
        written = Path(self.tmp.name) / "titanic-competition" / "titanic"
        for name in notebook.MODULES:
            self.assertEqual(
                (written / name).read_text(encoding="utf-8"),
                (notebook.PACKAGE / name).read_text(encoding="utf-8"),
                name,
            )


if __name__ == "__main__":
    unittest.main()
