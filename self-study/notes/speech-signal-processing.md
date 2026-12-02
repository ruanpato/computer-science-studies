**English** · [Português](speech-signal-processing.pt-BR.md)

# Speech signal processing

A microphone gives a long list of numbers, thousands per second. A speech recogniser cannot use them as they
are: the same word said twice gives two lists that share almost no number. What does stay the same is how
the energy is spread over frequencies, frame by frame, as the vocal tract changes shape. This note follows
the road from the samples of a WAV file to that description, the mel-frequency cepstral coefficients
(MFCCs), and adds the two companions most systems use with them, deltas and pitch.

**Before reading:** complex numbers in the form $e^{i\theta} = \cos\theta + i\sin\theta$, sums and
logarithms; a sine wave $A\sin(2\pi f t)$ and what its frequency is.
**In this repository:** [speech signal processing from scratch](../speech/signal-processing/README.md), whose
package `speech_signal` has one module per section below.

```mermaid
flowchart LR
    A[WAV file] --> B[samples x n]
    B --> C[pre-emphasis]
    C --> D[frames and window]
    D --> E[FFT]
    E --> F["power |X|^2"]
    F --> G[mel filter bank]
    G --> H[log]
    H --> I[DCT]
    I --> J[MFCCs]
    J --> K[deltas]
    D --> L[autocorrelation]
    L --> M[pitch]
```

## Samples and WAV files

Sound is pressure that changes in time. Sampling measures it every $1/f_s$ seconds, where $f_s$ is the
**sample rate**: $x[n] = x(n / f_s)$. A rate of $f_s$ can represent frequencies up to $f_s / 2$, the
**Nyquist frequency**; telephone speech uses 8000 Hz (up to 4 kHz), wide-band speech 16000 Hz (up to 8 kHz).
Each sample is stored as an integer of a few bits: 16 bits give the values $-32768$ to $32767$, which are
read as $s / 32768$, in $[-1, 1)$.

### How it works

A WAV file is a RIFF container: the bytes `RIFF`, a 4-byte size and `WAVE`, then **chunks**. Each chunk is a
4-byte name, a 4-byte little-endian size and a body padded to an even length. The reader walks the chunks,
skips the ones it does not know, and needs two:

- `fmt `: the format tag (1 for integer PCM, 3 for IEEE float), the number of channels, the sample rate, the
  bytes per frame and the bits per sample;
- `data`: the samples, interleaved by channel, $L_0 R_0 L_1 R_1 \ldots$

### Worked example

The package writes two samples, $0.5$ and $-0.25$, at 16000 Hz. The 48 bytes, in hexadecimal:

```text
52 49 46 46  28 00 00 00  57 41 56 45                       "RIFF", 40 bytes follow, "WAVE"
66 6d 74 20  10 00 00 00                                    "fmt ", 16 bytes of body
01 00  01 00  80 3e 00 00  00 7d 00 00  02 00  10 00        PCM, 1 channel, 16000 Hz, 32000 bytes/s, 2 bytes/frame, 16 bits
64 61 74 61  04 00 00 00                                    "data", 4 bytes of samples
00 40  00 e0                                                0x4000 = 16384, 0xe000 = -8192
```

$16384 / 32768 = 0.5$ and $-8192 / 32768 = -0.25$. `3e80` is 16000 read little-endian.

### In the code

`speech_signal/wav.py`: `parse` walks the chunks, `_decode` turns 8-bit (unsigned, centred on 128), 16-, 24-
and 32-bit integers and 32- or 64-bit floats into one array, and `encode` writes 16-bit PCM.

## The discrete Fourier transform and the FFT

The **discrete Fourier transform** (DFT) of $N$ samples measures how much of each frequency $k f_s / N$ they
hold:

```math
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-2\pi i k n / N}, \qquad k = 0, 1, \ldots, N - 1.
```

$|X[k]|$ is the amplitude in **bin** $k$ and $\arg X[k]$ its phase. For a real signal
$X[N - k] = \overline{X[k]}$, so the bins $0$ to $N/2$ say everything.

### Worked example

