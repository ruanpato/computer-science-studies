"""A scripted session in seven scenes, each followed by a check; it stops with status 1 at the first failure.

It counts the Bosque corpus when it was fetched, and the pocket text of the work otherwise. The message it attacks
is the report of the cipher work, which is in neither of them.
"""

from breaker import corpus
from breaker.attack import Result, attack, candidate_of, pair_score
from breaker.letters import count_ngrams, letter_count, to_numbers
from breaker.measure import letters_right
from breaker.model import train, unicity_distance
from coding.demo import Stage
from coding.substitution import LATIN, Key, in_groups, prepare
from coding.terminal import Style

SECRET = 1905  # the seed of the key that the attack does not know
SHORT = "A pamonha sumiu da cozinha ontem."


def play(source: corpus.Source, style: Style) -> int:
    stage = Stage(style)
    try:
        scenes(stage, source, style)
    except AssertionError:
        return 1
    print(style.green("All the checks of the demo passed."))
    return 0


def scenes(stage: Stage, source: corpus.Source, style: Style) -> None:
    from breaker.cli import describe, letter_table, pair_table, trace

    model = train(source.training, True)
    report = prepare(corpus.REPORT.read_text(encoding="utf-8"), accents="strip")
    key = Key.generate(SECRET)
    cipher = key.encrypt(report)

    def beginning(text: str, lines: int = 4) -> list[str]:
        return [line for line in text.splitlines() if line][2 : 2 + lines]

    stage.title("What Portuguese looks like")
    stage.say(f"Counted in {describe(source, model)}:")
    stage.say(*letter_table(model, style)[:8], "", "and the pairs (_ separates words):")
    stage.say(*pair_table(model, 12))
    stage.check(
        {LATIN[i] for i in model.by_frequency()[:3]} == set("aeo"),
        "a, e and o are the three most frequent letters",
    )

    stage.title("An intercepted message")
    stage.say(*map(style.cyan, beginning(cipher)), "...")
    stage.say(f"{letter_count(cipher):,} letters, and a key that nobody told us.")
    stage.check(
        key.decrypt(cipher) == report, "whoever has the key reads the whole report"
    )

    result = attack(cipher, model)

    stage.title("First guess: the most frequent letter is an a, the next one an e, ...")
    guess = result.first.decrypt(cipher)
    stage.say(*beginning(guess), "...")
    share = letters_right(guess, report)
    stage.say(f"letters right: {100 * share:.1f}%")
    stage.check(
        0.1 < share < 0.95,
        "the frequencies alone get some letters right, and nobody can read the text",
    )

    stage.title("Climbing: exchange two letters when the pairs get more likely")
    stage.say(*trace(result, cipher, style))
    by_unit = [
        [step.score for step in result.climb if step.unit == unit]
        for unit in ("pair", "triple")
    ]
    stage.check(
        all(scores == sorted(scores) for scores in by_unit),
        "the score never goes down along the climb",
    )

    stage.title("The message and the key")
    found = result.key.decrypt(cipher)
    stage.say(*map(style.green, beginning(found)), "...", "")
    stage.say(
        f"alphabet  {' '.join(LATIN)}", f"found     {' '.join(result.key.letters)}"
    )
    stage.say(f"secret    {' '.join(key.letters)}")
    share = letters_right(found, report)
    stage.say(
        f"letters right: {100 * share:.1f}%; never seen: {' '.join(result.unseen)}"
    )
    stage.check(share > 0.97, "more than 97% of the letters are right")

    stage.title("The same message as a telegram, without the spaces")
    plain = prepare(report, others="drop")
    telegram = in_groups(key.encrypt(plain))
    without = attack(telegram, train(source.training, False))
    stage.say(*map(style.cyan, telegram.splitlines()[:2]), "...")
    solved = without.key.decrypt(telegram).replace(" ", "").replace("\n", "")
    stage.say(style.green(solved[:60].lower()), "...")
    share = letters_right(solved, plain)
    stage.say(f"letters right: {100 * share:.1f}%")
    stage.check(share > 0.97, "the pairs of letters are enough, even without the words")

    stage.title("Too short to have one answer")
    short = key.encrypt(SHORT)
    wrong = attack(short, model, triples=False)
    stage.say(f"the message   {SHORT}", f"the attack    {wrong.key.decrypt(short)}")
    real, best = real_and_found(short, key, wrong, model)
    stage.say(
        f"score per pair: the message {real:.3f}, what the attack found {best:.3f}"
    )
    needed = unicity_distance(train(source.training, False))
    stage.say(
        f"It has {letter_count(short)} letters, and the estimate for one likely solution is {needed:.0f}."
    )
    stage.check(
        best > real and letters_right(wrong.key.decrypt(short), SHORT) < 0.95,
        "another text is more likely than the real one, so no search can tell them apart",
    )


def real_and_found(cipher: str, key: Key, result: Result, model) -> tuple[float, float]:
    counts = count_ngrams(to_numbers(cipher, model.spaces), 2, model.symbols)
    total = counts.sum()
    real = pair_score(counts, model.pairs, candidate_of(key, model.symbols)) / total
    return float(real), result.score
