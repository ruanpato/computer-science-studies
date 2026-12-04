"""The machines of scikit-learn on the same data, and the problem that each of its classes solves.

With hinge losses h_i = max(0, 1 - y_i f(x_i)) and n samples:

- SVC:                          |w|^2 / 2 + C sum h_i                     (ours, and the textbooks')
- LinearSVC(loss="hinge"):      |w|^2 / 2 + b^2 / 2 + C sum h_i           ours with intercept="penalised"
- LinearSVC(), as it comes:     |w|^2 / 2 + b^2 / 2 + C sum h_i^2

SGDClassifier(loss="hinge", alpha) has alpha |w|^2 / 2 + (1/n) sum h_i, the first one divided by n C when
alpha = 1 / (n C). Its answer changes with the order of the samples, so it has no row here.
"""

from dataclasses import dataclass

import numpy as np

from svm.experiments import KERNELS, Parts
from svm.linear import LinearSVM
from svm.machine import KernelSVM
from svm.objective import certificate, hinge, signs


@dataclass(frozen=True)
class Row:
    """Two fitted machines: the value of the problem at each solution and how far each can be from the least one (the
    two gaps added up), the largest difference of f on the new samples, the support vectors, the share of equal answers
    and the accuracies."""

    model: str
    ours: float
    reference: float
    gaps: float
    apart: float
    support: tuple[int, int] | None
    agreement: float
    accuracy: tuple[float, float]


def _row(name: str, ours, theirs, data: Parts, values, support) -> Row:
    p, q = ours.predict(data.X_new), theirs.predict(data.X_new)
    f, g = ours.decision_function(data.X_new), theirs.decision_function(data.X_new)
    return Row(
        name,
        *values,
        float(np.max(np.abs(f - g))),
        support,
        float(np.mean(p == q)),
        (float(np.mean(p == data.y_new)), float(np.mean(q == data.y_new))),
    )


def compare_kernels(data: Parts, C: float, tol: float = 1e-6) -> list[Row]:
    """The dual solver against SVC, which is libsvm, with the same kernel, the same C and the same tolerance."""
    from sklearn.svm import SVC

    rows = []
    _, s = signs(data.y)
    for name, options in KERNELS.items():
        ours = KernelSVM(C, tol=tol, **options).fit(data.X, data.y)
        kernel = ours.kernel_
        theirs = SVC(
            C=C,
            kernel=kernel.name,
            gamma=kernel.gamma,
            degree=kernel.degree,
            coef0=kernel.coef0,
            tol=tol,
        ).fit(data.X, data.y)
        beta = np.zeros(len(s))
        beta[theirs.support_] = theirs.dual_coef_[0]
        found = certificate(
            kernel(data.X, data.X), s, C, beta, float(theirs.intercept_[0])
        )
        rows.append(
            _row(
                f"KernelSVM, {name}",
                ours,
                theirs,
                data,
                (
                    ours.certificate_.primal,
                    found.primal,
                    ours.certificate_.gap + found.gap,
                ),
                (len(ours.support_), len(theirs.support_)),
            )
        )
    return rows


def values(w: np.ndarray, b: float, data: Parts, C: float) -> tuple[float, ...]:
    """The three problems at one line: hinge with a free intercept, hinge with a penalised one, and squared hinge with
    a penalised one."""
    _, s = signs(data.y)
    losses = hinge(s * (data.X @ w + b))
    free = 0.5 * w @ w + C * losses.sum()
    return (
        float(free),
        float(free + 0.5 * b * b),
        float(0.5 * (w @ w + b * b) + C * (losses**2).sum()),
    )


@dataclass(frozen=True)
class Line:
    """A linear machine, its intercept, and the value of the three problems there."""

    model: str
    w: np.ndarray
    b: float
    values: tuple[float, ...]


def linear_models(data: Parts, C: float, tol: float = 1e-4) -> list[Line]:
    """Our two lines and the three of scikit-learn, each one valued by the three problems."""
    from sklearn.svm import SVC, LinearSVC

    models = {
        "LinearSVM": LinearSVM(C, steps=50_000, tol=tol),
        "SVC(kernel='linear')": SVC(C=C, kernel="linear", tol=1e-5),
        "LinearSVM, intercept='penalised'": LinearSVM(
            C, steps=50_000, tol=tol, intercept="penalised"
        ),
        "LinearSVC(loss='hinge')": LinearSVC(
            C=C, loss="hinge", tol=1e-8, max_iter=1_000_000, random_state=0
        ),
        "LinearSVC()": LinearSVC(C=C, tol=1e-8, max_iter=1_000_000, random_state=0),
    }
    lines = []
    for name, model in models.items():
        model.fit(data.X, data.y)
        if isinstance(model, LinearSVM):
            w, b = model.w_, model.b_
        else:
            w, b = model.coef_[0], float(model.intercept_[0])
        lines.append(Line(name, w, b, values(w, b, data, C)))
    return lines
