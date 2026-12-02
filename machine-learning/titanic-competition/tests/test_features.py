"""Feature engineering on hand-written passengers: titles, families, decks, and the filling of empty fields
with what fit learned, and only that."""

import unittest

import numpy as np

from titanic.data import Passenger, load_sample
from titanic.features import (
    BASIC,
    ENGINEERED,
    FeatureBuilder,
    as_matrix,
    deck_of,
    family_kind,
    make_encoder,
    raw_title,
    title_group,
)


def passenger(
    pid,
    name,
    sex="male",
    age=None,
    pclass=3,
    sibsp=0,
    parch=0,
    fare=8.0,
    cabin=None,
    embarked="S",
):
    return Passenger(
        pid,
        pclass,
        name,
        sex,
        age,
        sibsp,
        parch,
        f"DUCK {pid}",
        fare,
        cabin,
        embarked,
        0,
    )


class TitleTest(unittest.TestCase):
    def test_the_honorific_between_the_comma_and_the_full_stop(self):
        cases = {
            "Fizzwick, Miss. Tansy": "Miss",
            "Crumpet, the Grand Duchess. Marmalade (Tiddlywink)": "the Grand Duchess",
            "Pennyfeather, Mrs. Ottoline (Ottoline Marmalade)": "Mrs",
            "Gubbins, Capt. Horatio Pickle": "Capt",
            "Nobody Inparticular": "",
        }
        for name, title in cases.items():
            self.assertEqual(raw_title(name), title, name)

    def test_five_groups(self):
        cases = {
            "Mr": "Mr",
            "Mme": "Mrs",
            "Mlle": "Miss",
            "Ms": "Miss",
            "Master": "Master",
            "Dr": "Rare",
            "the Grand Duchess": "Rare",
            "": "Rare",
        }
        for title, group in cases.items():
            self.assertEqual(title_group(title), group, title)


class SmallFeaturesTest(unittest.TestCase):
    def test_family_kinds(self):
        self.assertEqual(
            [family_kind(n) for n in (1, 2, 4, 5, 11)],
            ["alone", "small", "small", "large", "large"],
        )

    def test_decks(self):
        self.assertEqual(deck_of("C23 C25"), "C")
        self.assertEqual(deck_of("f2"), "F")
        self.assertEqual(deck_of(None), "unknown")
        self.assertEqual(deck_of(""), "unknown")
        self.assertEqual(deck_of("42"), "unknown")


