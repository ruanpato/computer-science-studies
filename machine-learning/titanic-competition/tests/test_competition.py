"""With the competition files fetched: they are the files this work was written for, the analysis counts
what the README reports, the submission is valid, and the notebook runs from start to end. Skipped without
the files; nothing here prints or keeps a row."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

import numpy as np

from titanic import eda, evaluate, notebook, submission
from titanic.data import ZIP_PATH, competition_available, load_competition, outcomes
from titanic.features import as_matrix
from titanic.models import build

AVAILABLE = competition_available()


@unittest.skipUnless(AVAILABLE, f"the competition files are not at {ZIP_PATH}")
class CompetitionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.voyage = load_competition()
        cls.X = as_matrix(cls.voyage.train)
        cls.y = np.asarray(outcomes(cls.voyage.train))

    def test_the_lists_and_their_empty_fields(self):
        self.assertEqual((len(self.voyage.train), len(self.voyage.test)), (891, 418))
        self.assertEqual(int(self.y.sum()), 342)
        self.assertEqual(
            eda.empty_fields(self.voyage.train),
            {"age": 177, "fare": 0, "cabin": 687, "embarked": 2},
        )
        self.assertEqual(
            eda.empty_fields(self.voyage.test),
            {"age": 86, "fare": 1, "cabin": 327, "embarked": 0},
        )

    def test_survival_by_sex_as_the_readme_reports(self):
        groups = {
            g.value: (g.passengers, g.survivors)
            for g in eda.survival_by(self.voyage.train, eda.BY_NAME["sex"])
        }
        self.assertEqual(groups, {"female": (314, 233), "male": (577, 109)})

    def test_cross_validation_is_reproducible(self):
        first = evaluate.score(self.X, self.y, "logistic", seed=67)
        again = evaluate.score(self.X, self.y, "logistic", seed=67)
        np.testing.assert_array_equal(first.test, again.test)
        self.assertEqual(len(first.test), 25)

    def test_the_submission_is_valid_for_the_test_list(self):
        model = build("logistic").fit(self.X, self.y)
        ids = [p.passenger_id for p in self.voyage.test]
        text = submission.render(ids, model.predict(as_matrix(self.voyage.test)))
        self.assertEqual(submission.validate(text, ids), [])
        self.assertEqual(text.count("\n"), 419)

    def test_the_same_code_writes_the_same_submission_bytes(self):
        ids = [p.passenger_id for p in self.voyage.test]
        texts = [
            submission.render(
                ids,
                build("boosting")
                .fit(self.X, self.y)
                .predict(as_matrix(self.voyage.test)),
            )
            for _ in range(2)
        ]
        self.assertEqual(texts[0], texts[1])

    def test_the_notebook_runs_from_start_to_end_on_the_competition_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            inputs = folder / "input" / "titanic"
            inputs.mkdir(parents=True)
            with zipfile.ZipFile(ZIP_PATH) as archive:
                for name in ("train.csv", "test.csv"):
                    (inputs / name).write_bytes(archive.read(name))
            path = folder / "titanic.ipynb"
            notebook.write(path, "logistic")
            cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
            previous, saved_path, saved_modules = (
                Path.cwd(),
                list(sys.path),
                dict(sys.modules),
            )
            os.environ["TITANIC_INPUT"] = str(folder / "input")
            os.chdir(folder)
            try:
                # The cells import the package they wrote, so the package of the repository steps aside.
                for name in [
                    m for m in sys.modules if m == "titanic" or m.startswith("titanic.")
                ]:
                    del sys.modules[name]
                scope = {"__name__": "notebook"}
                with contextlib.redirect_stdout(io.StringIO()):
                    for cell in cells:
                        if cell["cell_type"] == "code":
                            code = compile("".join(cell["source"]), cell["id"], "exec")
                            exec(code, scope)  # noqa: S102
                written = folder / "submission.csv"
                ids = [p.passenger_id for p in self.voyage.test]
                self.assertEqual(submission.validate_file(written, ids), [])
            finally:
                os.chdir(previous)
                del os.environ["TITANIC_INPUT"]
                sys.path[:] = saved_path
                for name in [
                    m for m in sys.modules if m == "titanic" or m.startswith("titanic.")
                ]:
                    del sys.modules[name]
                sys.modules.update(
                    {
                        k: v
                        for k, v in saved_modules.items()
                        if k == "titanic" or k.startswith("titanic.")
                    }
                )


if __name__ == "__main__":
    unittest.main()
