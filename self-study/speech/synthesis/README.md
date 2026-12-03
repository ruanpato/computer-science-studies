**English** · [Português](README.pt-BR.md)

# Speech synthesis: from gTTS and pyttsx3 to Coqui TTS and Piper

Voices that say Portuguese text, and a way to compare them. Bip-Bop is a formant synthesiser written from scratch, with
rules from spelling to sounds and a few resonators. Piper and a model of Coqui TTS are neural voices that run on the
processor, without a network. pyttsx3 uses the voice of the system, and gTTS a service of Google. All of them say the
same twenty sentences, and three recognisers write down what they understood.

| | |
|---|---|
| Area | [Self-study](../../README.md), speech (TTS and STT) |
| Language and tools | Python 3.12 or newer with NumPy and SciPy; piper-tts 1.8.0, ONNX Runtime 1.32.0 and pyttsx3 2.99 for the other voices; gTTS 2.5.4 outside the container; matplotlib for the SVG files; ruff; unittest |
| Runs in | `python`, with voices and recognisers fetched by `tools/fetch_dataset.py` |

Python has a package for each tool, and the two neighbouring works that this one uses are written in it:
[signal processing](../signal-processing/README.md) gives the resonator, the spectrogram and the WAV files, and
[recognition](../recognition/README.md) gives the listeners and the error rate.

The folder [Voice commands for the troop splitter](../../algorithms-basics/py_implementations/voice_recognition/README.md)
has a plan that names gTTS and pyttsx3. This work runs tools of that kind on their own; it does not implement the plan.

## What it asks

A study that answers which tools speak Portuguese, which of them work without a network, how fast each one is and how
well it is understood.

