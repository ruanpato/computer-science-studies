**English** · [Português](README.pt-BR.md)

# Copy, reverse and add: what a small transformer learns

The [transformer of this area](../transformer/README.md), with a hundred thousand parameters, learns three tasks with one right
answer each: write a word again, write it backwards, and add two numbers digit by digit. Each takes less than a minute, and each
is measured on inputs that were never shown, on inputs longer than all of the training, without positions and beside a recurrent
network. Because it is known where the model must look, its attention maps are measured, and not only drawn.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer with PyTorch and NumPy; the model, its training and its maps from the [transformer](../transformer/README.md); ruff; unittest |
| Runs in | `python` |

It is written in Python because it trains the model of another work in Python.

## What it asks

A study of what a transformer does with problems whose answers are known.

- make the data of the three tasks from a seed, with inputs that only the tests have;
- train the model of the transformer on each one, in minutes on a processor;
- measure the right answers on the lengths of the training and on longer ones;
- draw the attention of one input of each task while the program runs, and say how far the map can be trusted;
- take the positions away and see what each task loses;
- play a demo that trains the three and fails when one of them is not learned;
- say what each task asks of the model.

## The three tasks

```text
copy     p a t o > p a t o .
reverse  p a t o > o t a p .
add      7 3 8 + 8 4 5 = 3 8 5 1 .      738 + 845 = 1583, from the units on
```

| Task | Training | Longer tests | What the model has to learn |
|---|---|---|---|
| `copy` | words of 2 to 8 letters | 9 to 12 | to find out which symbol of the answer it is writing, and fetch the letter of that number: one position, always as many places back as the word is long |
| `reverse` | words of 2 to 8 letters | 9 to 12 | the same with a place to look at that moves to the left while the answer moves to the right |
| `add` | numbers of 1 to 3 digits | 4 and 5 | to fetch two digits from two different places, to know their sum by heart, and to find out from the past whether something is carried |

