**English** · [Português](README.pt-BR.md)

# Keyword spotting with MFCCs and a small network

A second of sound goes in, and one of twelve answers comes out: "yes", "no", "up", "down", "left", "right", "on", "off",
"stop", "go", another word, or nobody speaking. The sound becomes MFCCs with the code of
[signal processing](../signal-processing/README.md), and the answer comes from the network of
[neural networks from scratch](../../../artificial-intelligence/neural-networks/README.md). The accuracy is measured on
people that the training never heard, and a convolutional network in PyTorch learns from the same clips. For those who
have not fetched the recordings, a kitchen robot called Bip-Bop learns four whistled commands.

| | |
|---|---|
| Area | [Self-study](../../README.md), speech (TTS and STT) |
| Language and tools | Python 3.12 or newer with NumPy and SciPy; PyTorch 2.15.0 for the convolutional network; scikit-learn 1.9.1 and librosa 1.0.1 as references of the tests; ruff; unittest |
| Runs in | `python`, with recordings fetched by `tools/fetch_dataset.py` |

Python is the language of the two works that this one joins, so both are imported as packages.

## What it asks

A study that answers how well a small network written from scratch understands a short list of commands from strangers.

- check the licence of a dataset of commands, and fetch it by a script that checks a checksum;
- extract MFCCs with the code of the speech studies;
- train the network from scratch on a few words, with a category for the others;
- measure the accuracy and the confusion matrix on people who are not in the training, from a seed, above the baseline of
  the most frequent class;
- a command that classifies a WAV file;
- the comparison with a reference library on the same data.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/speech/keyword-spotting test                       # ruff and the 60 tests
./run self-study/speech/keyword-spotting demo                       # seven scenes, each checked
./run self-study/speech/keyword-spotting run list                   # the commands, and what is in data/ and in build/
./run self-study/speech/keyword-spotting run train whistles         # train, test and save: about 20 s
./run self-study/speech/keyword-spotting run classify whistle:coffee:47                    # neighbour 47 wants coffee
./run self-study/speech/keyword-spotting run train speech           # the same with people: 2 to 3 minutes
./run self-study/speech/keyword-spotting run classify recording.wav # a WAV file of this folder
./run self-study/speech/keyword-spotting run classify speech:stop:12 --json                # a test recording, as JSON
./run self-study/speech/keyword-spotting run save speech:go speech:marvin speech:stop --pause 1   # into build/sound.wav
./run self-study/speech/keyword-spotting run listen build/sound.wav # the commands of a longer sound, with their times
./run self-study/speech/keyword-spotting run evaluate --model speech --stream 1000         # a long row of test clips
./run self-study/speech/keyword-spotting run new-words speech       # unknown words that the training never heard
./run self-study/speech/keyword-spotting run compare speech --threads 2                    # beside the convolutional one
./run self-study/speech/keyword-spotting shell                      # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--no-color` (before the command) or the `NO_COLOR`
variable turns the colours off, and `python -m keyword_spotting --help` lists the commands. The options of `train` are
`--hidden`, `--epochs`, `--learning-rate`, `--copies` and `--seed`. Models go to `build/`, which Git ignores.

The recordings are registered in [`datasets.toml`](../../../datasets.toml) and described, with their licence, in
[the datasets](../../../docs/datasets.md). Fetch them once, from the root, outside the container (342 MB):

```sh
uv run tools/fetch_dataset.py speech-commands-validation speech-commands-test
```

After that nothing uses the network, which the containers of `./run` do not have. Without the files, two tests and the
last scene of the demo are skipped, and the commands that need them say what to fetch.

### A microphone

A container has no microphone. `listen -` reads raw 16-bit mono samples at 16 kHz from the standard input, so any program
that records can be its ear. On Linux, from this folder, outside the container:

```sh
arecord -t raw -f S16_LE -r 16000 -c 1 | python3 -m keyword_spotting listen - --model speech
```

In a terminal one line shows the answer of each tenth of a second, and a command that is announced stays on the screen.
The tests feed this command with samples from a file; **it was not tried with a microphone**.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy`; `torch` for `compare`; `scikit-learn` and `librosa` for the tests that compare with them; ruff for the format and lint checks | `python3 -m keyword_spotting demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or uv | `uv run --no-project --with numpy --with scipy python -m keyword_spotting demo` and `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests` |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.15.0, scikit-learn 1.9.1,
librosa 1.0.1, ruff 0.17.6), with the recordings and without them. On Windows, with Python 3.12.15, NumPy and SciPy and
none of the other packages, 56 tests passed and 4 were skipped, and the demo passed with its seven scenes. `compare` was not
run outside the container, and nothing was run on Linux or macOS outside it.

