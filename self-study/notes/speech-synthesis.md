**English** · [Português](speech-synthesis.pt-BR.md)

# Speech synthesis: from text to sound

A synthesiser receives a text and gives back a sound that says it. This note follows the text through the two halves of
the way, first to a list of sounds and then to samples, in two versions of each half: rules that a person wrote, and a
neural network that learned from recordings. The last section is about how to say that one voice is better than
another.

**Before reading:** [speech signal processing](speech-signal-processing.md), for the spectrogram and the filters;
[speech recognition and its error rate](speech-recognition.md), for the word error rate and its interval.
**In this repository:** [speech synthesis](../speech/synthesis/README.md), with a formant synthesiser written from
scratch, two neural voices and the comparison.

## From text to phones

The letters are not the sounds. "Casa" has a "z", "queijo" has no "u", and "R$ 4,50" has no letters at all for "reais".
The first half of a synthesiser, the **front end**, turns the text into **phones**, the sounds that a speaker tells
apart.

```mermaid
flowchart LR
    A["custa R$ 4,50"] -->|normalise| B["custa quatro reais<br/>e cinquenta centavos"]
    B -->|letters to phones| C["k 'u s t a ..."]
    C -->|back end| D[samples]
```

### How it works

1. **Normalisation** writes in words what is not written in words: numbers, money, percentages, abbreviations.
2. **Letters to phones.** A dictionary has the pronunciation of each word, rules guess it from the spelling, and many
   systems use both. Portuguese spelling is regular enough for rules to go far:
   - digraphs are one sound: "ch", "lh", "nh", "rr", "ss", "qu" before "e";
   - a letter changes with its neighbours: "c" and "g" before "e" and "i", "s" between vowels, "t" and "d" before the
     sound of "i" in most of Brazil;
   - "m" and "n" at the end of a syllable make the vowel nasal.
3. **Stress.** A written accent says where it is. Without one, words that end in "a", "e" or "o", with or without "s",
   in "am" or in "em" are stressed on the last syllable but one, and the others on the last.
4. **Between words.** The end of a word hears the next one: "mais" ends in "s", and "mais alto" has a "z" there.

Some things are not in the spelling. "Sogra" has the open "o" of "avó" and "bolo" the closed one of "avô", and
nothing written says so. Rules guess, and a dictionary knows.

### Worked example

"O queijo", with the rules of the work:

| Letters | Rule | Phones so far |
|---|---|---|
| `o` | a short word without stress: its vowel closes | `u` |
| `qu` | before "e", the "u" is silent | `u`, `k` |
| `ei` | the "i" after a vowel is a glide; the syllable is the last but one | `u`, `k 'e j` |
| `j` | always the sound of "já" | `u`, `k 'e j zh` |
| `o` | at the end and without stress: it closes | `u`, `k 'e j zh u` |

Now "custa R$ 4,50". The normaliser of this repository knows money, and gives "custa quatro reais e cinquenta
centavos". eSpeak NG, the front end inside Piper, reads the symbols one by one and gives the phones of "custa real
quatro vírgula cinquenta". The voice then pronounces the wrong words perfectly: no back end can repair the front end.

### Cost

One pass over the letters, with a bounded look around each one: $O(n)$. A dictionary adds one lookup per word.

### In the code

`synthesis/phones.py`: `word_phones` applies the rules to one word, `transcribe` to a text, and `_linked` joins the
words. Run `./run self-study/speech/synthesis run phones "O queijo custa R$ 4,50."` to see them.

## Sound from formants

The vocal folds give a buzz, and the mouth and the throat shape it. The **source-filter** model keeps the two apart:
the source is a train of pulses at the pitch, or noise where the air passes a narrow place, and the filter is the
vocal tract, whose resonances are the **formants**. Vowels differ by their formants: the first is high when the mouth
is open, and the second is high when the tongue is in front.

### How it works

One formant is a resonator with two poles. With a centre frequency $F$, a bandwidth $B$ and a sampling rate $f_s$:

```math
y_n = A\,x_n + 2 r \cos\theta\; y_{n-1} - r^2\, y_{n-2},
\qquad r = e^{-\pi B / f_s}, \quad \theta = 2\pi F / f_s
```

