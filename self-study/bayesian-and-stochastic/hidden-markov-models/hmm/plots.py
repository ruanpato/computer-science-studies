"""The charts, as SVG files written at run time with matplotlib: the likelihood of each restart of Baum-Welch,
and the posterior of a hidden state beside the states that produced the sequence."""

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np

from hmm.learning import Fit
from hmm.model import Model


def learning_chart(fits: Sequence[Fit], reference: float, path: Path) -> Path:
    """ln P(data) after each iteration, one line per restart, and the value of the model that made the data."""
    figure, axes = plt.subplots(figsize=(7, 4))
    best = max(fits, key=lambda fit: fit.history[-1])
    for number, fit in enumerate(fits, 1):
        axes.plot(
            range(1, len(fit.history)),
            fit.history[1:],
            linewidth=2.5 if fit is best else 1,
            label=f"restart {number}: {fit.history[-1]:.1f}",
        )
    axes.axhline(
        reference, color="black", linestyle=":", label=f"true model: {reference:.1f}"
    )
    axes.set_xscale("log")
    axes.set_xlabel("iteration of Baum-Welch")
    axes.set_ylabel("ln P(data)")
    axes.legend(fontsize="small")
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)
    return path


def posterior_chart(
    model: Model,
    truth: np.ndarray,
    viterbi_path: np.ndarray,
    gamma: np.ndarray,
    state: int,
    path: Path,
) -> Path:
    """P(state | whole sequence) at each position; shaded where the state was really there."""
    positions = np.arange(1, len(truth) + 1)
    name = model.states[state]
    figure, axes = plt.subplots(figsize=(8, 3.2))
    axes.fill_between(
        positions,
        0,
        (truth == state).astype(float),
        step="mid",
        alpha=0.25,
        color="grey",
        label=f"really {name}",
    )
    axes.plot(positions, gamma[:, state], label=f"P({name} | all observations)")
    chosen = positions[viterbi_path == state]
    axes.plot(
        chosen, np.full(len(chosen), -0.06), "s", markersize=3, label="Viterbi path"
    )
    axes.set_xlabel("position")
    axes.set_ylim(-0.12, 1.05)
    axes.legend(fontsize="small", loc="center left", bbox_to_anchor=(1, 0.5))
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)
    return path


def write_plots(
    model: Model,
    fits: Sequence[Fit],
    reference: float,
    truth: np.ndarray,
    viterbi_path: np.ndarray,
    gamma: np.ndarray,
    folder: str,
) -> list[Path]:
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = "hidden-markov-models"
    plt.rcParams["svg.fonttype"] = "none"
    return [
        learning_chart(fits, reference, out / "baum-welch.svg"),
        posterior_chart(
            model,
            truth,
            viterbi_path,
            gamma,
            len(model.states) - 1,
            out / "posterior.svg",
        ),
    ]
