**English** · [Português](README.pt-BR.md)

# Speech signal processing from scratch

The road from a WAV file to the features that speech recognisers use, each stage written with NumPy and
checked against a reference on the same data: reading the file, framing and windowing, the FFT and the
short-time Fourier transform, pre-emphasis and simple filters, the mel filter bank, the log energies and the
DCT that give the MFCCs, and, beyond that, deltas and pitch. The stages are a package, `speech_signal`, that
the next works of the speech track import.

| | |
|---|---|
| Area | [Self-study](../../README.md), speech (TTS and STT) |
| Language and tools | Python 3.12 or newer with NumPy; SciPy for the reference tests; matplotlib for the charts; librosa 1.0.1 as the second reference; ruff; unittest |
| Runs in | `python` |

Python with NumPy keeps every formula visible as array code, and SciPy and librosa, the references the tests
compare with, are in the `python` image.

## What it asks

A study of speech signal processing, written from the formulas and compared with a reference library.

- read WAV files and plot the waveform;
- implement framing, windowing and the short-time Fourier transform, and plot the spectrogram;
- implement pre-emphasis and simple low-pass and high-pass filters;
- implement the mel filter bank, the log energies and the DCT that give the MFCCs;
- compare each stage with a reference library on the same signals and report the differences;
- explain each step with its formula next to its chart;
- use synthetic signals, whose answers are known, and public recordings whose licence was checked, fetched
  by a script that checks a checksum.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/speech/signal-processing test                            # ruff and the 82 tests
./run self-study/speech/signal-processing demo                            # eight scenes, each checked
./run self-study/speech/signal-processing run list                        # the synthetic signals and the recordings
./run self-study/speech/signal-processing run info fsdd:9                 # format, level and waveform
./run self-study/speech/signal-processing run spectrogram synth:slide-whistle   # the spectrogram in ASCII
./run self-study/speech/signal-processing run mfcc synth:robot --deltas   # 13 MFCCs with deltas
./run self-study/speech/signal-processing run pitch synth:robot-question  # the pitch track
./run self-study/speech/signal-processing run filter synth:fridge --kind high --cutoff 200 --taps 201 --out build/fridge.wav
./run self-study/speech/signal-processing run compare                     # each stage against its reference
./run self-study/speech/signal-processing run plot fsdd:0                 # six SVG charts and index.md in build/plots
./run self-study/speech/signal-processing shell                           # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. An input is a WAV file, `synth:<name>` or
`fsdd:<digit>`; `--n-fft` and `--hop` change the frames; `--no-color` (before the command) or the `NO_COLOR`
variable turns the colours off; `python -m speech_signal --help` lists the commands.

The `fsdd:<digit>` inputs are six recordings of the Free Spoken Digit Dataset, registered in
[`datasets.toml`](../../../datasets.toml) and described in [the datasets](../../../docs/datasets.md). Fetch them
once, from the root, outside the container:

```sh
uv run tools/fetch_dataset.py fsdd-digit-0 fsdd-digit-2 fsdd-digit-3 fsdd-digit-5 fsdd-digit-7 fsdd-digit-9
```

The tests use only synthetic signals; the demo plays the recordings when they are in `data/` and says how
to fetch them when they are not.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer; `pip install numpy scipy`, and `matplotlib` for `plot`; ruff for the format and lint checks | `python3 -m speech_signal demo`, `python3 -m speech_signal info fsdd:9`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or uv | `uv run --no-project --with numpy --with scipy python -m speech_signal demo` and `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests` |

The whole test ran in the container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, librosa
1.0.1, ruff 0.17.6), with the recordings in `data/` and without them, and skipped no test. On Windows, with Python 3.12.15, NumPy 2.5.5 and
SciPy 1.18.1 and no matplotlib, the 82 tests ran with two skipped (the charts and librosa), the outputs of
`tests/expected/` came out the same, and the demo passed with its chart scene skipped. Nothing was run on
Linux or macOS outside the container.

### Example

