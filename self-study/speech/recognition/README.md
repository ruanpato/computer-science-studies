**English** · [Português](README.pt-BR.md)

# Offline speech recognition: Vosk and Whisper

Two recognisers of Portuguese speech that run without a network, one that searches for the most probable words
(Vosk, built on Kaldi) and one that writes the text with a neural network (Whisper, through whisper.cpp). Both
receive the same audio and give the same kind of transcript, and they are compared by a word error rate written
here, checked on paper and against a library, with the text normalisation, the uncertainty and the speed beside
each number.

| | |
|---|---|
| Area | [Self-study](../../README.md), speech (TTS and STT) |
| Language and tools | Python 3.12 or newer with NumPy and SciPy; Vosk 0.3.45; whisper.cpp through pywhispercpp 1.5.1; JiWER 4.0.0 as the reference of the error rate; ruff; unittest |
| Runs in | `python`, with models and recordings fetched by `tools/fetch_dataset.py` |

Python has a package for each recogniser, and reads the WAV files with the reader of
[speech signal processing](../signal-processing/README.md).

## What it asks

A study that answers which of the two recognisers makes fewer mistakes in Portuguese, how fast each one is, and how
much the answer can be trusted.

- check the licence of the recordings and of each model, and fetch them by a script that checks a checksum;
- a Vosk pipeline and a Whisper pipeline with the same input and the same output;
- the word error rate by edit distance, and a normalisation of the texts;
- both pipelines on the same recordings, with the error rate and the real-time factor;
- everything without a network once the files are in `data/`.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/speech/recognition test                     # ruff and the 58 tests
./run self-study/speech/recognition demo                     # five scenes, each checked
./run self-study/speech/recognition run list                 # the recognisers, and what is in data/
./run self-study/speech/recognition run wer "o pato comeu o bolo" "o gato comeu bolo e fugiu"   # alignment and rate
./run self-study/speech/recognition run normalise "Custa R$ 3,50, ou 2% de 175."                # a text at each level
./run self-study/speech/recognition run transcribe fleurs:1  # the first sentence of FLEURS, by the three models
./run self-study/speech/recognition run transcribe recording.wav --model whisper-base --json    # any WAV file of this folder
./run self-study/speech/recognition run compare --sentences 10                  # the comparison, on ten sentences
./run self-study/speech/recognition run score build/compare.json --worst 3      # score it again, with the worst sentences
./run self-study/speech/recognition run score samples/invented.json --level raw # an invented comparison, without models
./run self-study/speech/recognition shell                    # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--threads` sets the threads of Whisper (4 by
default), `--repeat` hears everything more than once, and `--no-color` (before the command) or the `NO_COLOR` variable
turns the colours off; `python -m recognition --help` lists the commands.

The models and the recordings are registered in [`datasets.toml`](../../../datasets.toml) and described, with their
licences, in [the datasets](../../../docs/datasets.md). Fetch them once, from the root, outside the container (372 MB;
the first three are enough for `transcribe` on a file):

```sh
uv run tools/fetch_dataset.py vosk-small-pt whisper-tiny whisper-base fleurs-pt-br-dev-text fleurs-pt-br-dev-audio
```

After that nothing uses the network, which the containers of `./run` do not have. Without the files, the tests of the
real models and the last two scenes of the demo are skipped, and say what to fetch.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy`; `vosk==0.3.45` and `pywhispercpp==1.5.1` for the recognisers; `jiwer==4.0.0` for the comparison of the rate; ruff for the format and lint checks | `python3 -m recognition demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or uv | `uv run --no-project --with numpy --with scipy python -m recognition demo` and `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests`; add `--with vosk --with pywhispercpp` for the recognisers |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, vosk 0.3.45, pywhispercpp 1.5.1,
jiwer 4.0.0, ruff 0.17.6), with the files in `data/` and without them. On Windows, with Python 3.12.15, NumPy 2.5.5
and SciPy 1.18.1 and none of the three other packages, the tests that do not need them passed and the rest were
skipped, and the demo passed with three scenes. The recognisers were not run outside the container, and nothing was run
on Linux or macOS outside it.

### Example

```text
$ ./run self-study/speech/recognition run wer "Dona Zuleica comprou 2 galinhas" "dona zuleica comprou duas galinhas brancas" --level raw
ref: Dona Zuleica comprou 2    galinhas *
hyp: dona zuleica comprou duas galinhas brancas
     S    S               S             I

2 hits, 3 substitutions, 0 deletions, 1 insertion, 5 reference words
WER: 80.0%
```

The same two texts at the default level, `numbers`, have one error, the white hens: 20%.

## The comparison