### Example

```text
$ ./run self-study/speech/keyword-spotting run classify speech:stop:12 speech:stop:3
stop/135c6841_nohash_1.wav: stop
  stop    100.0%  ##############################
  off       0.0%
  unknown   0.0%
  on        0.0%
  go        0.0%

stop/0c40e715_nohash_1.wav: off
  off      61.7%  ###################
  stop     21.6%  ######
  up       16.6%  #####
  on        0.0%
  unknown   0.0%

model: speech.json, trained on speech
```

The second one is a mistake. The next sections count them.

## From the sound to the decision

```mermaid
flowchart LR
    A["WAV file<br/>any rate and channels"] --> B["mono, 16 kHz,<br/>one second"]
    B --> C["13 MFCCs<br/>in 51 frames"]
    C --> D["663 numbers,<br/>standardised"]
    D --> E["128 ReLU units"]
    E --> F["softmax over<br/>12 classes"]
    F --> G["classify:<br/>the most probable"]
    F --> H["listen: mean of 3 windows,<br/>threshold, rest"]
```

1. **One second at 16 kHz.** A file is averaged to mono and converted. A short sound is centred between zeros, and a long
   one keeps its loudest second.
2. **MFCCs.** Frames of 512 samples (32 ms) every 320 (20 ms), 40 mel filters from 20 Hz, and the first 13 coefficients,
   by `speech_signal.features`.
3. **Standardisation** of each of the 663 numbers, with the mean and the deviation of the training set.
4. **The network**, `neuralnet.Network([663, 128, 12])`: 86540 weights, cross-entropy, batches of 64, a learning rate of
   0.01 with a momentum of 0.9, and 20 epochs. The epoch that is best on the validation speakers is kept.
5. **Changed copies.** The training set is used once as it is and four times with each word moved by up to 0.1 s and
   mixed with noise at 0 to 20 dB.
6. **A sound that goes on** gets an answer each tenth of a second. `listen` averages three of them, announces a command
   whose mean reaches 0.7, and rests for a second.

## The people

[Speech Commands](../../../docs/datasets.md), version 0.02, has recordings of one second of 35 English words, under
CC BY 4.0. This work uses two of its three archives, and no speaker is in two of the parts below:

| Part | Comes from | Clips | People |
|---|---|---:|---:|
| training | the validation archive | 4111 | 209 |
| validation, which chooses the epoch | the validation archive, 15% of its speakers | 712 | 37 |
| test | the test archive, whole | 4890 | 239 |

- The commands are ten words. The other 25 are the class `unknown`, which has about twice as many training clips as a
  command, with as many of each word as possible.
- The clips of `silence` for the training are seconds of noise at random levels: the recording of a tap that comes in the
  archive, and nine synthetic noises, from white to brown. In the test they are the 408 clips of the test archive.
- The test has about 400 clips of each class, so always giving the same answer gets **8.3%**.

## The result

`train speech` and `evaluate`, with seed 1: an accuracy of **60.4%**, with a 95% interval of 57.9% to 63.1% by a bootstrap
over the speakers, on 4890 clips of people that the training never heard.

```text
real \ said  yes   no   up  down  left  right   on  off  stop   go  unknown  silence  recall  precision
yes          327   16    2     .    22      3    .    1     2    5       40        1   78.0%      84.9%
no             3  188   13    43    10      3    9    4     1   81       49        1   46.4%      53.3%
up             .   12  211    22    14      4   20   56    27   22       35        2   49.6%      49.3%
down           1   32    9   210    10      2   24    2    13   34       68        1   51.7%      54.7%
left          28   11   29     6   238     20    3    6     5    9       56        1   57.8%      66.3%
right          5    4    8     6    22    247    7    4     4   11       78        .   62.4%      73.5%
on             .    2   12    18     .      4  261   20     3   12       61        3   65.9%      68.3%
off            3    4   44     3    15      6   18  252     9    7       40        1   62.7%      66.0%
stop           4    9   21    12     7      3    4   15   289   15       29        3   70.3%      75.5%
go             .   61   14    32     5      4   10    6     1  230       38        1   57.2%      48.1%
unknown       11   12   16    30     9     27   20   10    11   37      223        2   54.7%      30.8%
silence        3    2   49     2     7     13    6    6    18   15        7      280   68.6%      94.6%
```

