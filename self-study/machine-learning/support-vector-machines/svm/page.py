"""The road as an HTML page with sliders: every machine of the grid is fitted here, and the page draws the one that the
sliders name. The page is one file, asks for nothing on the network and stores nothing."""

import json
from pathlib import Path

import numpy as np

from svm.data import fresh, load
from svm.machine import KernelSVM

TEMPLATE = Path(__file__).with_name("page.html")
SLOT = "/* data */ null"
DAYS = {
    "village": "a calm day, with room for a road",
    "windy": "after a windy night",
    "pond": "the round pond",
    "ditches": "the two ditches",
}
CS = [round(10.0 ** (k / 2), 4) for k in range(-4, 5)]
GAMMAS = [round(10.0 ** (k / 2), 4) for k in range(-4, 3)]
KERNELS = {
    "linear": {"kernel": "linear"},
    "poly2": {"kernel": "poly", "degree": 2, "gamma": 0.02},
    "poly3": {"kernel": "poly", "degree": 3, "gamma": 0.02},
    "rbf": {"kernel": "rbf"},
}
PROBE = np.array([[0.0, 0.0]])


def machine(name: str, C: float, gamma: float | None, quick: bool = False) -> KernelSVM:
    options = dict(KERNELS[name])
    if gamma is not None:
        options["gamma"] = gamma
    return KernelSVM(C, tol=1e-3, max_steps=2_000 if quick else 50_000, **options)


def model_entry(
    model: KernelSVM, X: np.ndarray, y: np.ndarray, X_new: np.ndarray, y_new: np.ndarray
) -> dict:
    """What the page needs of a machine: the support vectors with their beta, the intercept, and what to say. `probe` is
    f at the well, which the page computes again to know that it and this program agree."""
    return {
        "i": model.support_.tolist(),
        "beta": [float(f"{b:.6g}") for b in model.beta_],
        "b": float(f"{model.b_:.8g}"),
        "gamma": model.kernel_.gamma,
        "bounded": int(model.bounded_.sum()),
        "width": model.half_width_ if model.half_width_ < 1e3 else None,
        "train": round(float(np.mean(model.predict(X) == y)), 4),
        "fresh": round(float(np.mean(model.predict(X_new) == y_new)), 4),
        "probe": float(model.decision_function(PROBE)[0]),
        "settled": bool(model.converged_),
    }


def grid(quick: bool = False) -> dict:
    """Every machine of the page. `quick` keeps two values of C and of gamma and cuts the solver short, for a test that
    only needs a page that works."""
    cs, gammas = (CS[2:8:4], GAMMAS[1:6:3]) if quick else (CS, GAMMAS)
    days = {}
    for name, about in DAYS.items():
        data, new = load(name), fresh(name)
        days[name] = {
            "about": about,
            "X": np.round(data.X, 4).tolist(),
            "y": data.y.tolist(),
            "models": {
                kernel: [
                    [
                        model_entry(
                            machine(kernel, C, gamma, quick).fit(
                                np.round(data.X, 4), data.y
                            ),
                            data.X,
                            data.y,
                            new.X,
                            new.y,
                        )
                        for C in cs
                    ]
                    for gamma in (gammas if kernel == "rbf" else [None])
                ]
                for kernel in KERNELS
            },
        }
    return {"C": cs, "gamma": gammas, "days": days}


def write_page(path: Path, quick: bool = False) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    template = TEMPLATE.read_text(encoding="utf-8")
    data = json.dumps(grid(quick), separators=(",", ":"), allow_nan=False)
    path.write_text(template.replace(SLOT, data), encoding="utf-8", newline="\n")
    return path
