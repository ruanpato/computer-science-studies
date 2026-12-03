"""The numbers and the charts of the concept note and of the README, in both languages."""

import math
import re
import unittest
from pathlib import Path

from randomised import bloom, laws, miller_rabin, plots, quicksort, report, reservoir
from randomised import rsa as keys

WORK = Path(__file__).resolve().parents[1]
EXPECTED = WORK / "tests/expected"


def read(folder: Path, name: str) -> tuple[str, str]:
    return tuple(
        (folder / f"{name}{end}").read_text(encoding="utf-8")
        for end in (".md", ".pt-BR.md")
    )


NOTE = read(WORK.parent / "notes", "randomised-algorithms")
README = read(WORK, "README")


def saved(name: str) -> str:
    return (EXPECTED / name).read_text(encoding="utf-8")


def swapped(text: str, decimal: str = ",") -> str:
    """A number as Portuguese writes it: the comma and the point trade places."""
    return text.replace(",", ";").replace(".", decimal).replace(";", ".")


class Documents(unittest.TestCase):
    def assert_says(self, texts: tuple[str, str], *numbers: str) -> None:
        english, portuguese = texts
        for number in numbers:
            # The whole number, and not a part of a longer one.
            pattern = rf"(?<![\d.,}}]){re.escape(number)}(?!\d)"
            self.assertRegex(english, pattern)
            forms = (swapped(number), swapped(number, "{,}"))
            patterns = [rf"(?<![\d.,}}]){re.escape(form)}(?!\d)" for form in forms]
            self.assertRegex(portuguese, "|".join(patterns))

    def assert_row(self, texts: tuple[str, str], *cells: str) -> None:
        """A table has these cells, one after the other. "to" is "a" in Portuguese."""
        row = "| " + " | ".join(cells) + " |"
        self.assertIn(row, texts[0])
        self.assertIn(swapped(row).replace(" to ", " a "), texts[1])


class Quicksort(Documents):
    def test_the_expected_numbers(self) -> None:
        """Five items, and the table of the measured means."""
        self.assertEqual(str(quicksort.harmonic(5)), "137/60")
        self.assertEqual(str(quicksort.expected_comparisons(5)), "37/5")
        law = laws.quicksort_law(5)
        self.assertEqual([c for c, p in enumerate(law) if p][0::4], [6, 10])
        for line in saved("sort.txt").splitlines()[2:5]:
            n, measured, expected, low, _, high, _ = line.split()
            self.assert_row(NOTE, n, measured, expected, f"{low} to {high}")
        self.assert_says(NOTE, f"{quicksort.worst_comparisons(1000):,}", "647.85")
        self.assertEqual(f"{float(quicksort.expected_comparisons(100)):.2f}", "647.85")

    def test_the_luck(self) -> None:
        """The last lines of the command spread, and how the standard deviation grows."""
        mean, deviation, _, twice, worst = re.findall(
            r"\d[\d.]*(?:e-\d+)?", "\n".join(saved("spread.txt").splitlines()[-2:])
        )
        self.assert_says(NOTE, mean, deviation)
        for number in (twice, worst):
            digits, power = number.split("e-")
            for text, form in zip(
                NOTE, (digits, digits.replace(".", "{,}")), strict=True
            ):
                self.assertIn(rf"${form} \times 10^{{-{int(power)}}}$", text)
        limit = math.sqrt(7 - 4 * math.pi**2 / 6)
        self.assertEqual(f"{limit:.2f}", "0.65")
        self.assertEqual(f"{2 * math.log(2):.2f}", "1.39")