The letters are random, so there is nothing to learn from which words are likely. The loss counts only the answer. One input in
eight, chosen by a hash of its letters, never appears in a training, and only those are in the tests. The sum is written from the
units on because that is the order in which the carries appear; [the concept note](../../notes/three-small-tasks.md#the-addition)
says why.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/sequence-tasks test                        # ruff and the 32 tests
./run self-study/nlp/sequence-tasks demo                        # six scenes, each checked, in a minute
./run self-study/nlp/sequence-tasks run                         # a prompt for `copy pato`, `reverse pato` and `38 + 45`
./run self-study/nlp/sequence-tasks run train                   # the three tasks, about two minutes
./run self-study/nlp/sequence-tasks run lengths                 # right answers by length, for four models of each task
./run self-study/nlp/sequence-tasks run maps                    # a map of each task, and what each head does
./run self-study/nlp/sequence-tasks run maps "copy marrecos"    # the map of one input
./run self-study/nlp/sequence-tasks run watch "copy pato"       # the map while the model learns, as an animation
./run self-study/nlp/sequence-tasks shell                       # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. There is nothing to fetch. A command that needs a model that is
not in `build/` trains it first, so the first `lengths` takes some eight minutes. `train` and the prompt take `--kind learned`,
`sinusoidal`, `none` or `recurrent`, `train` takes `--seed`, and every command but `demo` takes `--threads`. `--no-color` (before
the command) or the `NO_COLOR` variable turns the colours off, and `python -m seqtasks --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy torch`; ruff for the format and lint checks; the whole repository, because the model is in another folder | `python3 -m seqtasks`, `python3 -m seqtasks demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy --with torch python -m seqtasks demo` and `uv run --no-project --with numpy --with torch python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, PyTorch 2.15.0 for the processor,
ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without PyTorch.

### Example

```text
$ ./run self-study/nlp/sequence-tasks run
copy pato      writes the word again
reverse pato   writes it backwards
38 + 45        adds, from the units on
An empty line ends.
> copy pato
pato> pato.  right
> reverse marreca
marreca> acerram.  right
> 38 + 45
38+45= 380.  right   (380 read from the units is 83)
```

## Results

Two layers of four heads, 64 numbers per position, some 101 thousand parameters, batches of 64, with the seed 0 and two threads.
Copying and reversing take 1,500 steps and the addition 3,000: 27, 28 and 40 seconds on a 13th-generation Intel i7 laptop that was
also doing other things.

### By length, with and without positions

An answer is right when every symbol is. Each number comes from 500 test inputs, and on the right of the bar are the lengths that
the training did not have:

```text
$ ./run self-study/nlp/sequence-tasks run lengths
copy, length                        2    3    4    5    6    7    8  |    9   10   11   12
transformer, learned positions   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, sines and cosines   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, no positions        100% 100% 100%  98%  97%  86%  66%  |  28%   4%   0%   0%
recurrent network (GRU)          100% 100%  99%  93%  89%  67%  30%  |   8%   0%   0%   0%

reverse, length                     2    3    4    5    6    7    8  |    9   10   11   12
transformer, learned positions   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, sines and cosines   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, no positions        100%  99%  96%  87%  69%  38%  15%  |   4%   0%   0%   0%
recurrent network (GRU)          100% 100%  99%  92%  84%  58%  31%  |   6%   1%   0%   0%

add, length                         1    2    3  |    4    5
transformer, learned positions   100% 100% 100%  |   0%   0%
transformer, sines and cosines    91%   9%   1%  |   0%   0%
transformer, no positions         93%  12%   0%  |   0%   0%
recurrent network (GRU)           83%  16%   1%  |   0%   0%
```

- **The tasks are learned, and the rule is not.** Every test input of a length of the training is right, and not one that is a
  single symbol longer is. The last places were never trained, and the model has no reason to treat them like the others.
- **Without positions, the short words survive.** The causal mask still gives the order away, because each position sees one
  symbol more than the one before. What is lost grows with the length, and reversing, where the place to look at moves, loses more
  than copying. This is also the model that does best just beyond the training: 28% of the copies of nine letters.
- **The addition needs the positions most.** Without them two digits are already lost. The sines have to share the same numbers
  with the digits from the beginning and do not get to three digits in these steps, while the learned table does.
- **The recurrent network carries the whole word in its memory,** and loses the long ones. It has half the parameters and the same
  number of steps; more steps were not tried, so this is the result of this training, and not a limit of the network.

The table is of one seed, the 0. These are the lowest and the highest of five, for the longest length of the training:

| | `copy`, 8 letters | `reverse`, 8 letters | `add`, 3 digits |
|---|---:|---:|---:|
| learned positions | 100% | 100% | 99.6% to 100% |
| sines and cosines | 99.8% to 100% | 98.6% to 100% | 1% to 11% |
| no positions | 42% to 68% | 11% to 17% | 0% to 2% |
| recurrent network | 30% to 38% | 23% to 31% | 1% to 2% |

In the ten trainings of each task with positions of either kind, the next longer length stayed at 0%, but for one example of 500
in one of them.

### Where it looks

`run maps` draws the head that looks the most at what each answer needs, with the position needed and its share beside each row
that answers:

```text
$ ./run self-study/nlp/sequence-tasks run maps "copy marrecos"
Each row shares 100% among the columns: ░ from 5%, ▒ from 20%, ▓ from 40%, █ from 70%.

marrecos> marrecos.  right
layer 1, head 2, the one that looks the most at what each answer needs: 69% on average over 100 other inputs of length 8

     0         5         10        15
  0 m██
  1 a  ██
  2 r░░▓▓▒▒
  3 r  ██▒▒
  4 e  ██
  5 c  ██
  6 o  ██
  7 s  ██
  8 >██                                    97% on m (0)
  9 m  ██                                  98% on a (1)
 10 a                ██                     0% on r (2)
 11 r      ██                             100% on r (3)
 12 r                ██                     0% on e (4)
 13 e          ██                          97% on c (5)
 14 c          ░░▓▓░░░░                    61% on o (6)
 15 o              ██                      99% on s (7)
 16 s                ██

inputs of length 8: what each symbol of the answer takes, in each head, from the positions that it needs, and
the right answers with that head switched off (100% with all of them)
  symbol               1    2    3    4    5    6    7    8   without it
  layer 1, head 1    53%   0%   0%  42%  98%  80%  70%   1%         100%
  layer 1, head 2    97%  97%   0% 100%   0%  96%  62%  99%           1%
  layer 1, head 3    98%   0%   0%   5%  11%  95%   7%  37%           0%
  layer 1, head 4    67%  17%  96%   0%  93%  39%  51%  94%           1%
  layer 2, head 1    24%  88%   0%   1%   0%   0%   0%   6%         100%
  layer 2, head 2    22%  89%   0%   1%   0%   0%   0%   5%         100%
  layer 2, head 3    20%  88%   0%   1%   0%   0%   0%   9%         100%
  layer 2, head 4    22%  88%   0%   0%   0%   0%   0%   7%         100%
```

The diagonal of the copy is there, with holes. The table fills them: each head of the first layer looks at the letter to be
written for some symbols of the answer and looks at the sign `>` for others, and for every symbol some head has at least 70%. In
`reverse` the diagonal goes the other way, with the same kind of division. In `add` the first layer looks at the two digits of the
units and of the tens, and two heads of the second layer look at those of the hundreds.

**What the map does not say.** The last column is another measure: the right answers after one head is switched off, in a model
that stays the same otherwise.

- Head 1 takes 98% from the fifth letter, and without it all answers are still right, because head 4 takes the same letter.
- Head 3 looks at the right place for two symbols only, and without it no answer is right. A head that points to the wrong place
  may be telling which place the answer is at, and the map cannot tell this from noise.
- No head of the second layer is needed alone. They do much the same, and one of them can be lost.

A map shows where the weights went in this model and for this input. It does not show why the answer came out, and another seed
divides the same work in another way: in five trainings with other seeds, the share of the best head for the copy went from 41% to
85%.

### How often the demo could fail by bad luck

The demo trains smaller versions (words of 2 to 5 letters, numbers of 1 and 2 digits, 400, 600 and 1,000 steps) in less than a
minute and fails when the mean accuracy of a task is below 80%. The threshold was chosen after 30 trainings of each with other
seeds:

| | lowest | highest | below 80% |
|---|---:|---:|---:|
| `copy` | 93.1% | 100% | 0 of 30 |
| `reverse` | 100% | 100% | 0 of 30 |
| `add` | 91.4% | 100% | 0 of 30 |

Zero failures in 30 say that the chance of one is below about 10%, and not that it is zero. The demo uses a fixed seed, so on one
machine it always gives the same result, and the margin is there for processors that round in another way. With 400 steps instead
of 600, two seeds of the 30 got 79% and 84% of the reversals, and that is why it takes 600.

The addition of the normal size stops at three digits for the same reason. With four, 3 of 5 seeds got 10% or less of the longest
sums right after 3,000 steps and the other two nearly all, and more steps, a wider model or a third layer failed with some seed
too.

## Concepts

- **The task as a text.** The question, a sign and the answer are one sequence, and the loss counts only the answer.
- **Where to look.** For a word of $n$ letters, the place $n + i$ needs the place $i$ to copy and the place $n - 1 - i$ to
  reverse. An attention with the places on a circle does both with a rotation and a mirror.
- **The carry.** It can be read from the two digits of the place before, except when they add up to 9, and then from the digit
  just written.
- **Positions.** Without them, the causal mask still says how far a symbol is, less and less clearly.
- **Longer inputs.** To fit every example of 2 to 8 letters does not mean to have learned to copy.
- **Map and ablation.** Where a head looks, and what is lost without it, are two measures, and they disagree.
- **Luck.** Several seeds, each one looked at, and what zero failures in $m$ tries say.

The full explanation, with every number worked out, is in [Three small tasks](../../notes/three-small-tasks.md).

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 32 tests of
`tests/` with unittest, each named after what it shows:

- `test_tasks.py`: the answers against those of Python, a carry that crosses the whole number, no test input in the training, and
  targets only on the answer;
- `test_learning.py`: each task learned at a small size, above the threshold of the demo; the longest words lost without
  positions; a longer length not answered; the transformer against one of the layers of PyTorch with the same weights; and one
  pass against writing symbol by symbol;
- `test_maps.py`: the map of the copy concentrated on the letter to be written, and spread before the training; each letter with a
  head that looks at it; and a head that is off, which changes the scores and leaves the model as it was;
- `test_note.py`: every number of the concept note;
- `test_cli.py`: the interface from end to end, the prompt with lines piped in, the messages and the demo.

```sh
./run self-study/nlp/sequence-tasks test
```

## Limitations

- The models learn the lengths that they are trained on and nothing beyond. Other kinds of positions, which the literature
  compares for longer inputs, are not here.
- The tasks are toys: a program of three lines does each of them without a mistake. They are here to look into the model.
- The addition with one, two and three digits has a million and some sums, and the training reads 192,000 examples. Some of the
  short ones appear many times, and only the test inputs are sure to be new. Of the hundred sums of one digit, 13 are for the
  tests, so one wrong sum there is 8%.
- The sines, the models without positions and the recurrent network were trained with the settings chosen for the learned
  positions. With their own, they might do better.
- Switching a head off leaves the others with numbers that they never saw. A fall says that this model uses the head, and not how.
- Another computer may give slightly different numbers with the same seed, because the sums of PyTorch depend on the processor and
  on the number of threads.

## Beyond the assignment

- **The map while the model learns**, as an animation in the terminal: `run watch`.
- **The right answers by length**, on both sides of the last length of the training: `run lengths`.
- **A recurrent network on the same data**: `--kind recurrent`.
- **What each head is needed for**, with each one switched off: `run maps`.
- **A prompt** for any word or sum: `run`.

## References

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017.
- HAVIV, A. et al. Transformer Language Models without Positional Encodings Still Learn Positional Information. Findings of EMNLP,
  1382–1390, 2022.
- KAZEMNEJAD, A. et al. The Impact of Positional Encoding on Length Generalization in Transformers. arXiv, 2023.
- LEE, N. et al. Teaching Arithmetic to Small Transformers. arXiv, 2023.
- MICHEL, P.; LEVY, O.; NEUBIG, G. Are Sixteen Heads Really Better than One? arXiv, 2019.
- CHO, K. et al. Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation. EMNLP, 1724–1734,
  2014. The gated recurrent network.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
