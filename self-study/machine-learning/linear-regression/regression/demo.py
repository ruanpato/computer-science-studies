"""A scripted session: seven scenes, each checked. It stops with exit status 1 at the first check that fails;
the scenes on the public dataset are skipped, with a note, when its file has not been fetched."""

from typing import TextIO

import numpy as np

from regression.closed_form import normal_equation, ridge
from regression.data import PUMPKIN_TRUE, MissingDatasetError, load
from regression.descent import descend
from regression.experiments import (
    STOCHASTIC,
    compare,
    descent_curves,
    minimum,
    paths,
    prepare,
    scaling_experiment,
)
from regression.gradient_check import check as gradient_check
from regression.lasso import lasso


def play(out: TextIO, style) -> int:
    from regression.cli import (
        comparison_lines,
        descent_lines,
        path_lines,
        scaling_lines,
        tolerance,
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
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return ok

    title("The gradient of J, checked by finite differences")
    say(
        "Gradient descent is only as good as its gradient. Compare 1/n X^T r + alpha/n w and mean(r)"
    )
    say(
        "with (J(w + h e_j) - J(w - h e_j)) / 2h at a random point: plain, with Ridge, and on a mini-batch."
    )
    errors = [
        gradient_check(1),
        gradient_check(2, alpha=3.0),
        gradient_check(3, alpha=3.0, batch=7),
    ]
    say("largest relative errors: " + ", ".join(f"{e:.1e}" for e in errors))
    print(file=out)
    if not check(
        max(errors) < 1e-6,
        "the three gradients agree with the finite differences to better than 1e-6",
    ):
        return 1

    title("The Gelato Galactico cart: how many cones will it sell?")
    say(
        "200 invented days on the beach of Vila Sossego: temperature, hours of sun, the price of a cone, the"
    )
    say(
        "distance from the water and the seagulls on the sand. Every solver beside scikit-learn's model:"
    )
    print(file=out)
    cart = load("ice-cream")
    show(comparison_lines(cart, 2026, 10.0, 1.0, style))
    rows = compare(prepare(cart, 2026), 10.0, 1.0)
    if not check(
        all(row.coef_gap <= tolerance(row.solver) for row in rows),
        "each solver agrees with scikit-learn within the tolerance of its kind",
    ):
        return 1

    title("Three ways down the same hill")
    say(
        "Batch descent takes one exact step per epoch; mini-batches and single rows take many noisy ones,"
    )
    say(
        "with a rate that shrinks as 1 / (1 + t/20). J - J* after each epoch, on the same days of ice cream:"
    )
    print(file=out)
    show(descent_lines(cart, 2026, None, STOCHASTIC, 30, style))
    say(
        "Without averaging, the noisy runs hover above J*: each step follows a few rows, not all of them."
    )
    say(
        "The comparison above averages the iterates of the last half of the epochs, which removes most of it."
    )
    print(file=out)
    p = prepare(cart, 2026)
    curves = descent_curves(p.X_train, p.y_train, [len(p.y_train), 1], 30, STOCHASTIC)
    best = minimum(p.X_train, p.y_train)
    batch_curve, single = curves
    if not check(
        bool(np.all(np.diff(batch_curve.gaps) <= 1e-12 * best))
        and batch_curve.gaps[-1] < 1e-9 * best
        and single.gaps[-1] < 5e-2 * best
        and single.gaps[-1] < 1e-3 * single.gaps[0],
        "with step 1/L the batch loss never rises and ends at J*; single rows end within 5% of J*, on the "
        "floor their noise allows",
    ):
        return 1

    title("The Vila Sossego pumpkin fair: twelve rumours, four facts")
    say(
        "120 invented pumpkins and twelve measurements. Water, rain, compost and days on the vine make a"
    )
    say(
        "pumpkin heavy; songs, gnomes, full moons and the rest are folklore. Lasso, from alpha_max down:"
    )
    print(file=out)
    fair = load("pumpkin-fair")
    ridge_path, lasso_path = paths(prepare(fair, 2026))
    show(path_lines(lasso_path, fair, style))
    q = prepare(fair, 2026)
    kept = np.flatnonzero(lasso(q.X_train, q.y_train, 1.5).model.coef_)
    from sklearn.linear_model import lasso_path as sklearn_lasso_path

    _, reference, _ = sklearn_lasso_path(
        q.X_train - q.X_train.mean(axis=0),
        q.y_train - q.y_train.mean(),
        alphas=lasso_path.alphas,
        tol=1e-12,
        max_iter=1_000_000,
    )
    gap = float(np.max(np.abs(reference.T - lasso_path.coefs)))
    if not check(
        set(kept) == set(np.flatnonzero(PUMPKIN_TRUE)) and gap < 1e-6,
        f"at alpha 1.5 Lasso keeps exactly the four real features; the path matches scikit-learn's to {gap:.1e}",
    ):
        return 1

    title("Ridge shrinks, but never to zero")
    say(
        "The same pumpkins with Ridge: every coefficient moves towards 0 as alpha grows, and none reaches it."
    )
    print(file=out)
    show(path_lines(ridge_path, fair, style))
    norms = np.linalg.norm(ridge_path.coefs, axis=1)
    if not check(
        bool(np.all(np.diff(norms) < 0)) and bool(np.all(ridge_path.coefs != 0)),
        "||w|| falls at every larger alpha, and no coefficient is exactly 0",
    ):
        return 1

    try:
        airfoil = load("airfoil")
    except MissingDatasetError as error:
        title("Airfoil Self-Noise: skipped")
        say(str(error))
        print(file=out)
        airfoil = None
    if airfoil is not None:
        title("Airfoil Self-Noise: the public dataset")
        say(
            "1503 measurements of blade sections in a wind tunnel (UCI, CC BY 4.0): frequency, angle, chord,"
        )
        say(
            "velocity and thickness against the sound pressure in dB. The same comparison:"
        )
        print(file=out)
        show(comparison_lines(airfoil, 2026, 10.0, 1.0, style))
        rows = compare(prepare(airfoil, 2026), 10.0, 1.0)
        if not check(
            all(row.coef_gap <= tolerance(row.solver) for row in rows),
            "each solver agrees with scikit-learn within the tolerance of its kind",
        ):
            return 1

    subject = airfoil if airfoil is not None else fair
    title(f"Why scale the features: {subject.name}")
    say(
        "The frequency runs to thousands of hertz and the thickness to thousandths of a metre. Batch descent"
        if airfoil is not None
        else "The water runs to hundreds of litres and the ribbons to a handful. Batch descent"
    )
    say(
        "with step 1/L on the raw numbers, on numbers squeezed into [0, 1] and on standardised ones:"
    )
    print(file=out)
    show(scaling_lines(subject, 2026, 5000, style))
    rows = {row.scaling: row for row in scaling_experiment(subject, 2026, 5000)}
    raw = prepare(subject, 2026, "none")
    exact = normal_equation(raw.X_train, raw.y_train, "qr")
    by_descent = descend(raw.X_train, raw.y_train, epochs=5000, tol=0.0).model
    if not check(
        rows["standard"].reached
        and rows["min-max"].reached
        and rows["standard"].iterations < rows["min-max"].iterations
        and not rows["none"].reached
        and np.allclose(exact.coef_, ridge(raw.X_train, raw.y_train, 0.0, "qr").coef_)
        and not np.allclose(by_descent.coef_, exact.coef_, rtol=1e-2),
        "standardised features converge first and raw ones not at all, while the normal equation does not care",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
