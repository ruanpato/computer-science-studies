**English** · [Português](keyword-spotting.pt-BR.md)

# Keyword spotting

A device that obeys "stop" and "go" does not need to write down everything that is said. It needs to choose, many times
per second, among a short list of words, and to stay quiet for everything else. This note follows that choice from a
second of sound to a decision: the numbers that the network reads, the two classes that are not commands, why people and
not recordings are kept for the test, what changed copies of the recordings teach, why a convolutional network does
better with fewer weights, and how a sound that never stops becomes a list of commands.

**Before reading:** [speech signal processing](speech-signal-processing.md), for the MFCCs;
[neural networks](../../artificial-intelligence/notes/neural-networks.md), for layers, backpropagation and the gradient
descent with momentum.
**In this repository:** [keyword spotting](../speech/keyword-spotting/README.md), which uses the MFCCs of
[signal processing](../speech/signal-processing/README.md) and the network of
[neural networks from scratch](../../artificial-intelligence/neural-networks/README.md).

## One second, one answer

A recogniser of sentences [searches for a sequence of words](speech-recognition.md). Here the vocabulary is closed and
the clip has one word, so the problem is a classification: one vector in, one class out.

### How it works

```mermaid
flowchart LR
    A["1 s of sound<br/>16000 samples"] --> B["51 frames<br/>of 32 ms"]
    B --> C["13 MFCCs<br/>per frame"]
    C --> D["663 numbers,<br/>standardised"]
    D --> E["hidden layer"]
    E --> F["softmax over the classes"]
    F --> G["the most probable one"]
```

1. The clip is fixed at one second. A shorter one is centred between zeros; a longer one keeps its loudest second, the
   window with the largest sum of squares.
2. The MFCCs are taken every 20 ms. With centred frames, $N$ samples and a hop of $H$ samples give
   $1 + \lfloor N / H \rfloor$ frames.
3. The matrix of coefficients by frames is read row by row as one vector.
4. Each number is standardised with the mean and the standard deviation that it has in the training set:

```math
x'_i = \frac{x_i - \mu_i}{\sigma_i}
```

The first coefficient is a sum of decibels and may be in the hundreds, while the others are in the tens. Without this
step the gradient would follow the first one. The $\mu_i$ and $\sigma_i$ come from the training set only, and are saved
with the model: a recording that arrives later must be treated in the same way.

### Worked example

With $N = 16000$ and $H = 320$ there are $1 + 50 = 51$ frames, and $13 \times 51 = 663$ numbers. A hidden layer of 128
units and an output of 12 classes need

```math
(663 \times 128 + 128) + (128 \times 12 + 12) = 84992 + 1548 = 86540
```

weights, of which 98% are in the first layer.

### Cost

One answer is one second of MFCCs, $O(F \cdot M \log M)$ for $F$ frames of $M$ samples, and two products of matrices with
as many multiplications as there are weights. A processor does both in a few milliseconds.

### In the code

`Recipe` and `Scaler`, in `mfccs.py`, turn clips into standardised matrices. `fit`, in `clips.py`, gives exactly one
second. `Spotter`, in `model.py`, keeps the recipe, the scaler and the network in one file.

## The classes that are not commands

Most of what a microphone hears is not a command. A network with only the classes "stop" and "go" must answer one of
them to a sneeze, because the outputs of a softmax always add up to 1. So two classes are added:

- **unknown**: any other word;
- **silence**: nobody speaking, which is never an absence of sound.

### What "unknown" can learn

A command is a region of the space of sounds. "Unknown" is everything outside all of those regions, and no list of words
covers it. The network sees examples of some words and draws a border that separates *those* from the commands. A word
that it never heard falls on either side.

The honest way to measure this keeps words, and not only people, out of the training: the unknown words are split into
groups, and the test recordings of each group are judged by a network that trained without any of its words. The
difference from the recall of the usual network is what having heard the word was worth.

### How many examples of it

A dataset may have twenty-five other words for ten commands. With all of them, the cheapest way to lower the loss is to
say "unknown" often. The work keeps twice as many unknown clips as it has of one command, with the same number of each
word as far as they go. The proportion is a choice about which mistake is worse: more unknown clips mean fewer false
commands and more commands that are ignored.

### In the code

`Task.label`, in `clips.py`, maps every word to a class. `fewer_unknown`, in `speech.py`, chooses the clips, `rooms`, in
`sets.py`, makes those of silence, and `new_words`, in `experiments.py`, takes words out of the training.

## New people

Recordings of one person resemble each other: the same voice, the same microphone, the same room. If some of them are in
the training and others in the test, the network may recognise the room, and the accuracy says nothing about the next
person who arrives. So the split is made by **speaker**: everything that a person said falls on the same side.

### How it works

Speech Commands gives each person a number and a rule that needs no list. With $h$ the SHA-1 of the number, read as an
integer:

```math
p = 100 \cdot \frac{h \bmod 2^{27}}{2^{27} - 1}
\qquad
\begin{cases}
p < 10 & \text{validation} \cr
10 \le p < 20 & \text{test} \cr
p \ge 20 & \text{training}
\end{cases}
```