$x = (1, 0, -1, 0)$, one cycle of a cosine in four samples. With $e^{-2\pi i k n / 4} = (-i)^{kn}$:

$$
X[k] = 1 \cdot 1 + (-1)\cdot(-i)^{2k} = 1 - (-1)^k = (0, 2, 0, 2).
$$

The energy is in bin 1, one cycle per frame, and in its mirror, bin 3.

### How it works: radix-2 Cooley-Tukey

Computed from the definition, the DFT costs $N^2$ products. When $N$ is a power of two, split the sum into
even and odd $n$:

```math
X[k] = \underbrace{\sum_{m} x[2m]\, e^{-2\pi i k m / (N/2)}}_{E[k]}
     + e^{-2\pi i k / N} \underbrace{\sum_{m} x[2m+1]\, e^{-2\pi i k m / (N/2)}}_{O[k]}.
```

$E$ and $O$ are DFTs of half the size, and since they repeat every $N/2$,
$X[k + N/2] = E[k] - e^{-2\pi i k / N} O[k]$. This **butterfly** builds two outputs from two inputs. The
iterative version puts the input in bit-reversed order and joins blocks of size 1, 2, 4, ... up to $N$.

```math
T(N) = 2\,T(N/2) + \Theta(N) \;\Rightarrow\; T(N) = \Theta(N \log N).
```

### Bluestein's algorithm for any other length

Frames of 400 samples (25 ms at 16 kHz) are common in speech, and 400 is not a power of two. Bluestein
rewrites $kn = \tfrac12\big(k^2 + n^2 - (k - n)^2\big)$, so that with $c[m] = e^{-\pi i m^2 / N}$

```math
X[k] = c[k] \sum_{n} \big(x[n]\, c[n]\big)\, \overline{c[k - n]},
```

a convolution, which power-of-two FFTs of size $M \ge 2N - 1$ compute in $O(N \log N)$.

### In the code

`speech_signal/fourier.py`: `fft` chooses radix 2, the definition (`dft`, for $N \le 64$) or `bluestein`;
`rfft` keeps bins $0$ to $N/2$; `ifft` is the conjugate of the forward transform of the conjugate, divided by
$N$.

## Windows and the short-time Fourier transform

Speech changes every few tens of milliseconds, so it is analysed in **frames**: $N$ samples taken every $H$
samples (the **hop**). Cutting a frame out with sharp edges adds energy at every frequency (**leakage**);
multiplying it by a **window** that falls to zero at the edges reduces that. The periodic Hann window is

$$
w[n] = \tfrac12 - \tfrac12 \cos\frac{2\pi n}{N}, \qquad n = 0, \ldots, N - 1.
$$

The **short-time Fourier transform** of frame $t$ is

```math
X[k, t] = \sum_{n=0}^{N-1} w[n]\, x[tH + n]\, e^{-2\pi i k n / N},
```

and the **spectrogram** is $|X[k, t]|^2$, drawn in decibels, $10 \log_{10} |X|^2$, with time across and
frequency up. With `center=True` the signal is padded with $N/2$ zeros at each end, so that frame $t$ is
centred on sample $tH$.

### Worked example

Dona Zuleica's kettle whistles at 2000 Hz, sampled at 16000 Hz, in frames of $N = 512$. A bin is
$16000 / 512 = 31.25$ Hz wide, and $2000 / 31.25 = 64$: every frame peaks at bin 64. A frame lasts
$512 / 16000 = 32$ ms; with $H = 128$ there are $16000 / 128 + 1 = 126$ frames in one second. A longer frame
gives narrower bins and blurs time: frequency and time resolution trade against each other.

The Hann window of $N = 8$ is $(0, 0.146, 0.5, 0.854, 1, 0.854, 0.5, 0.146)$. Four copies shifted by
$N/4 = 2$ add up to $2$ at every sample: the **constant overlap-add** property.

### The inverse

Each frame is transformed back, multiplied by the window again and added in place; the sum is divided by
the sum of the squared windows,

```math
y[n] = \frac{\sum_t w[n - tH]\, x_t[n - tH]}{\sum_t w^2[n - tH]},
```

