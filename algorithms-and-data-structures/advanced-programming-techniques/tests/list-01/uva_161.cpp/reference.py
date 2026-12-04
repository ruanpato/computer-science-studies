"""Every light is a strip of colours, one per second, and all the strips turn together."""


def solve(text: str) -> str:
    lines = []
    cycles: list[int] = []
    for number in map(int, text.split()):
        if number:
            cycles.append(number)
            continue
        if not cycles:
            break
        strips = [(c - 5) * "G" + 5 * "O" + c * "R" for c in cycles]
        changed = False
        answer = "Signals fail to synchronise in 5 hours"
        for second in range(18001):
            colours = {strip[second % len(strip)] for strip in strips}
            if colours == {"G"} and changed:
                minutes, seconds = divmod(second, 60)
                answer = f"{minutes // 60:02}:{minutes % 60:02}:{seconds:02}"
                break
            changed = changed or "O" in colours
        lines.append(answer)
        cycles = []
    return "".join(line + "\n" for line in lines)


def generate(rng) -> str:
    scenarios = []
    for _ in range(5):
        cycles = [rng.randint(10, 90) for _ in range(rng.randint(2, 8))]
        scenarios.append(" ".join(map(str, cycles)) + rng.choice([" 0\n", "\n0\n"]))
    return "".join(scenarios) + "0 0 0\n"


RUNS = 20