The same person gets the same $p$ for ever, so recordings added later never move anybody from one side to the other.

### What the number is worth

The accuracy on the test is an estimate, and its uncertainty comes from the people who happened to be in it. The
**bootstrap over speakers** repeats many times: draw as many people as there are, with replacement, and compute the
accuracy over all their clips. The 2.5% and 97.5% percentiles of those accuracies are an interval. Drawing clips instead of
people would treat twenty recordings of one person as twenty independent pieces of evidence, and the interval would be too
narrow.

### Worked example

Forty people recorded ten clips each. The network is always right for thirty of them and always wrong for the other ten:
the accuracy is 75%.

- Over clips, the standard error is $\sqrt{0.75 \times 0.25 / 400} = 2.2$ points.
- Over people, it is $\sqrt{0.75 \times 0.25 / 40} = 6.8$ points, three times as much. There were forty pieces of
  evidence, and not four hundred.

### In the code

`official_part`, in `speech.py`, is the rule above. `split_speakers`, in `clips.py`, splits a set again, for the
validation. `Sets`, in `sets.py`, refuses to exist when a person is in two of its parts, and `speaker_interval`, in
`evaluate.py`, is the bootstrap.

## Reading the mistakes

The **confusion matrix** counts $C_{ij}$, the clips of class $i$ that were taken for class $j$. Its diagonal has the right
answers. From it come, for each class,

```math
\text{recall}_i = \frac{C_{ii}}{\sum_j C_{ij}}
\qquad
\text{precision}_i = \frac{C_{ii}}{\sum_j C_{ji}}
```

The recall of "stop" says how often the device obeys when somebody says it. Its precision says how often somebody had said
it when the device stops.

### Worked example

| real \ said | yes | no | unknown | recall |
|---|---:|---:|---:|---:|
| yes | 8 | 1 | 1 | 80% |
| no | 2 | 7 | 1 | 70% |
| unknown | 3 | 1 | 16 | 80% |
| precision | 62% | 78% | 89% | |

The accuracy is $`(8 + 7 + 16) / 40 = 77.5\%`$. Always answering "unknown" gives $`20 / 40 = 50\%`$: this is the
**majority baseline**, and an accuracy means little without it. Five of the thirteen times that the network said "yes",
nobody had.

### In the code

`confusion`, `per_class`, `majority` and `by_word`, in `evaluate.py`; `by_word` says what each unknown word was taken for.

## Changed copies

A network with tens of thousands of weights learns a few thousand recordings by heart. **Augmentation** gives it more of
them without recording anything: copies with a change that does not alter the word.

- **A shift in time.** The word may start a little earlier or later in the window. In a fully connected layer each weight
  belongs to one coefficient of one frame, so a word that moves by five frames meets other weights. The copies have to
  show it at each place.
- **Noise.** A kitchen is added to a word recorded in a quiet room. The ratio between the two is measured in decibels.

### How it works

With $P$ the mean of the squares of a sound, a word $x$ and a noise $n$ are mixed as $`x + g\,n`$, and the gain that
gives a signal-to-noise ratio of $r$ dB is

```math
r = 10 \log_{10} \frac{P_x}{g^2 P_n}
\quad\Longrightarrow\quad
g = \sqrt{\frac{P_x}{P_n \, 10^{r / 10}}}
```

Only the training set is changed. The test set is kept as it is, and its own changed versions, with other seeds and other
noises, measure how well each network bears them.

### Worked example

A word has $P_x = 0.01$ and a tap has $P_n = 0.0004$.

- At 10 dB, $g = \sqrt{0.01 / (0.0004 \times 10)} = \sqrt{2.5} = 1.58$.
- At 0 dB, $g = \sqrt{0.01 / 0.0004} = 5$: the noise has the same energy as the word over the whole second, and is louder
  than it in the parts where nobody speaks.

### In the code

`shift`, `mix`, `coloured` and `copies`, in `augment.py`.

## Weights that slide

A **convolutional** layer has small filters instead of one weight per input. Each filter is moved over the frames and the
coefficients, and gives one number at each place:

```math
y_{c,t} = b + \sum_{i}\sum_{j} w_{i,j}\, x_{c+i,\,t+j}
```

It detects the same thing wherever it happens. A **maximum** over small blocks follows, which keeps that the thing
happened and forgets a little of where.

### Worked example

In one dimension, the filter $(1, 3)$ looks for a small value followed by one three times as large.

| input | output of the filter | its maximum |
|---|---|---:|
| 0 0 1 3 0 0 0 | 0 3 10 3 0 0 | 10 |
| 0 0 0 0 1 3 0 | 0 0 0 3 10 3 | 10 |

The pattern moved by two places, and so did the answer; the maximum did not change. A unit of a fully connected layer that
learned the first input has the weights $(0, 0, 1, 3, 0, 0, 0)$. It gives 10 to the first one and 0 to the second.

### Cost