which gives the signal back exactly when the STFT was not changed, and the closest signal in least squares
when it was (Griffin and Lim).

### In the code

`speech_signal/spectral.py`: `window`, `frame` (a strided view, no copy), `stft`, `istft` and
`power_to_db`, which clips the values more than `top_db` (80 dB) below the largest.

## Pre-emphasis and simple filters

A linear filter computes each output from the inputs and the outputs before it:

```math
a_0\, y[n] = \sum_{k} b_k\, x[n - k] - \sum_{k \ge 1} a_k\, y[n - k], \qquad
H(e^{i\omega}) = \frac{\sum_k b_k e^{-i\omega k}}{\sum_k a_k e^{-i\omega k}},
```

where $\omega = 2\pi f / f_s$ runs from 0 to $\pi$ (the Nyquist frequency) and $|H|$ is the gain.

- **Pre-emphasis**, $`y[n] = x[n] - 0.97\,x[n-1]`$, has $`|H| = |1 - 0.97\,e^{-i\omega}|`$: $0.03$ ($-30.5$ dB) at
  0 Hz and $1.97$ ($+5.9$ dB) at the Nyquist frequency. Voiced speech loses about 6 dB per octave; this gives
  it back before the analysis.
- **RC low-pass**, $`y[n] = y[n-1] + \alpha\,(x[n] - y[n-1])`$ with $\alpha = \Delta t / (RC + \Delta t)$ and
  $RC = 1 / (2\pi f_c)$. At $f_c = 1000$ Hz and $f_s = 16000$ Hz, $\alpha = 0.282$; the gain at 1000 Hz is
  $-3.76$ dB, near the $-3$ dB of the analogue circuit. The **RC high-pass** is
  $`y[n] = \beta\,(y[n-1] + x[n] - x[n-1])`$, $\beta = RC / (RC + \Delta t)$.
- **Windowed sinc.** The ideal low-pass filter has the infinite impulse response
  $`h[m] = 2f\,\mathrm{sinc}(2fm)`$, $f = f_c / f_s$. Cut it to $L$ taps around $m = 0$, multiply by a
  window and scale it to gain 1 at 0 Hz; the high-pass is $`\mathrm{sinc}(m) - 2f\,\mathrm{sinc}(2fm)`$,
  scaled to gain 1 at the Nyquist frequency. More taps give a steeper edge.

### Worked example

Geladão, the old fridge, hums at 60 Hz under a radio at 440 Hz. A windowed-sinc high-pass at 200 Hz with
201 taps lowers the hum by 65 dB in the demo and changes the radio by 0.02 dB.

### In the code

`speech_signal/filters.py`: `lfilter` (a convolution for the $b$ part, then the recursive $a$ part sample by sample),
`pre_emphasis` and `de_emphasis`, `one_pole_low_pass` and `one_pole_high_pass`, `fir`, and
`frequency_response`, which evaluates $B / A$ as two zero-padded DFTs.

## The mel scale and the filter bank

Hearing resolves low frequencies finely and high ones coarsely: 100 Hz and 200 Hz sound far apart, 7000 Hz
and 7100 Hz almost the same. The **mel scale** spaces frequencies as they are heard. Two forms are in use:

```math
m_\text{HTK}(f) = 2595 \log_{10}\!\left(1 + \frac{f}{700}\right), \qquad
m_\text{Slaney}(f) = \begin{cases} 3f / 200 & f < 1000 \\ 15 + 27\,\dfrac{\ln(f / 1000)}{\ln 6.4} & f \ge 1000. \end{cases}
```

The **filter bank** has $M$ triangular filters with $M + 2$ edges $f_0 < f_1 < \cdots < f_{M+1}$ evenly
spaced in mels. Filter $m$ rises from 0 at $f_{m-1}$ to 1 at $f_m$ and falls back to 0 at $f_{m+1}$; with the
Slaney normalisation it is divided by $(f_{m+1} - f_{m-1}) / 2$, so that every filter has area 1 and the wide
filters at high frequencies do not collect more energy. The mel energies are
$`E_m[t] = \sum_k H_m[k]\, |X[k, t]|^2`$.

### Worked example

