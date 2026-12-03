"""A scripted session: eight scenes, each one checked. It stops with exit status 1 at the first check that fails."""

from typing import TextIO

from randomised.miller_rabin import is_prime

from discrete import cli, counting, induction, modular, recurrences, report, rsa, series
from discrete.report import Style


def play(out: TextIO, style: Style) -> int:
    scene = 0

    def title(text: str, *more: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)
        for line in more:
            print(f"   {line}", file=out)
        print(file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out)
        return bool(ok)

    title(
        "Two snacks out of four",
        "The capybara is hungry. Does it matter which snack comes first?",
    )
    show(report.count_report(cli.MENU, 2, "arrangements", style))
    show(report.count_report(cli.MENU, 2, "combinations", style))
    ordered = list(counting.arrangements(cli.MENU, 2))
    groups = {tuple(sorted(pair)) for pair in ordered}
    if not check(
        groups == set(counting.combinations(cli.MENU, 2))
        and len(ordered) == len(groups) * counting.factorial(2),
        "each group of 2 appears in 2! orders, so 12 becomes 6",
    ):
        return 1

    title(
        "The same numbers, made of sums",
        "To choose 4 of 9 snacks: without the last one, 4 of 8. With it, 3 of 8.",
    )
    show(report.pascal_report(10, style))
    if not check(
        counting.pascal(10)[9][4]
        == 70 + 56
        == sum(1 for _ in counting.combinations(range(9), 4)),
        "126 groups of 4 were listed, and 70 + 56 is the sum above them",
    ):
        return 1

    title(
        "Nine capybaras and some ponds",
        "The last capybara swims alone, or joins one of the k groups that are there.",
    )
    show(report.stirling_report("second", 9, style))
    sizes = [len(split) for split in counting.set_partitions(range(9))]
    if not check(
        [sizes.count(k) for k in range(10)] == recurrences.stirling_second(10)[9],
        f"{len(sizes):,} splits were listed, and each group count is the one of row 9",
    ):
        return 1

    title(
        "Hats",
        "Four tapirs hang their hats. In how many ways can everybody leave with the wrong one?",
    )
    show(report.recurrence_report("derangements", 9, style))
    wrong = sum(
        all(hat != head for head, hat in enumerate(order))
        for order in counting.permutations(range(8))
    )
    if not check(
        wrong == recurrences.RECURRENCES["derangements"].terms(9)[8],
        f"{wrong:,} of the {counting.factorial(8):,} orders of 8 hats were listed, and nobody has the right one",
    ):
        return 1

    title(
        "A formula that agrees for a while",
        "An identity with a proof, and a guess without one.",
    )
    show(report.check_report("cassini", 8, style))
    show(report.check_report("chords", 8, style))
    if not check(
        all(induction.regions(n) == induction.regions_closed(n) for n in range(1, 13)),
        "the chords cut 1 + C(n, 2) + C(n, 4) regions, which is 31 and not 32 for 6 points",
    ):
        return 1

    title(
        "Going back from a product",
        "The armadillo multiplied by 17 and kept the remainder by 3,120. Which number undoes it?",
    )
    show(report.inverse_report(17, 3120, style))
    if not check(
        [x for x in range(3120) if 17 * x % 3120 == 1] == [modular.inverse(17, 3120)],
        "trying the 3,120 numbers finds the same one, and no other",
    ):
        return 1

    title(
        "A secret for the llama",
        "The key is the one of the case textbook of security/rsa, and the message is 65.",
    )
    p, q, e, message = cli.TEXTBOOK
    key = rsa.make_key(p, q, e)
    show(report.rsa_report(key, message, style))
    if not check(
        is_prime(p)
        and is_prime(q)
        and all(
            rsa.decrypt_in_halves(rsa.encrypt(m, key.e, key.n), key).message == m
            for m in range(key.n)
        ),
        f"all the {key.n:,} messages of this key come back",
    ):
        return 1

    title("Why the llama should not use it", "A fox listens to everything.")
    show(report.warning_lines(key, (6, 7), style))
    if not check(
        rsa.broken(key.n, key.e) == rsa.make_key(q, p, e),
        "the fox has the private key, from the public one",
    ):
        return 1

    terms = ", ".join(map(str, series.fibonacci(12)))
    print(
        f"   For the road: x / (1 - x - x^2) = {terms}, ... in order of the powers of x.",
        file=out,
    )
    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
