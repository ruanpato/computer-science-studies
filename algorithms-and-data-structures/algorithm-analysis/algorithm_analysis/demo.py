"""A scripted session: seven scenes, each checked against a number worked out by another way.

It plays to the end, and exits with status 1 when any check fails.
"""

from typing import TextIO

from algorithm_analysis import amortized, growth, measurements, reports
from algorithm_analysis import recurrences as r
from algorithm_analysis.formatting import Style
from algorithm_analysis.master import Recurrence, master


def alternate(shrink_at: int, beds: int, turns: int) -> int:
    """Fills `beds` places and then, `turns` times, one more arrives and leaves. The writes of the second part."""
    array = amortized.DynamicArray(shrink_at=shrink_at)
    for guest in range(beds):
        array.append(guest)
    return sum(array.append(turn) + array.pop() for turn in range(turns))


def play(out: TextIO, style: Style) -> int:
    scenes = failures = 0

    def title(text: str) -> None:
        nonlocal scenes
        scenes += 1
        print(style.bold(f"== Scene {scenes}. {text}"), file=out)

    def show(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> None:
        nonlocal failures
        failures += not ok
        line = f"   checked: {text}" if ok else f"   FAILED: {text}"
        print(style.green(line) if ok else style.red(line), file=out)
        print(file=out)

    title("What the analysis predicts, and what the sorting bench counted")
    lines, ok = reports.comparison_report(measurements.RECORDED, style)
    show(*lines)
    check(ok, "the exact ones match to the last comparison, and the averages are close")

    title("The same formula in two sorts")
    show(
        "The worst case of the merge sort and the one of the binary insertion sort are the same number:",
        *(
            f"{n:>6} items: {r.merge_worst(n):>7} and {r.binary_insertion_worst(n):>7} comparisons"
            for n in (5, 8, 1000, 16384)
        ),
    )
    check(
        all(r.merge_worst(n) == r.binary_insertion_worst(n) for n in range(1, 500)),
        "they are equal for every size up to 499",
    )

    title("Merge sort, by the master theorem")
    show(*reports.master_report(Recurrence(2, 2, 1), style))
    check(
        master(Recurrence(2, 2, 1)).case == 2
        and len(set(Recurrence(2, 2, 1).levels(8))) == 1,
        "every level of the tree costs the same, which is case 2",
    )

    title("A logarithm too many, and the theorem says nothing")
    recurrence = Recurrence(2, 2, 1, 1)
    show(*reports.master_report(recurrence, style))
    check(
        master(recurrence).case is None
        and recurrence.solve(20) == 2**20 * (1 + 20 * 21 / 2),
        "the tree gives n (1 + lg n (lg n + 1) / 2), and the recurrence computed for 2^20 is that number",
    )

    title("A hostel for capybaras that doubles when it is full")
    show(
        "One capybara arrives at a time. When there is no bed left, all of them move to a hostel with twice the beds.",
        "The cost is the number of beds that are made.",
    )
    show(*reports.array_report(33, amortized.doubling, style))
    steps = amortized.appends(33)
    check(
        steps[-1].total == 33 + 63
        and min(step.credit for step in steps) > 0
        and all(step.amortized == 3 for step in steps[1:]),
        "33 + 63 beds, less than 3 for each guest; the credit never runs out, and the potential evens the cost out to 3",
    )

    title("The guest who cannot make up their mind")
    half, quarter = alternate(2, 64, 100), alternate(4, 64, 100)
    show(
        "The hostel has 64 guests in 64 beds. One more arrives and leaves, 100 times.",
        f"Moving back to the small hostel when the large one is half full: {half:,} beds.",
        f"Moving back only when it is a quarter full:                      {quarter:,} beds.",
    )
    check(
        half == 100 * (65 + 65) and quarter == 65 + 1 + 99 * 2,
        "the first rule moves everybody 200 times, and the second one only once",
    )

    title("Which growth fits the measurements?")
    show(*reports.fit_report(measurements.RECORDED, "time", style)[:12])
    counts = measurements.read()
    times = measurements.read(metric="time")
    binary = "binary-insertion random"
    check(
        growth.fits(counts[binary].points)[0].growth == "n lg n"
        and growth.fits(times[binary].points)[0].growth == "n^2",
        "the binary insertion sort compares n lg n times and takes n^2: it saves comparisons, and not moves",
    )

    if failures:
        print(style.red(f"{failures} of the checks failed."), file=out)
        return 1
    print(style.green(f"All {scenes} scenes checked."), file=out)
    return 0