40 filters from 0 to 8000 Hz on the Slaney scale. $m(8000) = 15 + 27 \ln 8 / \ln 6.4 = 45.25$ mels, so the
42 edges are $45.25 / 41 = 1.10$ mels apart. Below 1000 Hz a mel is $200/3$ Hz, so the first edges are 0,
73.6, 147.1 and 220.7 Hz, 73.6 Hz apart; the last three are 6873.7, 7415.5 and 8000 Hz, 540 to 585 Hz apart.
The first filter is scaled by $2 / 147.1 = 0.0136$ and the last by $2 / 1126.3 = 0.0018$. Without the
normalisation, the triangles add up to exactly 1 at every bin between $f_1$ and $f_M$.

### In the code

`speech_signal/mel.py`: `hz_to_mel`, `mel_to_hz`, `mel_frequencies` and `mel_filter_bank`, one row per filter.

## MFCCs: the log and the cosine transform

The log of the mel energies, $L_m = 10 \log_{10} E_m$, turns a gain into an offset: a voice twice as loud
adds 6 dB to every band. Neighbouring bands are strongly correlated, so the last step is the orthonormal
**DCT-II**, which describes the shape of the log spectrum with a few numbers:

```math
c_k = s_k \sum_{m=0}^{M-1} L_m \cos\frac{\pi k (2m + 1)}{2M}, \qquad s_0 = \sqrt{1/M},\; s_k = \sqrt{2/M}.
```

$`c_0 = \sqrt{M}\,\overline{L}`$ is the overall level; $c_1$ is the tilt from low to high bands; higher
coefficients describe finer ripples, such as the formants. Keeping 13 of 40 keeps the envelope and drops
the fine detail of the harmonics. The rows of the orthonormal DCT are orthonormal, so its transpose takes the
40 coefficients back to the 40 log energies.

### Worked example

Bip-Bop says "aah" twice, the second time 4 times louder. Every log energy rises by $20 \log_{10} 4 = 12.04$
dB, a constant, and a constant only reaches $c_0$: $c_0$ rises by $12.04 \sqrt{40} = 76.16$ and $`c_1, \ldots,
c_{12}`$ do not change. This is why many systems drop $c_0$ or normalise it.

### In the code

`speech_signal/features.py`: `dct_matrix`, `dct`, `extract` (every stage, in a `Features` record) and `mfcc`.

## Deltas

How the coefficients change carries information too, such as the movement between two vowels. The delta of
frame $t$ is the least-squares slope over $2N + 1$ frames,

```math
d_t = \frac{\sum_{n=1}^{N} n\,(c_{t+n} - c_{t-n})}{2 \sum_{n=1}^{N} n^2},
```

with the first and last frames repeated beyond the ends. With $N = 2$ the denominator is $2(1 + 4) = 10$.
For a line $`c_t = 2.5\,t`$: $d_t = \big(1 \cdot 5 + 2 \cdot 10\big) / 10 = 2.5$, the slope. The deltas of the
deltas are the **delta-deltas**, the acceleration. `features.delta` computes them; the slope is the first
derivative of a Savitzky-Golay filter of degree 1, which the tests use as the reference.

## Pitch by autocorrelation

A voiced sound repeats every $T_0 = 1 / f_0$ seconds. The **autocorrelation**

```math
r[\tau] = \sum_n x[n]\, x[n + \tau]
```

is largest at $\tau = 0$ and has peaks again at $\tau = T_0 f_s$ and its multiples. The estimator looks for
the first peak, between the lags of 400 Hz and 60 Hz, that reaches 90% of the highest one, refines it with a
parabola through its two neighbours, and calls the frame **voiced** when $r[\tau^\ast] / r[0] \ge 0.45$. The
autocorrelation itself is the inverse DFT of $|X|^2$, with the frame padded to twice its length so that the
circular correlation of the DFT equals the linear one.

### Worked example

A sine at 200 Hz, sampled at 16000 Hz, repeats every 80 samples: $r$ peaks at $\tau = 80$ and
$f_0 = 16000 / 80 = 200$ Hz. Bip-Bop at 120 Hz repeats every $133.3$ samples; the highest sample is at 133
and the parabola moves it to 133.3. The peak at $2 \times 133.3$ is almost as high: taking the highest peak
instead of the first would report 60 Hz, an **octave error**.

