"""Every number of the worked examples of the concept note self-study/notes/markov-chain-monte-carlo.md, and the tables of
results of the README, in both languages."""

import math
import unittest
from pathlib import Path

import numpy as np

import mcmc  # noqa: F401  (puts the neighbouring works on the path)
from markov.chain import mermaid
from mcmc.diagnostics import rhat
from mcmc.finite import snacks
from mcmc.models import Hills, Mugs, Pastel, Ridge, Shelf
from mcmc.reference import against_pymc, load_reference
from mcmc.report import Plan, comparisons, health, race, sample

NOTES = Path(__file__).resolve().parents[3] / "notes"
ENGLISH = (NOTES / "markov-chain-monte-carlo.md").read_text(encoding="utf-8")
PORTUGUESE = (NOTES / "markov-chain-monte-carlo.pt-BR.md").read_text(encoding="utf-8")


WORK = Path(__file__).resolve().parents[1]
README = (WORK / "README.md").read_text(encoding="utf-8")
LEIAME = (WORK / "README.pt-BR.md").read_text(encoding="utf-8")


def swapped(text: str, decimal: str) -> str:
    """A number as Portuguese writes it: the comma and the point trade places."""
    return text.replace(",", ";").replace(".", decimal).replace(";", ".")


class Note(unittest.TestCase):
    def assert_says(self, *numbers: str) -> None:
        for number in numbers:
            self.assertIn(number, ENGLISH)
            forms = (swapped(number, ","), swapped(number, "{,}"))
            self.assertTrue(any(form in PORTUGUESE for form in forms), number)

    def test_the_mugs(self) -> None:
        posterior = Mugs().posterior
        self.assert_says(f"{posterior.mean:.4f}", f"{posterior.sd:.4f}")
        up, down = 1.2**16, 0.8**12
        self.assert_says(f"{up:.3f}", f"{down:.5f}", f"{up * down:.4f}")
        self.assert_says(f"{1 / (up * down):.4f}")
        logit = np.log(np.array([[0.6 / 0.4], [1.0]]))
        level = Mugs().log_density(logit)
        # In the coordinate of the sampler the density has the factor p (1 - p) besides.
        self.assertAlmostEqual(math.exp(level[0] - level[1]), up * down * 0.24 / 0.25)

    def test_the_snacks(self) -> None:
        chain, target = snacks()
        moves = [[0, 1 / 2, 1 / 2], [1 / 4, 1 / 4, 1 / 2], [1 / 6, 1 / 3, 1 / 2]]
        np.testing.assert_allclose(chain.transition, moves)
        np.testing.assert_allclose(target, [1 / 6, 1 / 3, 1 / 2])
        self.assertIn(mermaid(chain), ENGLISH)

    def test_the_table_of_the_scales(self) -> None:
        for scale in (0.05, 0.6, 2.4, 10, 30):
            run = sample(Mugs(), Plan(scale=scale))
            found = health(Mugs(), run)[0]
            row = (
                f"| {scale:g} | {run.acceptance:.1%} | {found.lag_one:.3f} "
                f"| {found.effective:,.0f} |"
            )
            self.assert_says(row)
        self.assertEqual(round(200 / math.pi * math.atan(2 / 2.4)), 44)

    def test_the_pasteis(self) -> None:
        model = Pastel()
        self.assertEqual(model.y.mean(), 117)
        self.assertEqual(((model.y - 117) ** 2).sum(), 1150)
        self.assertEqual((model.k, model.a), (13, 8))
        mean, variance = model.exact
        low, high = mean.interval()
        self.assert_says(f"{model.m:.2f}", f"{model.b:.2f}", f"{variance.mean:.2f}")
        self.assert_says(f"{mean.sd:.3f}", f"{low:.2f}", f"{high:.2f}")
        run = sample(model, Plan("gibbs"))
        found = {one.name: one for one in comparisons(model, run)}
        self.assert_says(
            f"{found['mean of mean'].simulated:.2f}",
            f"{found['mean of variance'].simulated:.2f}",
        )
        self.assertGreater(min(one.effective for one in health(model, run)), 18_000)

    def test_the_race_on_the_ridge(self) -> None:
        self.assertAlmostEqual(0.95**2, 0.9025)
        tau = (1 + 0.9025) / (1 - 0.9025)
        self.assert_says(f"{tau:.1f}", f"{20_000 / tau:,.0f}", "0.9025")
        found = {one.sampler: one for one in race(Ridge(), Plan())}
        for one in found.values():
            self.assert_says(f"| {one.effective:,.0f} | {one.run.evaluations * 4:,} |")
        self.assert_says(f"{found['metropolis'].run.acceptance:.1%}")
        self.assert_says(f"{found['hmc'].run.acceptance:.1%}")
        self.assert_says(f"{found['metropolis'].rhat:.3f}")

    def test_the_race_on_the_pasteis(self) -> None:
        found = {one.sampler: one for one in race(Pastel(), Plan())}
        self.assertEqual(f"{found['gibbs'].per_thousand:.0f}", "376")
        self.assertEqual(f"{found['hmc'].per_thousand:.0f}", "31")

    def test_rhat_by_hand(self) -> None:
        value = rhat(np.array([[0, 2, 0, 2], [2, 4, 2, 4]]))
        self.assertAlmostEqual(value, math.sqrt(7 / 6))
        self.assert_says(f"{value:.4f}")

    def test_the_hills(self) -> None:
        run = sample(Hills(), Plan(scale=0.3))
        self.assert_says(f"{health(Hills(), run)[0].rhat:.1f}")
        self.assertEqual(sorted(np.sign(run.draws.mean(axis=(1, 2)))), [-1, -1, 1, 1])
        self.assertAlmostEqual(0.3 * Hills.widths[0], 0.9)

    def test_the_shelf(self) -> None:
        a, b = Shelf().exact
        self.assert_says(f"{-a.mean:.3f}", f"{-b.mean:.3f}")