```text
$ ./run self-study/speech/signal-processing run spectrogram fsdd:9 --n-fft 256 --hop 64
fsdd-digit-9: spectrogram, n_fft 256, hop 64, hann window
  67 frames of 256 samples (32 ms), 129 bins of 31.25 Hz
  strongest peaks over the whole signal: k = 15 (468.75 Hz), k = 50 (1562.5 Hz), k = 20 (625 Hz)

  4000 | .:--=-:-=+-==++++-==-==--:--------::--:.. ..                 ::
       | .:---=+=+***##########**#******+**+++==----...  ..           :-
       |  ::----==+**##########*******+***#***+++++=:::.......        :-
       |  ..:-:--==+************++++++++******++===-:..::..  .. .     :-
       |.:-======+=+*************+++++++*++**+*+++=--::::....         :-
       |..--=++=++==++++++====+*++==++******+**+==-------::......:.   .:
       | .:---======+++=+++++==-=====+++**++====---::--::::... ....   ..
  2000 |.-==++++**##%%##########%%######%%##*+++==----:-:-:.::..::.:..::
       |.--=++==++##%%%%%%#############%##**++=-----===--:.:.:..::.  .:-
       |.:=+++*++*@@@@@@@@@@@@@@@@@@@%%##***++====-====--==---::--:...:=
       |..:-==++=+#%%%@@@@@@@@%%%%####**++=======--::.::::::.:.::..:..:-
       |.:-=====+=**#####%%%########****++==--==------::::--:...:. ...::
       |.:--=====+###%%%%%%%%%%%%%%%###**+***++======------:::...:....::
       | :+******#@@@@@@@@@@@@%%%%%%#####%%%%%%#**##*+=+==++==-:------:-
       |-+*###%%%%@@@@@@@%%%%%%%%%@@@@@@@@@@@@@%#%%%%#**#####*****++====
     0 |+#%%%%###%%#%%%##%####################################++++==-::-
    Hz  0 s                                                     0.54 s
        shades from ' ' (60 dB below the loudest) to '@' (the loudest)
```

The word "nine" from the dataset: the loudest bands (`@`) lie on its vowel, in the first two thirds, and
the energy fades as the word closes. The synthetic signals belong to an invented household:
Dona Zuleica's kettle whistling at 2000 Hz, Uncle Juca's slide whistle sweeping from 300 to 3000 Hz,
Geladão, the old fridge, humming at 60 Hz under a radio, and Bip-Bop, the kitchen robot, saying "aah" at
120 Hz, then asking "aah?" with its pitch rising.

## Concepts

- **WAV files.** A RIFF container of chunks; the `fmt ` chunk gives the encoding, and the `data` chunk the
  interleaved samples, scaled here to $[-1, 1)$: a 16-bit sample $s$ becomes $s / 32768$.
- **The FFT.** $`X[k] = \sum_n x[n]\, e^{-2\pi i k n / N}`$; for a power of two, the radix-2 Cooley-Tukey
  algorithm in $O(N \log N)$; for any other length, Bluestein's algorithm, which turns the DFT into a
  convolution done with power-of-two FFTs.
- **The STFT.** Frames of $N$ samples every $H$ samples, each multiplied by a periodic Hann window and
  transformed; the spectrogram is $|X[k, t]|^2$, shown in dB. Weighted overlap-add inverts it exactly.
- **Pre-emphasis and filters.** $`y[n] = x[n] - 0.97\,x[n-1]`$; first-order RC low-pass and high-pass filters;
  windowed-sinc FIR filters; the response $H(e^{i\omega}) = B(e^{i\omega}) / A(e^{i\omega})$.
- **The mel filter bank.** Triangles with edges evenly spaced on the Slaney or the HTK mel scale, each
  divided by half its base on request.
- **MFCCs.** The orthonormal DCT-II of the log mel energies, $c_k = s_k \sum_m L_m \cos\frac{\pi k (2m+1)}{2M}$,
  and their deltas by least squares.
- **Pitch.** The first high peak of the autocorrelation between the lags of 400 and 60 Hz, refined by a
  parabola.

