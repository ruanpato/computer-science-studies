"""The charts, as SVG files written with matplotlib: ROC curves, reliability diagrams, decision boundaries
and the loss of gradient descent."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np

from classifiers.data import load
from classifiers.experiments import calibrate, inputs, make, make_reference, split
from classifiers.logistic import LogisticRegression
from classifiers.metrics import reliability, roc_auc, roc_curve

COLOURS = {"logistic": "#2a6f97", "gaussian-nb": "#c8553d", "multinomial-nb": "#588157"}
METHOD_STYLE = {"none": "-", "platt": "--", "isotonic": ":"}


def roc_chart(path: Path, seed: int) -> None:
    """The ROC curves of both models on the test part of breast-cancer: ours in colour, scikit-learn's as
    a thin black dotted line drawn on top, so that the two can be seen to coincide."""
    dataset = load("breast-cancer")
    parts = split(dataset, seed)
    fig, ax = plt.subplots(figsize=(5.5, 5))
    for name in ("logistic", "gaussian-nb"):
        X_train, y_train = inputs(name, dataset, parts, "train")
        X_test, y_test = inputs(name, dataset, parts, "test")
        positive = y_test == 1
        for model, style, who in (
            (make(name), {"color": COLOURS[name], "linewidth": 2.5}, "ours"),
            (
                make_reference(name),
                {"color": "black", "linewidth": 0.9},
                "scikit-learn",
            ),
        ):
            model.fit(X_train, y_train)
            p = model.predict_proba(X_test)[:, 1]
            fpr, tpr, _ = roc_curve(positive, p)
            ax.plot(
                fpr,
                tpr,
                linestyle="-" if who == "ours" else ":",
                label=f"{name}, {who} (AUC {roc_auc(positive, p):.4f})",
                **style,
            )
    ax.plot([0, 1], [0, 1], color="#999999", linewidth=0.8, label="chance")
    ax.set(
        xlabel="false positive rate",
        ylabel="true positive rate",
        title="ROC curves, breast-cancer (positive: benign)",
    )
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def reliability_chart(path: Path, seed: int, bins: int = 5) -> None:
    """One reliability diagram per model, before and after each calibration method. The test part holds
    113 samples, so the chart uses 5 bins; the size of each point grows with the samples in its bin."""
    rows = calibrate(load("breast-cancer"), seed, bins)
    models = list(dict.fromkeys(row.model for row in rows))
    fig, axes = plt.subplots(
        1, len(models), figsize=(5 * len(models), 4.8), squeeze=False
    )
    for ax, name in zip(axes[0], models, strict=True):
        ax.plot(
            [0, 1], [0, 1], color="#999999", linewidth=0.8, label="perfect calibration"
        )
        for row in (r for r in rows if r.model == name):
            diagram = reliability(row.y_test, row.p_test, bins)
            ax.plot(
                diagram.mean_predicted,
                diagram.observed,
                METHOD_STYLE[row.method],
                color=COLOURS[name],
                alpha=0.55 if row.method == "none" else 1.0,
                label=f"{row.method} (ECE {row.ece:.3f})",
            )
            ax.scatter(
                diagram.mean_predicted,
                diagram.observed,
                s=12 + 3 * diagram.count,
                color=COLOURS[name],
                alpha=0.55 if row.method == "none" else 1.0,
            )
        ax.set(
            xlim=(0, 1),
            ylim=(0, 1),
            xlabel="mean predicted probability",
            ylabel="observed frequency",
            title=f"{name}, breast-cancer test part",
        )
        ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def boundary_chart(path: Path, dataset_name: str) -> None:
    """The regions each model assigns to each class on a two-feature dataset, with the samples on top."""
    dataset = load(dataset_name)
    X, y = dataset.X, dataset.y
    lo, hi = X.min(axis=0), X.max(axis=0)
    pad = 0.08 * (hi - lo)
    gx, gy = np.meshgrid(
        np.linspace(lo[0] - pad[0], hi[0] + pad[0], 300),
        np.linspace(lo[1] - pad[1], hi[1] + pad[1], 300),
    )
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    mean, sd = X.mean(axis=0), X.std(axis=0)
    palette = ["#2a6f97", "#c8553d", "#588157"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax, name in zip(axes, ("logistic", "gaussian-nb"), strict=True):
        model = make(name).fit((X - mean) / sd, y)
        regions = model.predict((grid - mean) / sd).reshape(gx.shape)
        k = len(dataset.class_names)
        ax.contourf(
            gx,
            gy,
            regions,
            levels=np.arange(k + 1) - 0.5,
            colors=palette[:k],
            alpha=0.18,
        )
        ax.contour(
            gx, gy, regions, levels=np.arange(k) + 0.5, colors="#333333", linewidths=0.8
        )
        for c, label in enumerate(dataset.class_names):
            ax.scatter(*X[y == c].T, s=10, color=palette[c], label=label)
        kind = "linear boundaries" if name == "logistic" else "quadratic boundaries"
        ax.set(
            xlabel=dataset.feature_names[0],
            ylabel=dataset.feature_names[1],
            title=f"{name}: {kind}",
        )
        ax.legend(fontsize=8)
    fig.suptitle(dataset.about)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def loss_chart(path: Path, seed: int) -> None:
    """The loss of plain gradient descent and of Nesterov's momentum on breast-cancer, against the iteration."""
    dataset = load("breast-cancer")
    parts = split(dataset, seed)
    X, y = parts.scaled(dataset, "train")
    fig, ax = plt.subplots(figsize=(6, 4.2))
    runs = [
        LogisticRegression(method=m, max_iter=3000).fit(X, y)
        for m in ("plain", "nesterov")
    ]
    best = min(min(run.loss_history_) for run in runs)
    for run, colour in zip(runs, ("#c8553d", "#2a6f97"), strict=True):
        gap = np.maximum(np.asarray(run.loss_history_) - best, 1e-16)
        ax.semilogy(gap, color=colour, label=f"{run.method}: {run.n_iter_} iterations")
    ax.set(
        xlabel="iteration",
        ylabel="J(w) - smallest J found",
        title="Gradient descent on breast-cancer, step 1/L",
    )
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def write_plots(out: str, seed: int) -> list[Path]:
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    charts = [
        ("roc-breast-cancer.svg", lambda p: roc_chart(p, seed)),
        ("reliability-breast-cancer.svg", lambda p: reliability_chart(p, seed)),
        ("boundaries-fruit-stall.svg", lambda p: boundary_chart(p, "fruit-stall")),
        ("boundaries-sourdough.svg", lambda p: boundary_chart(p, "sourdough")),
        ("loss-breast-cancer.svg", lambda p: loss_chart(p, seed)),
    ]
    paths = []
    for name, draw in charts:
        path = folder / name
        draw(path)
        paths.append(path)
    return paths