class Readme(unittest.TestCase):
    def assert_row(self, row: str) -> None:
        self.assertIn(row, README)
        self.assertIn(swapped(row, ","), LEIAME)

    def test_the_race_of_the_samplers(self) -> None:
        for model in (Pastel(), Shelf(), Ridge()):
            for one in race(model, Plan()):
                share = (
                    "100%" if one.sampler == "gibbs" else f"{one.run.acceptance:.1%}"
                )
                self.assert_row(
                    f"| {share} | {one.effective:,.0f} | {one.per_thousand:.1f} |"
                )

    def test_the_table_of_pymc(self) -> None:
        """The means and the intervals of both, with the digits of each row."""
        lines = against_pymc(load_reference())
        found = {(one.model, one.quantity, one.statistic): one for one in lines}
        for model, quantity, digits in (
            ("mugs", "p", (5, 3)),
            ("pastel", "mean", (2, 1)),
            ("pastel", "variance", (2, 1)),
            ("shelf", "a", (4, 3)),
            ("shelf", "b", (3, 3)),
            ("ridge", "x", (4, 2)),
        ):
            mean, low, high = (
                found[model, quantity, name] for name in ("mean", "low", "high")
            )
            means, ends = digits
            row = f"| {mean.ours.value:.{means}f} | {mean.theirs.value:.{means}f} |"
            self.assert_row(row)
            for pair in (
                (low.exact, high.exact),
                (low.ours.value, high.ours.value),
                (low.theirs.value, high.theirs.value),
            ):
                first, last = (f"{value:.{ends}f}" for value in pair)
                self.assertIn(f"| {first} to {last} |", README)
                self.assertIn(swapped(f"| {first} a {last} |", ","), LEIAME)
        self.assertLess(max(one.distance for one in lines), 1.45)


if __name__ == "__main__":
    unittest.main()
