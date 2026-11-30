"""A scripted session: nine scenes with the invented examples, each checked against NumPy or a known answer.

It stops with exit status 1 at the first check that fails.
"""

from dataclasses import replace
from pathlib import Path
from typing import TextIO

import numpy as np

from linear_algebra.conditioning import (
    condition_number,
    error_bound,
    hilbert_experiment,
    lauchli,
)
from linear_algebra.eigen import power_method, symmetric_eigenpairs
from linear_algebra.elimination import gaussian_elimination
from linear_algebra.errors import NotPositiveDefiniteError
from linear_algebra.formatting import Style, vector_line
from linear_algebra.least_squares import fit_polynomial, lstsq_normal, lstsq_qr
from linear_algebra.lu import lu_decompose
from linear_algebra.matrix_file import MatrixFile, read_matrix_file

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def play(out: TextIO, style: Style) -> int:
    from linear_algebra.cli import (
        compare_report,
        conditioning_report,
        eigen_report,
        fit_report,
        lu_report,
        solve_report,
    )

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(text: str) -> None:
        print(f"   {text}", file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}", file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        line = f"   checked: {text}" if ok else f"   FAILED: {text}"
        print(style.green(line) if ok else style.red(line), file=out)
        print(file=out)
        return ok

    def example(name: str) -> MatrixFile:
        return replace(read_matrix_file(EXAMPLES / name), description=())

    title("Gaussian elimination, step by step, in Madame Grizelda's potion shop")
    say(
        "Three herbs, three kinds of potion: the first column starts with a 0, so a row swap comes first."
    )
    print(file=out)
    potions = example("potion-shop.txt")
    show(solve_report(potions, "elimination", "partial", True, style))
    x = gaussian_elimination(potions.matrix, potions.right_side)
    if not check(
        np.allclose(x, [4, 5, 2], rtol=0, atol=1e-12),
        "she brewed 4 sleeping, 5 giggling and 2 levitation potions",
    ):
        return 1

    title("Why the swaps: a pivot of 1e-20")
    say(
        "For A = [[1e-20, 1], [1, 1]] and b = (1, 2) the solution is very close to (1, 1)."
    )
    say(
        "Without pivoting the multiplier is 1e20, and 1 - 1e20 rounds to -1e20: the first unknown is lost."
    )
    tiny = np.array([[1e-20, 1.0], [1.0, 1.0]])
    side = np.array([1.0, 2.0])
    naive = gaussian_elimination(tiny, side, pivoting="none")
    swapped = gaussian_elimination(tiny, side)
    say(f"without pivoting: x = ({naive[0]:.6f}, {naive[1]:.6f})")
    say(f"with pivoting:    x = ({swapped[0]:.6f}, {swapped[1]:.6f})")
    print(file=out)
    if not check(
        abs(naive[0]) < 1e-12 and np.allclose(swapped, [1, 1], atol=1e-12),
        "partial pivoting keeps every multiplier within [-1, 1] and recovers x_1 = 1",
    ):
        return 1

    title("LU of the goblin vault key: P A = L U, the determinant and the inverse")
    vault = example("goblin-vault.txt")
    show(lu_report(vault, style))
    factors = lu_decompose(vault.matrix)
    if not check(
        abs(factors.determinant() - np.linalg.det(vault.matrix)) <= 1e-12 * 236
        and round(factors.determinant()) == -236,
        "det A = -236, as numpy.linalg.det says: the lock opens",
    ):
        return 1

    title("Conditioning: the wobbly bridge over Gloomy Gorge")
    bridge = example("wobbly-bridge.txt")
    a, b = bridge.matrix, bridge.right_side
    nudged = b + np.array([0.0, 0.0001])
    before, after = gaussian_elimination(a, b), gaussian_elimination(a, nudged)
    kappa = condition_number(a)
    change_b = np.max(np.abs(nudged - b)) / np.max(np.abs(b))
    change_x = np.max(np.abs(after - before)) / np.max(np.abs(before))
    say(f"b = (2, 2.0001) gives x = {vector_line(before, 4)}")
    say(f"b = (2, 2.0002) gives x = {vector_line(after, 4)}")
    say(
        f"b changed by {change_b:.1e} of its size, x by {change_x:.1e}: a factor of {change_x / change_b:,.0f}, "
        f"within kappa_1(A) = {kappa:,.0f}."
    )
    print(file=out)
    if not check(
        change_x <= kappa * change_b * (1 + 1e-6) and change_x / change_b > 1e4,
        "the relative change of x is at most kappa times the relative change of b",
    ):
        return 1

    title("Conditioning: Hilbert matrices, and normal equations against QR")
    show(conditioning_report(12, style))
    rows = hilbert_experiment(list(range(2, 13)))
    if not check(
        all(
            max(row.error_elimination, row.error_numpy) <= error_bound(row.kappa, row.n)
            for row in rows
        )
        and rows[-1].error_elimination > 1e-6,
        "every error stays below n kappa eps, and by n = 12 most digits are gone, for NumPy too",
    ):
        return 1
    tall = lauchli(1e-8)
    try:
        lstsq_normal(tall, tall @ np.ones(2))
        normal_failed = False
    except NotPositiveDefiniteError:
        normal_failed = True
    if not check(
        normal_failed
        and np.allclose(lstsq_qr(tall, tall @ np.ones(2)), [1, 1], atol=1e-6),
        "for the Lauchli matrix the normal equations break down and QR finds x = (1, 1)",
    ):
        return 1

    title("Least squares: how fast is Sir Slimesalot?")
    snail = example("snail-race.txt")
    show(fit_report(snail, 1, style))
    t, y = snail.matrix[:, 0], snail.matrix[:, 1]
    want = np.polynomial.polynomial.polyfit(t, y, 1)
    if not check(
        np.allclose(fit_polynomial(t, y, 1, "normal"), want, rtol=1e-10)
        and np.allclose(fit_polynomial(t, y, 1, "qr"), want, rtol=1e-10),
        "both methods give numpy's line: about 3.12 cm per minute, from 1.97 cm ahead of the line",
    ):
        return 1

    title("The power method: who ends up with the gossip of Mossy Hollow?")
    gossip = example("cat-gossip.txt")
    show(eigen_report(gossip, None, None, style))
    pair = power_method(gossip.matrix)
    shares = pair.vector / np.sum(pair.vector)
    cats = ["Whiskers", "Mittens", "Duchess", "Captain Fluff"]
    say("In the long run each cat holds this share of the gossip:")
    for cat, share in zip(cats, shares, strict=True):
        say(f"  {cat:<16}{share:7.1%}")
    print(file=out)
    if not check(
        abs(pair.value - 1) < 1e-9
        and np.allclose(gossip.matrix @ shares, shares, atol=1e-9)
        and abs(np.sum(shares) - 1) < 1e-12,
        "the dominant eigenvalue of a column-stochastic matrix is 1, and A s = s for the shares s",
    ):
        return 1

    title("Deflation: the principal components of the dragons of the Smoky Valley")
    dragons = example("dragon-measurements.txt")
    show(eigen_report(dragons, 3, None, style))
    pairs = symmetric_eigenpairs(dragons.matrix, 3)
    vectors = np.column_stack([p.vector for p in pairs])
    total = float(np.trace(dragons.matrix))
    say(
        f"The first component, mostly wingspan and flame, explains {pairs[0].value / total:.1%} of the "
        "total variance."
    )
    print(file=out)
    if not check(
        np.allclose(vectors.T @ vectors, np.eye(3), atol=1e-9)
        and np.allclose(
            sorted(p.value for p in pairs),
            np.linalg.eigvalsh(dragons.matrix),
            rtol=1e-9,
        ),
        "the three eigenvectors are orthonormal and the eigenvalues are numpy.linalg.eigvalsh's",
    ):
        return 1

    title("Every routine against NumPy on random matrices from a seed")
    lines, passed = compare_report([3, 10, 30], 5, 2026, style)
    show(lines)
    if not check(passed, "every routine agrees with NumPy to better than 1e-9"):
        return 1

    print(style.bold(f"All {scene} scenes checked."), file=out)
    return 0
