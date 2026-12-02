"""The worked examples of the concept note, in both languages, against the program."""

import unittest

import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_score

from titanic.data import WORK, load_sample, outcomes
from titanic.features import FeatureBuilder, as_matrix
from titanic.models import GroupMajority, build

NOTES = WORK.parent / "notes"
SAMPLE = load_sample()
X = as_matrix(SAMPLE)
Y = np.asarray(outcomes(SAMPLE))
FOLDS = list(StratifiedKFold(4, shuffle=True, random_state=67).split(X, Y))


class NoteTest(unittest.TestCase):
    def test_both_languages_exist(self):
        for name in (
            "supervised-learning-on-a-table.md",
            "supervised-learning-on-a-table.pt-BR.md",
        ):
            self.assertTrue((NOTES / name).is_file(), name)

    def test_the_baselines(self):
        self.assertEqual(int(Y.sum()), 9)
        rule = GroupMajority("sex").fit(X, Y)
        self.assertEqual(float((rule.predict(X) == Y).mean()), 15 / 16)

    def test_what_fit_learns(self):
        builder = FeatureBuilder().fit(X)
        self.assertEqual(
            builder.age_by_title_,
            {"Master": 4.0, "Miss": 21.5, "Mr": 26.0, "Mrs": 38.0, "Rare": 55.0},
        )
        self.assertAlmostEqual(builder.fare_by_class_[3], 12.37)
        self.assertAlmostEqual(float(np.log1p(12.37)), 2.59, places=2)

    def test_the_four_folds_of_the_diagram(self):
        folds = [sorted(SAMPLE[i].passenger_id for i in test) for _, test in FOLDS]
        self.assertEqual(
            folds, [[1, 5, 9, 12], [2, 11, 15, 16], [4, 6, 10, 13], [3, 7, 8, 14]]
        )
        self.assertEqual([int(Y[test].sum()) for _, test in FOLDS], [2, 2, 2, 3])
        for name in (
            "supervised-learning-on-a-table.md",
            "supervised-learning-on-a-table.pt-BR.md",
        ):
            text = (NOTES / name).read_text(encoding="utf-8")
            for fold in folds:
                self.assertIn(", ".join(str(i) for i in fold), text, name)

    def test_leakage_example(self):
        train, _ = FOLDS[3]
        self.assertEqual(FeatureBuilder().fit(X[train]).age_by_title_["Miss"], 19.0)

    def test_the_rule_by_sex_on_the_four_folds(self):
        scores = cross_val_score(
            build("sex-majority"),
            X,
            Y,
            cv=StratifiedKFold(4, shuffle=True, random_state=67),
        )
        self.assertEqual(list(scores), [1.0, 0.75, 1.0, 1.0])


if __name__ == "__main__":
    unittest.main()