The constant $`A = 1 - 2 r \cos\theta + r^2`$ makes the gain 1 at 0 Hz. In a **cascade**, each resonator filters the output of
the one before, one for each formant, and the relative loudness of the formants comes out right by itself.

A phone is a **target**: its formants, how much buzz, how much noise and how long. The sound is made in frames of 5 ms,
and the targets are joined by short transitions. The transitions matter as much as the targets. A "p" is a silence
and a tiny burst, and it is recognised by how the formants move into the vowel that follows.

```mermaid
flowchart LR
    P[pulses at the pitch] --> R1[F1] --> R2[F2] --> R3[F3] --> R4[F4] --> S((+))
    N[noise] --> H[one resonator] --> S
    S --> O[samples]
```

### Worked example

The first formant of "a" at 750 Hz, 70 Hz wide, at 22,050 samples per second:

```math
r = e^{-\pi \cdot 70 / 22050} = 0.9901, \quad \theta = 0.2137, \quad
y_n = 0.0451\,x_n + 1.9351\,y_{n-1} - 0.9803\,y_{n-2}
```

A single pulse, $x = 1, 0, 0, \ldots$, comes out as $0.045, 0.087, 0.125, 0.156, 0.179, \ldots$, a wave that swings at
750 Hz and dies slowly. What it does to each frequency:

| Frequency | 0 Hz | 300 Hz | 750 Hz | 1500 Hz | 3000 Hz |
|---|---:|---:|---:|---:|---:|
| Gain | 1.00 | 1.19 | 10.78 | 0.34 | 0.07 |

### Cost

A fixed number of operations for each sample: $O(T)$ for $T$ samples, without any model or data. This is what let
talking machines work on small computers long ago.

### In the code

`synthesis/formants.py`: `TARGETS` has the phones, `_targets` the durations and the pitch, `_tracks` the transitions and
`synthesise` the filters. The resonator is the one of `speech_signal/synth.py`, from the
[signal processing work](../speech/signal-processing/README.md).

## Sound from a network

Rules stop where nobody can write them: why this "a" is shorter than that one, and how a voice breathes. A neural
voice learns that from hours of recordings with their texts. Both neural voices of the work are **VITS** models, in
which one network goes from the symbols to the samples.

### How it works

While it speaks, the model does four things:

1. a **text encoder** reads the symbols, phones or letters, and gives each one a distribution of hidden values;
2. a **duration predictor** says how many frames each symbol lasts, and the symbols are repeated that many times;
3. a **flow**, an invertible network, turns a draw from those distributions into the hidden values of a voice;
4. a **decoder** grows each frame into 256 samples.

```mermaid
flowchart LR
    T[symbols] --> E[text encoder]
    T --> D[durations]
    E --> X[repeat each symbol<br/>for its frames]
    D --> X
    X -->|draw, with noise| F[flow]
    F --> G[decoder]
    G --> W[samples]
```

While it learns, there is one more network, which reads the real recording $x$ and gives the hidden values $z$ that the
decoder needs to say it again. The model is a conditional variational autoencoder: with $c$ for the text, it raises a
lower bound of the probability of the recording,

```math
\log p(x \mid c) \;\ge\; \mathbb{E}_{q(z \mid x)}\big[\log p(x \mid z)\big] - D_{KL}\big(q(z \mid x) \,\Vert\, p(z \mid c)\big)
```

The first term asks the decoder for the recording back. The second one brings what the recording gives close to what the
text alone can give, because the text is all there is when the model speaks. A second network tries to tell real sounds
from made ones, and the decoder learns to fool it, which removes the buzz that an average of many possible sounds would
have. Nobody marks where each phone is in a recording: the training finds the best alignment that never goes back, by
dynamic programming.

Three numbers change the voice without training it again: the amount of noise in the draw, the amount of noise in the
durations, and a factor on all the durations.

### Worked example

Piper says "A capivara atrasou o ônibus das sete." with 58,112 samples at 22,050 Hz. That is 2.64 s, and
$58112 / 256 = 227$ frames, each 11.6 ms long. Suppose two symbols whose durations are 3.4 and 5.1 frames. Rounded up they
take 4 and 6 frames, and the decoder receives 10 columns and gives 2,560 samples, 116 ms. With a length factor of 1.5
they would last 5.1 and 7.65, so 6 and 8 frames: slower speech at the same pitch.