The full explanation, with the formulas in LaTeX, worked examples and the pipeline in Mermaid, is in
[Speech signal processing](../../notes/speech-signal-processing.md).

### For the next works

`speech_signal.features.mfcc(signal, rate, n_mfcc=13, n_fft=512, hop=128, n_mels=40)` returns the
coefficients, one column per frame; `features.extract` returns every stage (STFT, power, mel energies, log
mel energies, MFCCs); `features.delta` gives the deltas; `wav.read` reads a file and `inputs.load` reads
any input. `python -m speech_signal mfcc <input> --csv <file>` writes the coefficients for a program in
another language.

[Offline speech recognition](../recognition/README.md) reads its recordings with `wav` and plays the kettle of
`synth` to its recognisers. [Keyword spotting](../keyword-spotting/README.md) gives the MFCCs of `features` to a small
network.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`,
and the 82 tests of `tests/` with unittest, each named after what it shows:

- `test_wav.py`: files of 8, 16, 24 and 32 bits written by the standard library's `wave` module, float and
  24-bit files of SciPy, stereo, chunks before `fmt ` with odd sizes, the extensible format, files that are
  not WAV, and the writer read back by `wave` and SciPy;
- `test_fourier.py`: the FFT against NumPy for lengths that are and are not powers of two, Bluestein against
  the definition, a sine on whole cycles lighting one bin, Parseval, linearity, the shift theorem and the
  inverses;
- `test_spectral.py`: the windows, the overlap-add property of the Hann window, framing, sines at random
  whole bins peaking at their bin in every frame, and the inverse STFT for each window and hop;
- `test_filters.py`: the difference equation against `scipy.signal.lfilter`, pre-emphasis and its inverse,
  the gains of the RC filters at closed values, the FIR filters against `firwin`, and responses against
  `freqz`;
- `test_mel.py`: the mel scales at closed values, their inverses, triangles that add up to 1, the Slaney
  normalisation;
- `test_features.py`: the DCT against `scipy.fft.dct`, MFCCs as the composition of the stages, a louder
  signal changing only $c_0$, and deltas against `savgol_filter`;
- `test_pitch.py`: sines from 70 to 390 Hz within 0.5%, a vowel not taken for its octave, noise and silence
  unvoiced;
- `test_reference.py`: every row of the comparison table on three signals and two frame sizes, and the
  librosa rows when librosa is installed (skipped otherwise);
- `test_cli.py`: the reports against `tests/expected/`, the WAV, CSV and SVG files written, the messages
  for wrong input, and the demo from start to end.

```sh
./run self-study/speech/signal-processing test
```

### The differences from librosa

`./run self-study/speech/signal-processing run compare` on Bip-Bop's "aah", with $N = 512$, $H = 128$ and 40
mel bands, against librosa 1.0.1 with the same parameters:

| Stage | librosa | Largest difference | Largest value |
|---|---|---|---|
| STFT | `librosa.stft` | $9.6 \times 10^{-15}$ | 19.7 |
| power spectrogram | the squared magnitude of `librosa.stft` | $2.8 \times 10^{-13}$ | 389 |
| Slaney and HTK mel scales | `librosa.hz_to_mel` | 0 | 45.2 and 2840 |
| mel filter bank, Slaney | `librosa.filters.mel` | $6.7 \times 10^{-10}$ | 0.0132 |
| mel filter bank, HTK, no normalisation | `librosa.filters.mel(htk=True, norm=None)` | $3.0 \times 10^{-8}$ | 0.995 |
| mel energies | `librosa.feature.melspectrogram` | $1.2 \times 10^{-7}$ | 5.84 |
| log mel energies (dB) | `librosa.power_to_db` | $2.6 \times 10^{-7}$ | 72.3 |
| MFCCs | `librosa.feature.mfcc` | $2.4 \times 10^{-7}$ | 201 |
| autocorrelation | `librosa.autocorrelate` | $3.6 \times 10^{-15}$ | 16 |

The STFT agrees to the last digits of a double. From the mel filter bank on, the differences are those of
single precision: librosa builds its filter bank as `float32` by default, and this package as `float64`. The
recordings give the same picture: the largest MFCC difference is $2.5 \times 10^{-7}$ on `fsdd:0` and
$3.3 \times 10^{-7}$ on `fsdd:9`.

## Limitations

- From the mel filter bank on, the agreement with librosa is about $10^{-7}$, the precision of the `float32`
  filter bank of librosa, not that of a double. Natively, without librosa, its ten rows are not printed and
  their test is skipped.
- Only PCM and IEEE float WAV files are read: no A-law, µ-law or compressed formats, and no resampling, so
  each signal stays at its own rate.
- `lfilter` runs its recursive part sample by sample in Python, which is slow for long signals with recursive
  filters; FIR filters are convolutions and stay fast.
- The pitch tracker has octave errors on real speech: on the recording of "zero" a few frames read 255 Hz
  where the speaker is near 110 Hz. It knows nothing of voicing beyond one threshold.
- There is no live microphone: the containers have no audio device, and the charts are files, not a window.
- Six recordings of one dataset, all in English and at 8 kHz: enough to run each stage on real speech, not
  to say anything about speakers or words.

## Beyond the assignment

- **Bluestein's algorithm**, so any frame length gets an $O(N \log N)$ transform:
  `./run ... run spectrogram synth:robot --n-fft 400 --hop 160`.
- **Delta and delta-delta features**, checked against the Savitzky-Golay derivative of SciPy:
  `./run ... run mfcc synth:robot --deltas`.
- **Pitch estimation by autocorrelation**, with a pitch track in the terminal:
  `./run ... run pitch synth:robot-question`.
- **A spectrogram in the terminal**, in ASCII shades, for any input: `./run ... run spectrogram fsdd:9`.
- **A page of formulas beside the charts**, `build/plots/index.md`, with the LaTeX of each stage next to its
  SVG chart: `./run ... run plot fsdd:0`.
- **A source-filter vowel**, pulses through formant resonators, used to test pitch and MFCCs on a sound
  whose answers are known.
- **A scripted demo**, eight scenes each checked: `./run self-study/speech/signal-processing demo`.

## References

- RABINER, L. R.; SCHAFER, R. W. Theory and Applications of Digital Speech Processing. Pearson, 2011.
- OPPENHEIM, A. V.; SCHAFER, R. W. Discrete-Time Signal Processing. 3. ed. Pearson, 2010.
- GOLD, B.; MORGAN, N.; ELLIS, D. Speech and Audio Signal Processing. 2. ed. Wiley, 2011.
- DAVIS, S.; MERMELSTEIN, P. Comparison of parametric representations for monosyllabic word recognition in
  continuously spoken sentences. IEEE Transactions on Acoustics, Speech, and Signal Processing, 28(4),
  357–366, 1980.
- COOLEY, J. W.; TUKEY, J. W. An algorithm for the machine calculation of complex Fourier series.
  Mathematics of Computation, 19(90), 297–301, 1965.
- BLUESTEIN, L. A linear filtering approach to the computation of discrete Fourier transform. IEEE
  Transactions on Audio and Electroacoustics, 18(4), 451–455, 1970.
- GRIFFIN, D.; LIM, J. Signal estimation from modified short-time Fourier transform. IEEE Transactions on
  Acoustics, Speech, and Signal Processing, 32(2), 236–243, 1984.
- RABINER, L. On the use of autocorrelation analysis for pitch detection. IEEE Transactions on Acoustics,
  Speech, and Signal Processing, 25(1), 24–33, 1977.
- STEVENS, S. S.; VOLKMANN, J.; NEWMAN, E. B. A scale for the measurement of the psychological magnitude
  pitch. The Journal of the Acoustical Society of America, 8(3), 185–190, 1937.
- McFEE, B. et al. librosa: Audio and Music Signal Analysis in Python. Proceedings of the Python in
  Science Conference, 18–24, 2015.
- SciPy 1.18, `scipy.signal` and `scipy.fft`; librosa 1.0.1 documentation.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