- check the licence of each tool and of each voice, and fetch them by a script that checks a checksum;
- one script per tool, which says the same Portuguese sentences into WAV files;
- the synthesis time and the real-time factor of each one;
- the quality, by a listening protocol and by transcribing what was said;
- a synthesiser written from scratch, compared with a reference on the same data.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/speech/synthesis test                        # ruff and the 53 tests
./run self-study/speech/synthesis demo                        # six scenes, each checked
./run self-study/speech/synthesis run list                    # the voices, and what is in data/
./run self-study/speech/synthesis run phones "O queijo custa R$ 4,50." --espeak   # the sounds, beside those of eSpeak NG
./run self-study/speech/synthesis run speak samples/sentences.txt --voice piper   # read a text file aloud into build/speech.wav
./run self-study/speech/synthesis run compare                 # check, time and transcribe what the scripts wrote
./run self-study/speech/synthesis run score build/compare.json --worst 3          # its tables again, with the worst sentences
./run self-study/speech/synthesis run score samples/invented.json                 # an invented comparison, without voices
./run self-study/speech/synthesis run spectrogram 5           # the same sentence by each voice, one under the other
./run self-study/speech/synthesis run spectrogram 5 --svg build/five.svg          # the same, as a picture
./run self-study/speech/synthesis run blind                   # prepare a blind listening session in build/blind
./run self-study/speech/synthesis run tally                   # count its points
./run self-study/speech/synthesis shell                       # a shell in the python image, for the scripts below
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--voice` chooses a voice, and `--no-color` (before the
command) or the `NO_COLOR` variable turns the colours off; `python -m synthesis --help` lists the commands. `speak` reads
a text file of this folder, or the standard input with `-` in the shell.

The voices are registered in [`datasets.toml`](../../../datasets.toml) and described, with their licences, in
[the datasets](../../../docs/datasets.md). Fetch them once, from the root, outside the container (134 MB, and 124 MB
more for the recognisers of `compare`):

```sh
uv run tools/fetch_dataset.py piper-cadu-voice piper-cadu-config coqui-pt-voice coqui-pt-tokens
uv run tools/fetch_dataset.py vosk-small-pt whisper-tiny whisper-base
```

After that nothing uses the network, which the containers of `./run` do not have. Without the files, the tests of the
real voices and the last two scenes of the demo are skipped, and say what to fetch.

### One script per tool

Each script says the sentences of [`samples/sentences.txt`](samples/sentences.txt) into `build/voices/<voice>/`, with
one WAV file for each and a `run.json` with the times. Git ignores the folder.

| Tool | Script, from this folder | Offline | Licence of the code | Voice and its licence |
|---|---|---|---|---|
| Bip-Bop, of this work | `python scripts/bip_bop.py` | yes | MIT, as the repository | rules, no recording |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) 1.8.0 | `python scripts/piper_voice.py` | yes | GPL-3.0-or-later | `pt_BR-cadu-medium`, 63 MB, CC0 |
| [Coqui TTS](https://github.com/idiap/coqui-ai-TTS), its model in ONNX | `python scripts/coqui_onnx.py` | yes | MIT (ONNX Runtime); the library of Coqui is MPL-2.0 and does not run here | `tts_models/pt/cv/vits`, 71 MB, BSD-3-Clause; the conversion states none |
| [pyttsx3](https://github.com/nateshmbhat/pyttsx3) 2.99 | `python scripts/pyttsx3_voice.py` | yes | MPL-2.0 | that of the system: eSpeak NG (GPL-3.0) on Linux, SAPI 5 on Windows |
| [gTTS](https://github.com/pndurette/gTTS) 2.5.4 | `uv run scripts/gtts_voice.py --send` | **no** | MIT | that of Google Translate, by a service that is not documented |

- The first four run in the shell of the container and take `--repeat` and `--threads`.
- Piper is alive in the repository above. The earlier one, `rhasspy/piper`, with the MIT licence, is archived. This work
  imports the package and does not distribute it.
- Coqui TTS is alive in the fork of Idiap; the last commit of the original is of August 2024. Only the model runs here,
  converted by somebody else, so its speed is that of the model in ONNX Runtime and not that of the library.
- gTTS **sends every sentence to Google**. Without `--send`, the script shows the sentences and stops. It runs outside
  the container, and `compare` turns the MP3 files that it saves into WAV. gTTS is not affiliated with Google, and the
  service may change or refuse.

The voice of pyttsx3 in the container is the `pt-br` of eSpeak NG 1.52.0, at the 200 words per minute that pyttsx3 sets.
Its call that runs a sentence may return before eSpeak NG ends it, so the engine of this work waits for the end.

The script of gTTS sent the twenty sentences **once**, on 2026-12-03, from Windows. The tests never send anything: they run it
without `--send`, and against a package of their own that refuses to speak.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy`; `piper-tts==1.8.0` for Piper and for the comparison with eSpeak NG, and it brings ONNX Runtime for the model of Coqui; `pyttsx3==2.99` and eSpeak NG for the voice of the system; `soundfile` to read the MP3 files of gTTS; matplotlib for `--svg`; `vosk==0.3.45` and `pywhispercpp==1.5.1` for the recognisers; ruff for the format and lint checks | `python3 -m synthesis demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same; pyttsx3 uses the voices of the system | the same |
| Windows | the same, in PowerShell, or uv; pyttsx3 uses SAPI 5 | `uv run --no-project --with numpy --with scipy python -m synthesis demo` and `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests`; add `--with piper-tts` for the neural voices |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, piper-tts 1.8.0, ONNX Runtime 1.32.0,
pyttsx3 2.99 with eSpeak NG 1.52.0, ruff 0.17.6), with the files in `data/` and without them. On Windows, with Python
3.12.15, NumPy 2.5.5 and SciPy 1.18.1 and none of the other packages, the tests that do not need them passed and 9 were
skipped, and the demo passed with four scenes. The voices with a package were not run outside the container, except gTTS,
and nothing was run on Linux or macOS outside it.

### Example

```text
$ ./run self-study/speech/synthesis run phones "O pato pediu um café." --espeak
u
p 'a t u
p e dj 'i w
ũ
k a f 'é .

ref is eSpeak NG, and hyp the rules of this work
ref: u p a t u p e dj i u ũ k a f é
hyp: u p a t u p e dj i u ũ k a f é

0 of 15 phones differ: 0.0%
```

One line per word, with `'` before the stressed vowel. `dj` is the sound of "dia" in most of Brazil, and `é` the open
vowel of "pé".

## The comparison

The sentences are twenty, invented for this work, with digits, money, a percentage, questions and the sounds that
Portuguese has and other languages do not. They have 163 words after the normalisation.