class MillerRabin(Documents):
    def test_the_worked_examples(self) -> None:
        """561, 91 and 341, step by step."""
        self.assertEqual(miller_rabin.decompose(561), (4, 35))
        steps = miller_rabin.sequence(561, 2)
        self.assertEqual([*steps, pow(steps[-1], 2, 561)], [263, 166, 67, 1, 1])
        for text in NOTE:
            for step in ("2^35 = 263", '["166"]', '["67"]', '["1"]'):
                self.assertIn(step, text)
        self.assertEqual(math.gcd(67 - 1, 561), 33)
        self.assertEqual([pow(a, 45, 91) for a in (2, 9, 10)], [57, 1, 90])
        self.assertEqual(miller_rabin.decompose(341), (2, 85))
        self.assertEqual(miller_rabin.sequence(341, 2), [32, 1])
        self.assertEqual(pow(2, 340, 341), 1)

    def test_the_liars(self) -> None:
        for line in saved("liars.txt").splitlines()[2:6]:
            n, factors, _, liars, share = re.split(r"\s{2,}", line)
            shown = factors.replace(" (Carmichael)", "").replace("*", r"\cdot")
            self.assert_row(NOTE, n, f"${shown}$", liars, share)
        self.assertEqual(miller_rabin.fermat_liars(561), 320)
        self.assertEqual((2 * 211 - 1, 211 * 421, 4 * 22_050), (421, 88_831, 210 * 420))

    def test_the_errors_and_the_limits(self) -> None:
        share = miller_rabin.composite_share(keys.LOW, keys.HIGH, 1)
        self.assert_says(NOTE, f"{100 * share:.3f}%")
        self.assertEqual(f"{4.0**-20:.1e}", "9.1e-13")
        self.assert_says(NOTE, "2,047", "1,373,653")
        for texts in (NOTE, README):
            self.assert_says(texts, f"{miller_rabin.LIMIT:,}")
        odd = range(keys.LOW + 1, keys.HIGH + 1, 2)
        primes = sum(map(miller_rabin.is_prime, odd))
        self.assert_says(NOTE, f"{len(odd):,}", f"{primes:,}", "46,340")
        self.assert_says(NOTE, f"{len(odd) / primes:.1f}")
        self.assertEqual(math.isqrt(2**31), keys.HIGH)

    def test_the_race(self) -> None:
        for prime, divisions, products in report.race_rows((4, 6, 8, 10, 12), 2026):
            self.assert_row(README, f"{prime:,}", f"{divisions:,}", f"{products:,}")

    def test_the_examples_of_the_readme(self) -> None:
        """The command prime, and the first line for security/rsa with its message."""
        key, message = keys.make_cases(1, report.Random(2026))[0]
        for text in README:
            self.assertIn(f"```text\n{saved('prime.txt')}```", text)
            self.assertIn(f'echo "{keys.line(key, message)}" | ./run security', text)
            self.assertRegex(text, rf"(prints|imprime) {message}\n")


class Bloom(Documents):
    def test_the_small_filter(self) -> None:
        """The table of the format, and the bits of the note."""
        lines = saved("bits.txt").splitlines()
        for line in lines[2:6]:
            key, plain, mixed, *positions = line.split()
            row = f"| `{key}` | `{plain}` | `{mixed}` | {', '.join(positions)} |"
            for text in README:
                self.assertIn(row, text)
        for text in NOTE:
            self.assertIn("```text\n" + "\n".join(lines[7:9]) + "\n```", text)
        for text in README:
            self.assertIn(f"`{lines[8].removeprefix('bytes').strip()}`", text)

    def test_the_rates(self) -> None:
        """The table of the README, and the one case of the note."""
        for line in saved("bloom.txt").splitlines()[3:10]:
            size, hashes, measured, exact, low, high = re.match(
                r"(\d+), k = (\d+) +(\S+) +(\S+) +(\S+) to (\S+)", line
            ).groups()
            self.assert_row(README, size, hashes, measured, exact, f"{low} to {high}")
        self.assert_says(README, "0.11%")
        self.assertIn("0.11%", saved("bloom.txt"))
        exact = laws.exact_rate(8000, 1000, 6)
        formula = bloom.false_positive_rate(8000, 1000, 6)
        self.assert_says(NOTE, f"{exact:.6f}", f"{formula:.6f}")

    def test_the_size(self) -> None:
        """What 1% and 0.1% cost, and the constants of the formulas."""
        bits = bloom.bits_needed(1000, 0.01)
        self.assert_says(NOTE, f"{bits / 1000:.2f}", f"{math.ceil(bits / 8):,}")
        self.assert_says(NOTE, f"{bloom.bits_needed(10**6, 0.001) / 10**6:.1f}")
        self.assertEqual(bloom.best_hashes(14.4), 10)
        self.assertEqual(f"{1 / math.log(2):.2f}", "1.44")
        self.assert_says(README, f"{0.5 ** math.log(2):.4f}")

    def test_the_hash_without_its_mixing_step(self) -> None:
        two, twelve = (
            check for check, _, _ in report.bloom_checks(1000, (2, 12), 50_000, "raw")
        )
        self.assert_says(NOTE, f"{100 * two.measured:.0f}%")
        self.assert_says(NOTE, f"{100 * two.expected:.1f}%")
        self.assertEqual(round(twelve.measured / twelve.expected, 1), 2.1)


class Reservoir(Documents):
    def test_the_costs(self) -> None:
        line = saved("reservoir.txt").splitlines()[-1]
        queue, slow, fast, changes = line.split()
        self.assert_says(NOTE, queue, slow, fast, changes)
        self.assertEqual(f"{reservoir.expected_changes(10**6, 5):.1f}", changes)


class Charts(Documents):
    def test_the_charts(self) -> None:
        """The three charts of the note are the ones that the command mermaid prints."""
        for chart in plots.mermaid(2026).values():
            for text in NOTE:
                self.assertIn(f"```mermaid\n{chart}\n```", text)

    def test_the_number_of_tests(self) -> None:
        """The README says how many tests there are."""
        files = (WORK / "tests").glob("test_*.py")
        count = sum(
            len(
                re.findall(
                    r"^ +def test_", path.read_text(encoding="utf-8"), re.MULTILINE
                )
            )
            for path in files
        )
        self.assertIn(f"ruff and the {count} tests", README[0])
        self.assertIn(f"ruff e os {count} testes", README[1])


if __name__ == "__main__":
    unittest.main()