The network of the work has 16 filters of 3 by 5 on the matrix, then 32 filters of 3 by 5 on those 16 maps, each layer
followed by a maximum over 2 by 2, and one layer of weights to the classes. For 13 coefficients, 51 frames and 12 classes:

| layer | output | weights |
|---|---|---:|
| 16 filters of 3 × 5 | 16 × 13 × 51 | 16 × (15 + 1) = 256 |
| maximum | 16 × 6 × 25 | 0 |
| 32 filters of 3 × 5 × 16 | 32 × 6 × 25 | 32 × (240 + 1) = 7712 |
| maximum | 32 × 3 × 12 = 1152 | 0 |
| to the classes | 12 | 1152 × 12 + 12 = 13836 |

They are 21804 weights, a quarter of those of the network above. There are more multiplications, though: each filter is
used at every place, which takes $256 \times 663 + 7712 \times 150 + 13836 \approx 1.3$ million of them against 86 thousand.

### In the code

`convolutional`, in `convnet.py`, in PyTorch. `twin`, in the same file, is the network from scratch copied to PyTorch, and
`train_twins` trains both on the same batches to show that they stay equal.

## A sound that goes on

A microphone gives no clips. The sound is cut into windows of one second that advance by a tenth of a second, and the
network answers for each one. A word is then seen several times, whole in some windows and cut in others, and a decision
has to come out of the sequence.

### How it works

1. **Average** the probabilities of the last three windows. One strange window alone decides nothing.
2. **Announce** a command when its average is the largest and reaches a threshold.
3. **Rest** for one second after an announcement. The same word is still in the next windows, and must not count twice.

The threshold exchanges one mistake for another: a higher one gives fewer announcements of nothing and more commands
missed.

### Worked example

The probability of "stop" in five windows, with a threshold of 0.7:

| window | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| probability | 0.10 | 0.90 | 0.95 | 0.60 | 0.10 |
| average of three | | | 0.65 | 0.82 | 0.55 |
| announced | | | | stop | |

The word is announced one window after its best one. The average costs a little time, and buys the silence of the
isolated peaks.

### How to score it

The accuracy over clips says little here, because it never counts what the device says while nobody talks to it. With the
times of the commands known, each one is announced right, announced as another command, or missed, and every
announcement that is left answers nothing. The last kind is counted per minute: it is what makes people unplug a device.

### In the code

`listen` and `score`, in `stream.py`; `street`, in `experiments.py`, makes a long sound out of test clips.

## Common mistakes

- **Splitting recordings instead of people.** The accuracy goes up and means less. Look for the same speaker on both
  sides before anything else.
- **Standardising with the test set inside.** The mean and the deviation are part of the model, and come from the
  training.
- **Choosing with the test set.** The size of the network, the number of copies and the epoch are chosen on validation
  speakers. A choice made on the test makes its accuracy a promise that the next people will not keep.
- **Taking digital silence for silence.** A network that learned only zeros answers a command to an empty room. Silence
  needs rooms, and different ones.
- **Trusting a probability of 99%.** The softmax compares the classes that it knows. A trombone can get 99% of "music".
- **Comparing accuracies without the baseline.** With ten commands, unknown and silence in equal parts, guessing gives
  8.3%. With 90% of the clips of one class, guessing gives 90%.

## Check yourself

1. How many frames does a clip of one second have with a hop of 160 samples? What happens to the number of weights of the
   first layer? Check with `Recipe(hop=160).shape`.
2. Why does the interval by speakers in the example above come out about three times as wide as the one by clips? What would
   it be if each person had recorded one clip?
3. A device announces every command that is said, and ten others per hour. Which of recall and precision is perfect? What
   would you change in the rule, and what would it cost?
4. Run `python -m keyword_spotting listen` on a WAV file with `--all` and `--threshold 0.95`, and then with 0.4. Which
   announcements appear, and were they commands?
5. Why does the fully connected network gain more from copies moved in time than the convolutional one?

## References

- WARDEN, P. Speech Commands: A Dataset for Limited-Vocabulary Speech Recognition. arXiv, 2018. The dataset, how the
  voices were collected, the classes "unknown" and "silence", and the measures for a sound that goes on.
- CHEN, G.; PARADA, C.; HEIGOLD, G. Small-footprint keyword spotting using deep neural networks. ICASSP, 4087–4091, 2014.
  A deep network that predicts the keywords directly, with a step that turns its probabilities into one score.
- SAINATH, T. N.; PARADA, C. Convolutional neural networks for small-footprint keyword spotting. Interspeech, 1478–1482,
  2015\. The convolutional network against the fully connected one, with few weights.
- LECUN, Y.; BOTTOU, L.; BENGIO, Y.; HAFFNER, P. Gradient-based learning applied to document recognition. Proceedings of
  the IEEE, 86(11), 2278–2324, 1998. Shared weights, subsampling and why they suit patterns that move.
- BISANI, M.; NEY, H. Bootstrap estimates for confidence intervals in ASR performance evaluation. ICASSP, 2004. The
  bootstrap for speech recognition.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