- "yes" is the easiest command. "no" is taken for "go" in 81 clips and "go" for "no" in 61: the two words have
  the same vowel, and differ only in a short consonant.
- "up" and "off", two short words with a noise at the end, are exchanged in 100 clips.
- 45% of the clips of other words are not called `unknown`, and almost all of them are taken for a command. "wow" is
  mostly taken for "no", and "four" for "go".
- Almost nothing that was said is called silence. The opposite happens: 49 of the 408 clips of silence are called "up".

The author of the dataset gives 88.2% for a convolutional network trained on the whole version 2, which has about
twenty times as many recordings as this training.

### Beside a convolutional network

`compare speech` trains two networks on the same matrices, from the same seeds, with and without the changed copies: the
one from scratch, and a convolutional one in PyTorch, with 16 and 32 filters of 3 by 5. The test clips are also moved by
up to 0.1 s and 0.2 s, and mixed with the noises of the test archive.

| Network and training | Weights | As it is | Moved 0.1 s | Moved 0.2 s | Noise at 10 dB | Noise at 0 dB |
|---|---:|---:|---:|---:|---:|---:|
| from scratch, without copies | 86540 | 55.0% | 52.6% | 47.8% | 21.9% | 10.8% |
| convolutional, without copies | 21804 | 67.8% | 66.5% | 63.5% | 39.6% | 20.5% |
| from scratch, four copies | 86540 | 60.7% | 60.6% | 57.7% | 56.0% | 40.1% |
| convolutional, four copies | 21804 | **70.5%** | **70.4%** | **67.9%** | **69.1%** | **54.2%** |

Each number is the mean of three seeds, which differ by 2.9 points at most.

- The convolutional network is ahead by 10 points on the clips as they are, with a quarter of the weights.
- The copies give 6 points to the network from scratch and 3 to the other. In the noise they are worth much more: at
  10 dB, 34.1 points and 29.5.
- After the copies, words moved by up to 0.1 s, as in the training, cost nothing. At 0.2 s both networks lose 2 to 3 points.

The comparison says what the convolution is worth. That the network from scratch computes what it should is shown by
another one: `convnet.twin` copies it to PyTorch, weight by weight, and both train on the same batches. A test does it
with 16 units and whistles: after three epochs, the probabilities and the weights of the two differ by less than
$10^{-8}$.

### Words that nobody taught

`new-words speech` asks if `unknown` works for words that are not in the training. The 25 words are split into five
groups, and the test clips of each group go to a network that trained without any of its words.

| The 408 test clips of other words | Called `unknown` |
|---|---:|
| by a network that learned all the 25 words | 54.7% |
| by networks that never heard the word that they judge | 48.0% |

Without having heard the word, the rate is 6.7 percentage points lower. With the whistles the two numbers are 99.5% and 50.0%: four other whistles are
too few to say what a command is not.

### A sound that goes on

`evaluate --stream 1000` puts a thousand test clips of words in a row, one second apart: 921 commands in 33.4 minutes.

| | Commands | |
|---|---:|---:|
| announced right | 568 | 61.7% |
| announced as another command | 161 | 17.5% |
| missed | 192 | 20.8% |
| announcements of nothing | 66 | 2.0 per minute |

Two false announcements per minute are far too many for a device in a kitchen. `--threshold` in `listen` exchanges them
for missed commands.

### The whistles of Bip-Bop

A whistle is a melody of a few notes, drawn by the computer. Each invented neighbour has a pitch, a speed, a breath and a kitchen.
`train whistles` learns from 24 neighbours and is tested on 24 others: 99.5% of 432 clips, against 44.4% of the most
frequent class. The numbers are high because the problem is easy. They show that the path works, and say nothing about voices.

| Network and training | As it is | Moved 0.1 s | Moved 0.2 s | Noise at 10 dB | Noise at 0 dB |
|---|---:|---:|---:|---:|---:|
| from scratch, without copies | 96.4% | 89.0% | 77.8% | 47.8% | 31.2% |
| convolutional, without copies | 98.8% | 94.1% | 79.9% | 42.0% | 11.6% |
| from scratch, four copies | 99.6% | 98.2% | 90.4% | 99.3% | 96.9% |
| convolutional, four copies | 100.0% | 99.1% | 96.1% | 99.9% | 99.5% |

They are means of three seeds, which differ by up to 24.5 points, in the noise.

## Concepts

- **MFCCs.** The energies of mel filters, in decibels, and the cosine transform of them: thirteen numbers that describe the shape
  of the spectrum in each frame.
