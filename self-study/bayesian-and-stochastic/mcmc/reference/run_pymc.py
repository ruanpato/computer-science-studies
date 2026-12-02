"""Fits the models of mcmc/models.py in PyMC and writes the summaries to pymc.json. It runs once, outside the tests.

PyMC is not in the python image. From the root of the repository, with the network and a folder for the packages (about
26 MB to download):

    mkdir -p build/pymc
    docker run --rm -v "$PWD":/work -w /work/self-study/bayesian-and-stochastic/mcmc computer-science-studies/python \
        sh -c 'uv pip install --no-cache --no-deps --target /work/build/pymc -r reference/requirements.txt &&
               PYTHONPATH=/work/build/pymc python reference/run_pymc.py'

The file has two parts. "models" has the posterior summaries of NUTS, the sampler of PyMC, for each model. "diagnostics" has
what ArviZ, the library that PyMC uses for its diagnostics, says about draws made by the samplers of this work.
"""

import json
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

import arviz as az
import numpy as np
import pymc as pm
import pytensor

from mcmc.models import Mugs, Pastel, Ridge, Shelf, load_model
from mcmc.report import Plan, sample

CHAINS, DRAWS, TUNE, SEED = 4, 5000, 1000, 2026
# The runs of this work whose diagnostics are compared: model, sampler and scale (None: tuned).
RUNS = (
    ("mugs", "metropolis", None),
    ("pastel", "gibbs", None),
    ("shelf", "metropolis", None),
    ("ridge", "metropolis", None),
    ("ridge", "gibbs", None),
    ("ridge", "hmc", None),
    ("hills", "metropolis", 0.3),
)


def mugs() -> None:
    model = Mugs()
    p = pm.Beta("p", alpha=model.prior.a, beta=model.prior.b)
    pm.Binomial("broken", n=model.walks, p=p, observed=model.broken)


def pastel() -> None:
    model = Pastel()
    m, k, a, b = model.prior
    variance = pm.InverseGamma("variance", alpha=a, beta=b)
    mean = pm.Normal("mean", mu=m, sigma=pm.math.sqrt(variance / k))
    pm.Normal("weights", mu=mean, sigma=pm.math.sqrt(variance), observed=model.y)


def shelf() -> None:
    model = Shelf()
    a = pm.Normal("a", mu=0, sigma=model.prior_sd)
    b = pm.Normal("b", mu=0, sigma=model.prior_sd)
    pm.Binomial("broken", n=model.mugs, logit_p=a + b * model.z, observed=model.yes)


def ridge() -> None:
    rho = Ridge().rho
    both = pm.MvNormal("both", mu=np.zeros(2), cov=np.array([[1, rho], [rho, 1]]))
    pm.Deterministic("x", both[0])
    pm.Deterministic("y", both[1])


def number(value: np.ndarray) -> float:
    """Some functions of ArviZ 0.23.4 return an array with one number in it."""
    return float(np.asarray(value).item())


def diagnostics(draws: np.ndarray) -> dict[str, float]:
    return {
        "effective": number(az.ess(draws, method="mean")),
        "rhat": number(az.rhat(draws, method="split")),
        "rank_rhat": number(az.rhat(draws, method="rank")),
        "standard_error": number(az.mcse(draws, method="mean")),
    }


def summary(draws: np.ndarray) -> dict[str, float]:
    """The error of the standard deviation is the one of the variance over twice the deviation: az.mcse(method="sd") of
    ArviZ 0.23.4 stops with an error on NumPy 2.5."""
    low, high = np.quantile(draws, (0.025, 0.975))
    squares = (draws - draws.mean()) ** 2
    return {
        "mean": float(draws.mean()),
        "sd": float(draws.std(ddof=1)),
        "low": float(low),
        "high": float(high),
        "error_of_sd": number(
            az.mcse(squares, method="mean") / (2 * draws.std(ddof=1))
        ),
        "error_of_low": number(az.mcse(draws, method="quantile", prob=0.025)),
        "error_of_high": number(az.mcse(draws, method="quantile", prob=0.975)),
        **diagnostics(draws),
    }


def main() -> None:
    found = {}
    for build in (mugs, pastel, shelf, ridge):
        with pm.Model():
            build()
            trace = pm.sample(
                DRAWS,
                tune=TUNE,
                chains=CHAINS,
                cores=1,
                random_seed=SEED,
                progressbar=False,
            )
        names = load_model(build.__name__).quantities
        found[build.__name__] = {
            name: summary(trace.posterior[name].values) for name in names
        }
    checked = []
    for name, sampler, scale in RUNS:
        model = load_model(name)
        values = model.natural(sample(model, Plan(sampler, scale=scale)).draws)
        for k, quantity in enumerate(model.quantities):
            checked.append(
                {
                    "model": name,
                    "sampler": sampler,
                    "scale": scale,
                    "quantity": quantity,
                    **diagnostics(values[..., k]),
                }
            )
    result = {
        "versions": {
            "pymc": pm.__version__,
            "pytensor": pytensor.__version__,
            "arviz": az.__version__,
            "numpy": np.__version__,
        },
        "settings": {
            "sampler": "NUTS",
            "chains": CHAINS,
            "draws": DRAWS,
            "tune": TUNE,
            "seed": SEED,
        },
        "models": found,
        "diagnostics": checked,
    }
    path = Path(__file__).with_name("pymc.json")
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {path.name}")


if __name__ == "__main__":
    main()