```sh
./run self-study/speech/synthesis shell
# in the shell:
for s in bip_bop pyttsx3_voice piper_voice coqui_onnx; do python scripts/$s.py --repeat 5; done
python -m synthesis compare
```

`compare` takes every voice that has files. To include gTTS, run its script on the host before it.

### Speed

Real-time factor, the time of synthesis divided by the duration of the sound, over the twenty sentences. Each time is the
median of five rounds, and the time to load the model is apart.

| Voice | 1 thread | 4 threads | Loading the model | Duration of the 20 sentences |
|---|---:|---:|---:|---:|
| Bip-Bop | 0.008 | it uses one | none | 66.0 s |
| pyttsx3, with eSpeak NG | 0.004 | it uses one | 0.02 s | 49.3 s |
| Piper | 0.061 | 0.021 | 0.37 s | 57.9 s |
| Coqui, in ONNX | 0.061 | 0.021 | 0.62 s | 49.9 s |

Measured in the container on a 13th Gen Intel Core i7-13620H with 16 logical processors, under Windows, with little else
running. On one thread, both neural voices speak about 16 times faster than a person would. They are the same kind of
network, and their factors are equal; Coqui speaks faster, so its sentences take less time to make. The time of Piper
includes turning the text into phones, which eSpeak NG does, and Coqui reads the letters.

The time of pyttsx3 is mostly waiting. Each sentence took about 11 ms, and 10 of them are the sleep of its loop. eSpeak NG
ended every sentence between 1.4 and 2.5 ms after the call, in one round.

gTTS is not in the table, because its time is that of the network and of a computer of Google. The twenty requests, one
round of them, took 8.6 s for 85.5 s of sound: 0.32 to 0.65 s each, with the MP3 saved, and without the pause of 1 s that the
script makes between them. That is a factor of 0.100, on one connection and one day.

Every file of the five voices passed the check: at least 40% of it above −45 dB, no clipping, and between 30 and
250 ms for each letter of the sentence. A file of silence does not pass.

### How well they are understood

Word error rate of each recogniser on each voice, at the level `numbers` of the normaliser, with the 95% interval of a
bootstrap over the sentences:

| Voice | `vosk-small` | `whisper-tiny` | `whisper-base` |
|---|---|---|---|
| gTTS, by the network | **11.7%** (5.8 to 18.5) | **22.7%** (14.8 to 31.6) | **9.2%** (2.6 to 17.4) |
| Piper | 20.9% (13.0 to 28.7) | 38.7% (26.1 to 51.6) | 28.2% (15.2 to 43.8) |
| Coqui, in ONNX | 41.7% (32.7 to 50.6) | 69.9% (54.8 to 85.8) | 55.2% (45.3 to 65.6) |
| pyttsx3, with eSpeak NG | 87.7% (80.4 to 94.4) | 101.2% (86.6 to 118.1) | 97.5% (81.0 to 114.3) |
| Bip-Bop | 88.3% (83.7 to 92.9) | 105.5% (87.9 to 126.8) | 96.3% (81.7 to 111.7) |

- The three recognisers put gTTS first, Piper second and Coqui third. gTTS has fewer errors than Piper by 9.2 points for Vosk
  (2.5 to 16.7), 16.0 for `whisper-tiny` (3.7 to 28.0) and 19.0 for `whisper-base` (8.3 to 31.7). `whisper-base` wrote 13 of
  its 20 sentences without an error, and 6 of those of Piper.
- Among the voices that work without a network, Piper is the best understood. It has fewer errors than Coqui by 20.9 points
  for Vosk (14.3 to 28.2), 31.3 for `whisper-tiny` (20.2 to 43.4) and 27.0 for `whisper-base` (14.1 to 39.1).
- **The two formant voices are barely understood by the recognisers.** Vosk got 20 of the 163 words of Bip-Bop and 21 of
  those of eSpeak NG, and no whole sentence of either. The errors of Bip-Bop minus those of eSpeak NG have an interval
  with zero inside for the three: 0.6 points for Vosk (−7.5 to 8.4), 4.3 for `whisper-tiny` (−15.9 to 27.6) and −1.2 for
  `whisper-base` (−17.9 to 16.7).