## Common mistakes

- **Taking bin $k$ for $k$ Hz.** Bin $k$ is $k f_s / N$ Hz: bin 64 of 512 at 16 kHz is 2000 Hz.
- **A symmetric window in the STFT.** The symmetric Hann window ($N - 1$ in the denominator) does not add up
  to a constant when shifted by $N/4$, so a plain overlap-add of the frames ripples; the periodic window is
  the one for analysis, the symmetric one for designing filters.
- **Mixing the two mel scales.** The Slaney and HTK scales give different filter banks; two programs agree
  only when they use the same scale, the same normalisation and the same $f_\text{min}$ and $f_\text{max}$.
- **The log of zero.** Silence has zero energy; `power_to_db` takes $\max(10^{-10}, E)$ and clips at 80 dB
  below the peak.
- **An even FIR high-pass.** With an even number of taps the response is zero at the Nyquist frequency, so a
  high-pass needs an odd number.

## Check yourself

1. At 8000 Hz with frames of 256 samples, how wide is a bin, and which bin holds 1000 Hz?
2. Why does pre-emphasis come before the window and the FFT, not after the mel filter bank?
3. Show that a constant added to all $L_m$ changes only $c_0$. What happens to $c_0$ when the signal is
   halved?
4. Run `./run self-study/speech/signal-processing run pitch synth:robot-question` and read when the pitch
   crosses 150 Hz; compare it with $`110 + 70\,t / 1.2`$.
5. Run `./run self-study/speech/signal-processing run spectrogram synth:slide-whistle --window rectangular`
   and then with `--window hann`: where does the leakage go? Why does the kettle at 2000 Hz, run the same
   way, leak almost nothing?

## References

- RABINER, L. R.; SCHAFER, R. W. Theory and Applications of Digital Speech Processing. Pearson, 2011. The
  whole road of this note, from sampling to cepstra and pitch, written for speech.
- OPPENHEIM, A. V.; SCHAFER, R. W. Discrete-Time Signal Processing. 3. ed. Pearson, 2010. The DFT, the FFT,
  windows and the design of FIR filters by windowing.
- GOLD, B.; MORGAN, N.; ELLIS, D. Speech and Audio Signal Processing. 2. ed. Wiley, 2011. Hearing, the mel
  scale and the features of recognisers.
- COOLEY, J. W.; TUKEY, J. W. An algorithm for the machine calculation of complex Fourier series.
  Mathematics of Computation, 19(90), 297–301, 1965. The radix-2 FFT.
- BLUESTEIN, L. A linear filtering approach to the computation of discrete Fourier transform. IEEE
  Transactions on Audio and Electroacoustics, 18(4), 451–455, 1970. The DFT of any length as a convolution.
- GRIFFIN, D.; LIM, J. Signal estimation from modified short-time Fourier transform. IEEE Transactions on
  Acoustics, Speech, and Signal Processing, 32(2), 236–243, 1984. The inverse STFT by weighted overlap-add.
- STEVENS, S. S.; VOLKMANN, J.; NEWMAN, E. B. A scale for the measurement of the psychological magnitude
  pitch. The Journal of the Acoustical Society of America, 8(3), 185–190, 1937. The experiments behind the
  mel scale.
- DAVIS, S.; MERMELSTEIN, P. Comparison of parametric representations for monosyllabic word recognition in
  continuously spoken sentences. IEEE Transactions on Acoustics, Speech, and Signal Processing, 28(4),
  357–366, 1980. MFCCs, compared with other features for recognition.
- RABINER, L. On the use of autocorrelation analysis for pitch detection. IEEE Transactions on Acoustics,
  Speech, and Signal Processing, 25(1), 24–33, 1977. Pitch by autocorrelation and its errors.
- McFEE, B. et al. librosa: Audio and Music Signal Analysis in Python. Proceedings of the Python in Science
  Conference, 18–24, 2015. The library whose conventions the comparison follows.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