class FeatureBuilderTest(unittest.TestCase):
    def setUp(self):
        self.sample = load_sample()
        self.builder = FeatureBuilder().fit(as_matrix(self.sample))
        self.rows = {
            p.passenger_id: dict(zip(ENGINEERED, row, strict=True))
            for p, row in zip(
                self.sample, self.builder.transform(as_matrix(self.sample)), strict=True
            )
        }

    def test_fit_learns_medians_by_title_and_class_and_the_most_common_port(self):
        self.assertEqual(
            self.builder.age_by_title_["Miss"], 21.5
        )  # Quibble 24 and Tumbleweed 19
        self.assertEqual(self.builder.age_by_title_["Master"], 4.0)  # 0.83, 4 and 8
        self.assertAlmostEqual(
            self.builder.fare_by_class_[3], 12.37
        )  # between 9.5 and 15.24
        self.assertEqual(self.builder.embarked_mode_, "S")

    def test_empty_fields_are_filled_and_flagged(self):
        fizzwick, rev, gubbins, quibble = (
            self.rows[3],
            self.rows[9],
            self.rows[11],
            self.rows[8],
        )
        self.assertEqual((fizzwick["age"], fizzwick["age_missing"]), (21.5, 1.0))
        self.assertEqual(rev["age"], self.builder.age_by_title_["Rare"])
        self.assertAlmostEqual(gubbins["fare"], np.log1p(12.37))
        self.assertEqual(quibble["embarked"], "S")

    def test_derived_features(self):
        self.assertEqual(
            (self.rows[4]["family_size"], self.rows[4]["family"]), (6.0, "large")
        )
        self.assertEqual(
            (self.rows[2]["deck"], self.rows[2]["cabin_known"]), ("C", 1.0)
        )
        self.assertEqual(self.rows[6]["title"], "Rare")
        self.assertEqual(self.rows[10]["title"], "Mrs")  # Mme Bramblesnatch
        self.assertEqual(self.rows[1]["pclass"], "3")

    def test_transform_uses_only_what_fit_learned(self):
        few = [
            passenger(1, "Duck, Mr. Donald", age=20.0),
            passenger(2, "Goose, Mr. Gander", age=40.0),
            passenger(3, "Swan, Miss. Odette", sex="female", age=18.0, embarked="Q"),
        ]
        builder = FeatureBuilder().fit(as_matrix(few))
        newcomer = passenger(
            4, "Gull, Mr. Jonathan", age=None, fare=None, pclass=1, embarked=None
        )
        (row,) = builder.transform(as_matrix([newcomer]))
        features = dict(zip(ENGINEERED, row, strict=True))
        self.assertEqual(
            features["age"], 30.0
        )  # the median of the two Misters seen in fit
        self.assertAlmostEqual(
            features["fare"], np.log1p(8.0)
        )  # no first class in fit: the median of all
        self.assertEqual(features["embarked"], "S")
        self.assertEqual(builder.age_by_title_, {"Miss": 18.0, "Mr": 30.0})

    def test_a_tie_between_ports_goes_to_the_first_alphabetically(self):
        tie = [
            passenger(1, "A, Mr. B", embarked="S"),
            passenger(2, "C, Mr. D", embarked="Q"),
        ]
        self.assertEqual(FeatureBuilder().fit(as_matrix(tie)).embarked_mode_, "Q")
        self.assertEqual(FeatureBuilder().fit(as_matrix(tie[::-1])).embarked_mode_, "Q")

    def test_age_by_everybody_when_asked(self):
        builder = FeatureBuilder(age_by_title=False).fit(as_matrix(self.sample))
        self.assertEqual(
            builder.fill_age("Fizzwick, Miss. Tansy", None), builder.age_median_
        )

    def test_a_chosen_set_of_columns(self):
        out = FeatureBuilder(BASIC).fit_transform(as_matrix(self.sample))
        self.assertEqual(out.shape, (16, len(BASIC)))
        self.assertEqual(
            list(
                FeatureBuilder(BASIC)
                .fit(as_matrix(self.sample))
                .get_feature_names_out()
            ),
            list(BASIC),
        )

    def test_unknown_features_are_named(self):
        with self.assertRaisesRegex(ValueError, "unknown features: shoe_size"):
            FeatureBuilder(("sex", "shoe_size")).fit(as_matrix(self.sample))

    def test_transform_before_fit_says_so(self):
        with self.assertRaisesRegex(RuntimeError, "before fit"):
            FeatureBuilder().transform(as_matrix(self.sample))


class EncoderTest(unittest.TestCase):
    def test_numbers_are_scaled_and_categories_one_hot(self):
        sample = as_matrix(load_sample())
        features = FeatureBuilder().fit_transform(sample)
        encoded = make_encoder().fit_transform(features)
        self.assertEqual(encoded.shape[0], 16)
        numeric = encoded[:, :5]  # age, age_missing, fare, family_size, cabin_known
        np.testing.assert_allclose(numeric.mean(axis=0), 0.0, atol=1e-12)

    def test_a_category_not_seen_in_fit_becomes_zeros(self):
        sample = as_matrix(load_sample())
        builder = FeatureBuilder().fit(sample)
        encoder = make_encoder().fit(builder.transform(sample))
        stranger = passenger(99, "Albatross, Mr. Ancient", cabin="T1")
        encoded = encoder.transform(builder.transform(as_matrix([stranger])))
        self.assertEqual(
            encoded.shape[1], encoder.transform(builder.transform(sample)).shape[1]
        )


if __name__ == "__main__":
    unittest.main()