- That does not make them equal for a person. A recogniser that fails on almost every word does not tell two voices apart, and
  nobody has listened to them here.
- Part of the errors belongs to the recognisers and to the sentences, where a capybara delays a bus and a llama is blue.
  After Piper, Vosk wrote "a mais um na praça" for "a lhama azul na praça". No person read these sentences, so how many
  errors a human voice would have is not known here. On other sentences, read by people, the same recognisers have [23.9%,
  27.3% and 14.8%](../recognition/README.md#errors), and those numbers cannot be subtracted from these.
- `whisper-base`, which was the best on those recordings, loses to Vosk on the four offline voices and not on that of
  Google. The sentences last a few seconds, and Whisper reads windows of 30. Whether this is the reason was not tested.
- The voice of Google is also the slowest: the same sentences last 85.5 s, and 57.9 s with Piper. How much of the difference in
  errors comes from that was not tested.
- Intelligibility is not naturalness. These numbers say nothing about how pleasant a voice is.

### Who reads the numbers

"Cachorro-quente sem salsicha custa R$ 4,50." shows the front ends. Bip-Bop and the model of Coqui receive "quatro reais e
cinquenta centavos" from the normaliser of [recognition](../recognition/README.md). Piper receives the sentence as it is,
and eSpeak NG reads "real quatro vírgula cinquenta". The three recognisers wrote "custa real" after hearing Piper: they
understood the voice, and the voice was wrong. The word error rate counts that against Piper, and it should. gTTS also sends
the sentence as it is, and the service reads it right: the three wrote four reais and fifty centavos, in words or in digits.

pyttsx3 sends the sentence as it is too, to the eSpeak NG of Debian. Its phones for "R$ 4,50" are those of "real dólar
quatro vírgula cinquenta", one word more than in the copy that Piper brings.

### The rules and eSpeak NG

On the twenty sentences, with the numbers spelled out, 14 of 658 phones differ from those of eSpeak NG, **2.1%**: 11
substitutions and 3 deletions. Most of them are the vowels "e" and "o", open or closed, which the spelling does not say.
eSpeak NG is the reference here and not the truth; it has quirks of its own.

```sh
python -m synthesis phones --espeak "$(cat samples/sentences.txt)" | tail -1        # in the shell of the container
```

## The listening protocol

Only people can say if a voice is natural. **Nobody has listened to the voices for this README**, so there is no result to
show. To do it:

1. Write the files with the scripts above, and run `./run self-study/speech/synthesis run blind --sentences 5`. Every
   voice says the same 5 sentences. The files get numbers in a drawn order and the same peak level, and `key.json` says
   who spoke.
2. Somebody else may prepare them. Whoever listens does not open `key.json`.
3. Use headphones and a quiet room. Set the volume once, with the first file, and do not touch it again.
4. Hear each file at most twice, without reading the sentences, and fill in its row of `sheet.csv` with two whole numbers:
   - `understood`: 5, every word at once; 4, every word with attention; 3, one or two words lost; 2, only some words;
     1, nothing;
   - `natural`: 5, a person; 4, almost a person; 3, clearly a machine, and pleasant; 2, a machine, and tiring; 1,
     unbearable.
5. Run `./run self-study/speech/synthesis run tally`, which prints the mean and the standard error of each voice.

With more than one listener, prepare a folder for each one with another `--seed` and `--out`, so that the order changes. The
result of one listener is an opinion, and the sentences become familiar after the first voices: the drawn order
spreads that among them and does not remove it.

## Concepts

- **Front end.** Normalisation, spelling to phones, stress, and the joins between words. Bip-Bop does it by
  rules, in time proportional to the text.
- **Formant synthesis.** A train of pulses at the pitch, or noise, through a cascade of resonators at the formants of
  each phone. One sample costs a fixed number of operations.
- **VITS.** One network from the symbols to the samples: a text encoder, a predictor of durations, an invertible flow and a
  decoder, trained as a conditional variational autoencoder against a discriminator. Piper and the model of Coqui are
  both VITS; Piper reads phones and Coqui reads letters.
- **Intelligibility by a recogniser**, with the bootstrap interval over the sentences, and the **real-time factor**.

The full explanation, with worked examples, is in [Speech synthesis](../../notes/speech-synthesis.md).

### For the next works

- `synthesis.engines.load(name).synthesise(text)` gives samples and their rate, with the same call for every voice;
- `synthesis.batch.read(folder)` gives what a script wrote, and `synthesis.check.inspect(speech, text)` says if it is speech;
- `synthesis.compare.run(names, recognisers)` scores voices with any recogniser that has `name` and `transcribe`.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 53
tests of `tests/` with unittest:

- `test_phones.py`: thirty words written by hand, the voiced "s" between words, the pauses and the numbers;
- `test_formants.py`: the first formant of vowels and the place of the hisses, measured on the samples, the pitch of a
  question, and the same samples for the same text;
- `test_batch.py`: the folder of a script written and read back, MP3 files turned into WAV, the check against silence,
  clipping and wrong lengths, what the model of Coqui receives, the whole file when eSpeak NG is slow, and the real voices
  (skipped without them);
- `test_compare.py`: a voice that whistles and a recogniser that repeats one sentence, with the errors counted by hand,
  the rules against eSpeak NG, with at most 3% of the phones different, and one start of eSpeak NG in a process, whoever
  needs it first (skipped without Piper);
- `test_listening.py`: every voice says every sentence once, the level does not tell the voices apart, and the points go
  back to who earned them;
- `test_cli.py`: the reports against `tests/expected/`, a text file read aloud, the messages for wrong input, the script
  of gTTS without a network, and the demo from start to end.

```sh
./run self-study/speech/synthesis test
```

A failed check prints what its command wrote, and each test says in one sentence what it shows.

## Limitations

- Bip-Bop is hard to understand, as the table shows. Its formants are round values that nobody measured, and its phones do
  not know their neighbours beyond a transition of 40 ms.
- The rules do not know open from closed "e" and "o", the "x" of "táxi", foreign words, abbreviations or dates. They follow a pronunciation of
  Brazil in which "tia" has the sound of "tchau" and a final "s" does not hiss like "ch".
- Numbers are spelled in the masculine, so Bip-Bop and the model of Coqui say "dois galinhas".
- Twenty sentences, with 163 words: the intervals are wide.
- One voice of each tool. Another voice of Piper, or another model of Coqui, would give other numbers.
- The library of Coqui TTS was not run. The time and the quality are those of its model after a conversion, with a front
  end written here.
- The noise that the neural voices draw has a fixed seed, so a run repeats itself. Another seed would change the words that
  the recognisers miss, and this was not measured.
- Nobody has listened to the voices.
- The recognisers draw random numbers, so what they write depends on what they heard before. The same files of Piper and
  Coqui, heard without pyttsx3 before them, gave rates up to 1.9 points away from those of the table. All of the table is
  from one run of `compare`, with the five voices.
- pyttsx3 was measured with eSpeak NG only, at one speed. SAPI 5 and the voices of macOS were not run.
- gTTS ran once. The service has no version and may change its voice, so its numbers are those of 2026-12-03 and may not repeat.
- The speed was measured on one machine, through a container.
- `speak` writes a WAV file and does not play it: a container has no loudspeaker.
- No voice here is cloned from anybody, and nothing records a microphone. No sound made by a voice is in the repository.

## Beyond the assignment

- **A synthesiser from scratch** that works without any model, beside the neural ones.
- **Three recognisers instead of one**, with intervals, so that the order of the voices does not depend on who listens.
- **The front ends compared**: the rules against eSpeak NG, phone by phone, and the case of "R$ 4,50".
- **A command that reads a text file aloud** with any voice that runs offline: `run speak <file> --voice piper`.
- **Spectrograms of the same sentence** one under the other, in the terminal and as SVG.
- **The blind session**: files without names, a sheet and the count.

## References

- KLATT, D. H. Software for a cascade/parallel formant synthesizer. The Journal of the Acoustical Society of America,
  67(3), 971–995, 1980.
- KIM, J.; KONG, J.; SON, J. Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech.
  arXiv, 2021.

Each entry, with its DOI and where it was checked, is in the
[self-study references](../../../docs/references/self-study.md), with the pages of Piper, Coqui TTS, pyttsx3, gTTS and
eSpeak NG.