### Cost

The work grows with the number of frames, almost all of it in the decoder, and the encoder looks at every pair of
symbols. All the samples of a sentence come out at once, so a processor can share the work among its cores.

### In the code

`synthesis/engines.py`: `Piper` gives the model the phones of eSpeak NG, and `Coqui` gives it letters, with an empty symbol
between them. A model that reads letters had to learn the spelling of Portuguese too.

## Which voice is better

There is no sample-by-sample error to compute. Two people read the same sentence differently, and both are right. Three
questions have to be asked apart.

### How it works

- **Is it understood?** A recogniser writes what it hears, and the word error rate compares it with the text that was
  given to the voice. The recogniser has errors of its own, so the rate belongs to the pair. Voices can be compared when
  the same recogniser heard them all say the same sentences.
- **Does it sound like a person?** Only people can answer. In a listening test they give each sentence from 1 to 5
  points, and the mean is the **mean opinion score**. The test is worth little if the listener knows who is
  speaking: the files are numbered, played in a drawn order and at the same level, and every voice says the same
  sentences.
- **Is it fast?** The real-time factor is the time of synthesis divided by the duration of the sound.

### Worked example

One listener hears four sentences by two voices. The first gets 4, 5, 4 and 3 points, and the second 3, 4, 3 and 2. The
means are 4 and 3. The standard deviation of each is $\sqrt{2/3} = 0.82$, and the standard error of the mean
$0.82/\sqrt{4} = 0.41$, so the two means look close. But sentence by sentence the difference is always 1: the fourth
sentence was bad in both voices. Comparing pairs, as with two recognisers on the same recordings, removes the sentence
from the comparison. It is still one listener, and another may disagree.

### In the code

`synthesis/compare.py` runs the recognisers, `synthesis/listening.py` prepares a blind session and counts its points.

## Common mistakes

- Taking a low word error rate for a natural voice. A recogniser may understand a robot, and may stumble on a voice
  that people like.
- Comparing the error rate of a voice with the one that the recogniser has on other sentences.
- Testing the front end with clean words only. Money, percentages and abbreviations are where it fails.
- Comparing the speed of one voice with the time of loading the model inside and another without it.
- Judging voices at different levels: the louder one usually sounds better.
- Using a recorded or cloned voice without the permission of its owner. The licence of the code, the licence of the model and
  the licence of the recordings behind it are three different things.

## Check yourself

1. Which rule gives the "z" of "as uvas", and why does "as peras" not have it? (Answer: a final "s" before a voiced
   sound is voiced; "p" is not.)
2. A resonator has $r = 1$. What does it do after one pulse? (Answer: it never stops. The bandwidth is 0.)
3. How many samples does a decoder that makes 256 of them per frame need for one second at 22,050 Hz, and how many
   frames? (Answer: 22,050 samples, about 86 frames.)
4. Run `./run self-study/speech/synthesis run phones "A sogra comeu a torta."`, find the two vowels that people would
   open, and explain why no rule of spelling could.

## References

- TAYLOR, P. Text-to-Speech Synthesis. Cambridge University Press, 2009. The whole way, from the normalisation of the
  text to the signal.
- KLATT, D. H. Software for a cascade/parallel formant synthesizer. The Journal of the Acoustical Society of America,
  67(3), 971–995, 1980. The resonators, the source and the parameters of each sound.
- KLATT, D. H. Review of text-to-speech conversion for English. The Journal of the Acoustical Society of America, 82(3),
  737–793, 1987. The history of the systems by rule.
- ESCUDERO, P. et al. A cross-dialect acoustic description of vowels: Brazilian and European Portuguese. The Journal of the
  Acoustical Society of America, 126(3), 1379–1393, 2009. Measured formants of Portuguese vowels.
- KIM, J.; KONG, J.; SON, J. Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech.
  arXiv, 2021. VITS.
- ITU-T. Recommendation P.800: Methods for subjective determination of transmission quality. 1996. Listening tests.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
