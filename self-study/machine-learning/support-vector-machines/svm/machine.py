"""The support vector machine with a kernel, trained on the dual."""

import numpy as np

from svm.kernels import Kernel, scale_gamma
from svm.objective import Certificate, certificate, check, signs
from svm.smo import solve


class KernelSVM:
    """The support vector machine in the dual form, with the linear, the polynomial or the RBF kernel.

    The model is f(x) = sum_i beta_i K(x_i, x) + b over the support vectors. gamma="scale" is 1 / (d Var(X)), as in
    scikit-learn.
    """

    def __init__(
        self,
        C: float = 1.0,
        kernel: str = "rbf",
        gamma: float | str = "scale",
        degree: int = 3,
        coef0: float = 1.0,
        tol: float = 1e-4,
        max_steps: int = 200_000,
        selection: str = "gain",
    ) -> None:
        self.C = C
        self.kernel = kernel
        self.gamma = gamma
        self.degree = degree
        self.coef0 = coef0
        self.tol = tol
        self.max_steps = max_steps
        self.selection = selection

    def fit(self, X, y) -> "KernelSVM":
        X, y = np.asarray(X, dtype=float), np.asarray(y)
        check(X, y, self.C)
        self.classes_, s = signs(y)
        gamma = scale_gamma(X) if self.gamma == "scale" else float(self.gamma)
        self.kernel_ = Kernel(self.kernel, gamma, self.degree, self.coef0)
        K = self.kernel_(X, X)
        found = solve(K, s, self.C, self.tol, self.max_steps, self.selection)
        self.b_, self.steps_, self.converged_ = found.b, found.steps, found.converged
        self.clipped_ = found.clipped
        self.certificate_: Certificate = certificate(K, s, self.C, found.beta, found.b)
        self.support_ = np.flatnonzero(found.beta)
        self.support_vectors_ = X[self.support_]
        self.beta_ = found.beta[self.support_]
        self.norm_ = float(
            np.sqrt(
                max(
                    self.beta_ @ K[np.ix_(self.support_, self.support_)] @ self.beta_,
                    0.0,
                )
            )
        )
        return self

    @property
    def half_width_(self) -> float:
        """1 / |w|, the distance from the boundary to the edge of the margin in the space of the kernel."""
        return 1.0 / self.norm_ if self.norm_ > 0 else np.inf

    @property
    def bounded_(self) -> np.ndarray:
        """Which support vectors have alpha = C: those inside the margin or on the wrong side."""
        return np.abs(self.beta_) == self.C

    def decision_function(self, X) -> np.ndarray:
        X = np.asarray(X, dtype=float)
        return self.kernel_(X, self.support_vectors_) @ self.beta_ + self.b_

    def predict(self, X) -> np.ndarray:
        return self.classes_[(self.decision_function(X) > 0).astype(int)]