The recordings are the development part of [FLEURS](https://huggingface.co/datasets/google/fleurs) in Brazilian
Portuguese: sentences about the news, read aloud. Each of the 147 sentences counts once, with its first reading. They
have 3,323 words after the normalisation and last 29.9 minutes. The dataset does not say how many people read, and
marks every reading as male.

```sh
./run self-study/speech/recognition run compare --repeat 3                         # about 25 minutes, most of them of Vosk
./run self-study/speech/recognition run compare --repeat 3 --model whisper-tiny --threads 1 --out build/tiny-1.json
./run self-study/speech/recognition run compare --repeat 3 --model whisper-base --threads 1 --out build/base-1.json
```

### Errors

| Recogniser | Size | Hits | Substituted | Deleted | Inserted | WER | 95% interval |
|---|---:|---:|---:|---:|---:|---:|---|
| `vosk-small` | 32 MB | 2,582 | 462 | 279 | 54 | 23.9% | 20.9% to 27.1% |
| `whisper-tiny` | 32 MB | 2,609 | 635 | 79 | 192 | 27.3% | 24.5% to 30.1% |
| `whisper-base` | 60 MB | 2,910 | 376 | 37 | 80 | **14.8%** | 13.0% to 16.6% |

- `whisper-base` is the best of the three, by 9.1 points over `vosk-small` (6.6 to 11.5) and 12.4 over `whisper-tiny`
  (10.5 to 14.5). It wrote 23 of the 147 sentences without a mistake, against 12 and 5.
- With files of the same size, `vosk-small` made fewer mistakes than `whisper-tiny`, by 3.3 points (0.8 to 5.9).
- They fail differently. Vosk loses words: 279 deletions, more than a third of its errors. Whisper writes something in
  place of what it did not understand: substitutions and insertions.
- Foreign names of places and people are among the worst sentences of the three.

### What the normalisation does

The same transcripts, scored at each level:

| Recogniser | `raw` | `plain` | `numbers` | `accents` |
|---|---:|---:|---:|---:|
| `vosk-small` | 41.8% | 26.7% | **23.9%** | 23.7% |
| `whisper-tiny` | 34.5% | 28.0% | **27.3%** | 26.5% |
| `whisper-base` | 21.3% | 15.5% | **14.8%** | 14.3% |

- `raw` compares the texts as they are written; `plain` removes capitals and punctuation; `numbers` also spells out
  numbers, ordinals, money, percentages and some units; `accents` also removes the accents.
- At `raw`, `whisper-tiny` beats `vosk-small`, and at `plain` it does not. Vosk writes no capitals and no commas, and
  the references have both. The order of the two depends on whether spelling counts, so the level is always part of
  the result. `numbers` is the one used above.

### Speed

Real-time factor, the recognition time divided by the 29.9 minutes of audio; each time is the median of three rounds.

| Recogniser | 1 thread | 4 threads | Loading the model |
|---|---:|---:|---:|
| `vosk-small` | 0.157 | it uses one | 0.84 s |
| `whisper-tiny` | 0.093 | 0.028 | 0.18 s |
| `whisper-base` | 0.206 | 0.062 | 0.22 s |

Measured in the container on a 13th Gen Intel Core i7-13620H with 16 logical processors, under Windows, with little else
running. On one thread, `whisper-tiny` is faster than Vosk and `whisper-base` is slower. All three are several
times faster than the speech. Whisper does the same work for a window of 30 seconds whatever it contains, and the
sentences last 12 seconds on average, so longer recordings would give it a lower factor; this was not measured.

### Text that nobody said

| Sound | `vosk-small` | `whisper-tiny` | `whisper-base` |
|---|---|---|---|
| 3 s of silence | nothing | `[MÚSICA]` | `[MÚSICA DE FUNDO]` |
| 3 s of noise | nothing | `[música]` | `[música]` |
| a kettle whistling at 2000 Hz | nothing | `[MÚSICA]` | `[MÚSICA DE FUNDO]` |

Whisper described music in the three sounds, and none had any. In the 147 sentences, where somebody always speaks, no
transcript was empty and no long phrase was invented: the longest transcript has 22% more words than its sentence.

### What the numbers do not show

- One kind of speech: prepared sentences, read aloud. A conversation, a street or a
  child would give other rates, and perhaps another order.
- An unknown number of readers, all marked as male. The intervals treat the sentences as independent, so with few
  readers they are narrower than they should be.
- Two small models of Whisper and the small one of Vosk. Larger models exist for both, and were not run.
- Vosk adds random noise to the samples, and may change a word when it hears the same recording again. Its three rounds
  gave 23.9%, 24.0% and 24.0%. Whisper repeated itself in the three rounds, but one thread and four did not write
  exactly the same: `whisper-base` has 15.0% with one.

## Concepts

- **Recognition by search.** The words that maximise $`P(X \mid W)\,P(W)`$: an acoustic model scores the sounds, a
  language model scores the sentence, and a beam search finds the best path through a graph that joins both with a
  pronunciation dictionary. Vosk works this way.
- **Recognition by writing.** An encoder reads a log mel spectrogram, and a decoder writes one piece of word after
  another, looking at the sound and at what it already wrote. Whisper works this way.
- **Word error rate.** The fewest substitutions, deletions and insertions that turn the reference into the transcript,
  divided by the words of the reference, by dynamic programming in $O(NM)$. It can pass 100%.
- **Percentile bootstrap.** The sentences are drawn again, with replacement, 5,000 times; the interval is the middle 95%
  of the rates. Two recognisers are compared on the same draws.
- **Real-time factor.** The time of recognition divided by the duration of the audio.

The full explanation, with worked examples, is in
[Speech recognition and its error rate](../../notes/speech-recognition.md).

### For the next works

From this folder, or with it in the path of Python:

- `recognition.audio.read(path)` gives any WAV file as mono, 16 kHz and 16 bits;
- `recognition.recognisers.load(name).transcribe(audio)` gives a transcript with its segments and its time;
- `recognition.wer.compare(reference, hypothesis)` counts the errors, and `recognition.normalise.normalise(text)`
  prepares both texts;
- `recognition.evaluate.run` and `score` do the whole comparison;
- `recognition.data.recordings()` and `data.load` give the recordings with what was read.

[Speech synthesis](../synthesis/README.md) uses the first four to measure how well its voices are understood.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 58
tests of `tests/` with unittest:

- `test_wer.py`: alignments counted on paper, with an empty reference, an empty transcript and rates above 100%; the
  alignment against the definition of the edit distance and against every alignment of short sequences; 300 random
  pairs against JiWER (skipped without it);
- `test_normalise.py`: each rule, and every number up to 9,999 read back by a parser written apart;
- `test_audio.py`: sines at the usual rates, with one and two channels, that keep their frequency and length, and what
  the filter removes;
- `test_data.py`: the table, the archive and the unpacking, on files made by the test;
- `test_evaluate.py`: the comparison with recognisers that recite a script, the counts of the invented comparison by
  hand, and the width of the interval against the formula of a proportion;
- `test_recognisers.py`: the real models on silence and on three fixed recordings, whose transcripts must not be empty
  and must have most of the words right (skipped without the models, the recordings or the packages);
- `test_cli.py`: the reports against `tests/expected/`, the messages for wrong input, and the demo from start to end.

```sh
./run self-study/speech/recognition test
```

A failed check prints what its command wrote, and each test of `test_cli.py` says in one sentence what it shows.

## Limitations

- Only WAV files are read, of the kinds that the reader of [signal processing](../signal-processing/README.md) knows. No
  MP3 and no microphone: nothing here records anybody.
- Whole recordings only. Vosk can give partial results while somebody speaks, and the work does not use them.
- The normalisation knows Brazilian Portuguese and a few units. It does not spell out hours, dates, Roman numerals or
  abbreviations, and a letter said by its name ("pê") is not the letter.
- Feminine numbers are written as masculine on both sides, so confusing "duas" with "dois" costs nothing.
- The speed was measured on one machine, through a container. The order may change on another one.
- The dataset has news sentences with names of real people, so the repository has no recording and no transcript of it,
  only counts and rates. Running `score --worst` shows the sentences on your machine.

## Beyond the assignment

- **Errors by kind.** Substitutions, deletions and insertions for each recogniser, and the alignment of the worst
  sentences: `run score build/compare.json --worst 5`.
- **Two sizes of Whisper**, with the gain and the cost of the larger one.
- **Intervals.** A bootstrap interval for each rate and for each difference, on the same draws.
- **The effect of the normalisation** as a table, and a saved comparison that can be scored again at another level
  without the models: `run score build/compare.json --level accents`.
- **Sounds without speech**: scene 4 of the demo plays silence, noise and Dona Zuleica's kettle to the three models.

## References

- WAGNER, R. A.; FISCHER, M. J. The String-to-String Correction Problem. Journal of the ACM, 21(1), 168–173, 1974.
- BISANI, M.; NEY, H. Bootstrap estimates for confidence intervals in ASR performance evaluation. ICASSP, 2004.
- RADFORD, A. et al. Robust Speech Recognition via Large-Scale Weak Supervision. arXiv, 2022.
- CONNEAU, A. et al. FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech. SLT, 798–805, 2023.

Each entry, with its DOI and where it was checked, is in the
[self-study references](../../../docs/references/self-study.md), with the documentation of Vosk, whisper.cpp and JiWER.
