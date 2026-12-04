"""The charts, as SVG files written at run time with matplotlib."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np

from montecarlo.plots import BLUE, GREEN, INK, LIGHT, ORANGE, clean, save
from queueing import services, theory, transient
from queueing.experiment import Estimate, compare, inside_at, queue_at
from queueing.theory import Measures

LOADS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9)
RUNS, CUSTOMERS, LEVEL = 20, 4000, 0.95


def dots(
    axes: plt.Axes, found: list[Estimate], colour: str, label: str | None = None
) -> None:
    """The simulated averages with their intervals."""
    axes.errorbar(
        LOADS,
        [one.simulated for one in found],
        [one.half(LEVEL) for one in found],
        fmt="o",
        markersize=4,
        capsize=3,
        color=colour,
        label=label,
    )


def measures_chart(path: Path, seed: int) -> Path:
    """Four measures of M/M/1 and M/M/3 against the load."""
    titles = {
        "waiting": "Waiting time, in services",
        "sojourn": "Time inside, in services",
        "queue_length": "Customers in the line",
        "utilisation": "Utilisation of the servers",
    }
    figure, panels = plt.subplots(2, 2, figsize=(11, 7.5))
    fine = np.linspace(0.02, 0.92, 200)
    for servers, colour in ((1, BLUE), (3, ORANGE)):
        found = [
            compare(queue_at(load, servers=servers), RUNS, CUSTOMERS, seed)
            for load in LOADS
        ]
        lines = [theory.mmc(load * servers, 1.0, servers) for load in fine]
        for axes, name in zip(panels.ravel(), titles, strict=True):
            label = f"M/M/{servers}"
            line = [getattr(one, name) for one in lines]
            axes.plot(fine, line, color=colour, linewidth=1.5, label=label)
            place = Measures._fields.index(name)
            dots(axes, [one[place] for one in found], colour)
    for axes, title in zip(panels.ravel(), titles.values(), strict=True):
        axes.set(xlabel="load of each server", xlim=(0, 1), ylim=(0, None))
        clean(axes, title)
    panels[0, 0].legend(frameon=False)
    return save(figure, path)


def services_chart(path: Path, seed: int) -> Path:
    """The waiting time of one server with four kinds of service."""
    figure, axes = plt.subplots(figsize=(8, 4.5))
    fine = np.linspace(0.02, 0.92, 200)
    for law, colour in zip(services.LAWS, (BLUE, GREEN, INK, ORANGE), strict=True):
        line = [queue_at(load, law).theory.waiting for load in fine]
        axes.plot(fine, line, color=colour, linewidth=1.5)
        found = [
            compare(queue_at(load, law), RUNS, CUSTOMERS, seed)[0] for load in LOADS
        ]
        dots(axes, found, colour, f"{queue_at(0.5, law).name}, {law}")
    axes.set(xlabel="load", ylabel="waiting time, in services", xlim=(0, 1))
    axes.set_ylim(0, None)
    axes.legend(frameon=False)
    clean(axes)
    return save(figure, path)


def beginning_chart(path: Path, seed: int) -> Path:
    """The mean number inside a queue that opens empty: below, at and above a load of 1."""
    figure, panels = plt.subplots(1, 3, figsize=(12, 4))
    times = np.linspace(10, 1000, 100)
    for axes, load in zip(panels, (0.8, 1.0, 1.1), strict=True):
        queue = queue_at(load)
        seen = inside_at(queue, times.tolist(), 200, seed)
        for row in seen[:3]:
            axes.plot(times, row, color=LIGHT, linewidth=1.2)
        axes.plot(
            times, seen.mean(axis=0), color=BLUE, linewidth=1, label="mean of 200 runs"
        )
        exact = transient.means(load, 1.0, 1, times.tolist())
        axes.plot(times, exact, color=ORANGE, linewidth=1.8, label="exact mean")
        if load < 1:
            axes.axvline(queue.warm_up, color=INK, linewidth=1, linestyle=":")
            axes.axhline(
                queue.theory.number_inside, color=INK, linewidth=1, linestyle="--"
            )
        axes.set(xlabel="minute", ylim=(0, None))
        clean(axes, f"load {load:g}")
    panels[0].set_ylabel("customers inside")
    panels[-1].legend(frameon=False)
    return save(figure, path)


def write_plots(folder: Path, seed: int) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    return [
        measures_chart(folder / "measures.svg", seed),
        services_chart(folder / "services.svg", seed),
        beginning_chart(folder / "beginning.svg", seed),
    ]