- **A multilayer perceptron**, trained by backpropagation and gradient descent with momentum. One answer costs as many
  multiplications as there are weights; with the MFCCs, 3 ms on the machine below.
- **The classes `unknown` and `silence`**, without which the softmax gives a command to a sneeze.
- **Speakers, and not clips, are split**, and drawn by the bootstrap.
- **Augmentation**: copies with a move in time and noise at a given signal-to-noise ratio.
- **Convolution and pooling**: weights that are shared over time, and why they forgive a word that starts late.

The times are from a 13th Gen Intel Core i7-13620H with 16 logical processors, under Windows, in a container, with
others running. The full explanation, with worked examples, is in [Keyword spotting](../../notes/keyword-spotting.md).

### For the next works

- `keyword_spotting.model.Spotter.load(path)` has `probabilities(samples)` for a second of sound;
- `keyword_spotting.stream.listen(spotter, pieces)` gives the commands of a sound that arrives in pieces of any size.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 60
tests of `tests/` with unittest. They take about 3 minutes with the recordings.

- `test_clips.py`: the classes, the loudest second, and a split that never divides a person;
- `test_mfccs.py`: the MFCCs against librosa, the standardisation, the moves, the signal-to-noise ratio that was asked
  and the slope of the coloured noises;
- `test_speech.py`: small archives with the layout of Speech Commands, in which people whistle, the official rule that
  gives each person to a part, and the real recordings, with nobody on two sides (skipped without them);
- `test_model.py`: the whole way on whistles, above the baseline and equal from the same seed, the twin in PyTorch, and
  the matrix and the rates against scikit-learn;
- `test_experiments.py`: each unknown word is judged by a network that never heard it, and each command of a long sound
  is right, wrong or missed;
- `test_stream.py`: pieces of any size, the threshold, the rest, the score counted by hand, and a noisy minute;
- `test_cli.py`: files at other rates, what is refused and the advice given, the standard input, and the demo.

```sh
./run self-study/speech/keyword-spotting test
```

A failed check prints what its command wrote, and each test says in its name what it shows.

## Limitations

- Four in ten clips are misunderstood. It is a study of the path, and not something to open a door with.
- The training is small. The training archive of Speech Commands was not used; the whole set has 2.4 GB.
- **The test was seen once before the last change of the training.** With the tap as the only noise, the accuracy was 58.5%
  and the recall of silence 40%. The synthetic noises came after that result, so the number for silence is a little
  optimistic. The other choices (13 coefficients, 128 units, four copies, 20 epochs) were made on the validation speakers.
- The accuracy on the validation speakers, 68.5%, is higher than that of the test: it chose the epoch and the settings,
  and its silence has the same noises as the training.
- The test archive does not say from which recordings its clips of silence were cut, so some may be of the same tap.
- The commands are English words, said by volunteers who recorded themselves in a browser. The accents and the
  microphones are theirs, and the accuracy for each kind of person is not known.
- One second is fixed. A command said slowly is cut, and two commands in one second are one answer.
- The fully connected network depends on where the word is. The copies help up to the 0.1 s that they cover.
- `unknown` is a list of 25 words, and a probability near 100% is no proof: a trombone may be "music".
- No level is normalised. A very quiet recording may be taken for silence.
- The stream is made of clips with quiet pauses, not of a conversation.
- No microphone was used, and nothing here plays a sound.
- The results come from one machine. From the same seed, another processor or version of NumPy may change the last digits
  of the weights, and a few answers with them.

## Beyond the assignment

- **Changed copies**, moved and noisy, and their effect on five versions of the test: `run compare speech`.
- **A live view** in the terminal, with a smoothed decision: `run listen <file>`, or `--all` for every tenth of a second.
- **A convolutional network** beside the one from scratch, and the twin that shows that the latter computes the same as
  PyTorch.
- **Unknown words that nobody taught**: `run new-words speech`.
- **False announcements per minute** in a long sound: `run evaluate --stream 1000`.
- **A language of whistles**, so that everything works without the recordings.

## References

- WARDEN, P. Speech Commands: A Dataset for Limited-Vocabulary Speech Recognition. arXiv, 2018.
- CHEN, G.; PARADA, C.; HEIGOLD, G. Small-footprint keyword spotting using deep neural networks. ICASSP, 4087–4091, 2014.
- SAINATH, T. N.; PARADA, C. Convolutional neural networks for small-footprint keyword spotting. Interspeech, 1478–1482,
  2015\.

Each entry, with its DOI and where it was checked, is in the
[self-study references](../../../docs/references/self-study.md), with the pages of PyTorch.
