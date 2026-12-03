**English** · [Português](speech-recognition.pt-BR.md)

# Speech recognition and its error rate

A recogniser receives a recording and gives back the words. This note explains the two kinds of recogniser that
the repository runs, one that searches for the most probable words and one that writes them one after another,
and then the harder half of the subject: how to say, in numbers, which of them made fewer mistakes, and how much
those numbers are worth.

**Before reading:** [speech signal processing](speech-signal-processing.md), for the mel energies and the MFCCs;
[hidden Markov models](hidden-markov-models.md), for states and Viterbi;
[n-gram language models](ngram-language-models.md), for the probability of a sentence.
**In this repository:** [offline speech recognition](../speech/recognition/README.md), which compares Vosk and
Whisper in Portuguese with its own word error rate.

## Searching for the words

Call $X$ the sequence of feature vectors of a recording, one every 10 ms or so, and $W$ a sequence of words. The
words wanted are the most probable ones given the sound. By Bayes' rule, and because $P(X)$ is the same for all
of them:

```math
\hat{W} = \arg\max_W P(W \mid X) = \arg\max_W \; P(X \mid W)\, P(W)
```

Two models share the work:

- the **acoustic model** gives $P(X \mid W)$: how well the sounds of $W$ explain the recording;
- the **language model** gives $P(W)$: how probable that sentence is, before hearing anything.

### How it works

Nobody has seen every sentence, so $W$ is taken apart. The language model splits it into words with their
neighbours, as an n-gram model does. A **pronunciation dictionary** writes each word as phones, and each phone is
a small hidden Markov model whose states emit feature vectors. Joining the three gives one very large hidden
Markov model, and its best path gives the words:

```mermaid
flowchart LR
    A[recording] --> B[MFCCs]
    B --> C[acoustic model]
    C -->|a score for each state in each frame| D[search]
    E[pronunciation dictionary] --> F[graph]
    G[language model] --> F
    F --> D
    D --> H[words]
```

- The scores of the states come from a neural network in modern systems of this kind, called **hybrid**. Before
  that they came from mixtures of Gaussians.
- The dictionary and the language model are composed once, before any recording, into a graph called a
  **weighted finite-state transducer**: its arcs read states of phones and write words.
- The search is the Viterbi algorithm on that graph, frame by frame. It keeps only the paths whose score is close
  to the best one, the **beam**. The right path may be dropped, and a word said clearly may be lost.

The words it can write are those of the dictionary. A name that is not there becomes the known words that sound
most like it.

### Worked example

Someone says, in Portuguese, "a sela da capivara", the capybara's saddle. "Sela" (saddle) and "cela" (cell) have
the same pronunciation, so the sound alone cannot choose. With invented probabilities:

| $W$ | Meaning | $P(X \mid W)$ | $P(W)$ | Product |
|---|---|---|---|---|
| a sela da capivara | the capybara's saddle | 0.020 | 0.0006 | **0.000012** |
| a cela da capivara | the capybara's cell | 0.020 | 0.0002 | 0.000004 |
| a sela da capa vara | the saddle of the cloak stick | 0.030 | 0.000001 | 0.00000003 |

The third candidate fits the sound best, and the language model rejects it. The first two tie on the sound, and
the language model breaks the tie. It would break the tie the same way on the day when someone really spoke of
the cell: the language model is a habit, not an ear.

### In the code

Vosk is a library around the decoder of Kaldi, and works this way. The model that the repository uses has the
pieces of the diagram as files: `mfcc.conf` with the features (20 mel bands and 20 coefficients), `final.mdl`
with the acoustic model, and `HCLr.fst` and `Gr.fst` with the graph, in two parts that are composed during the
search. `recognition/recognisers.py`, `Vosk`, gives it a quarter of a second at a time:

```python
for first in range(0, heard.samples.size, VOSK_BLOCK):
    block = heard.samples[first : first + VOSK_BLOCK]
    if decoder.AcceptWaveform(block.astype("<i2").tobytes()):
        results.append(json.loads(decoder.Result()))
results.append(json.loads(decoder.FinalResult()))
```

## Writing the words

The other kind of recogniser has no dictionary and no graph. It is one neural network that reads the sound and
writes text, trained on recordings with their transcripts.

### How it works

Whisper cuts the audio into windows of 30 seconds, filling the last one with silence, and turns each one into a
log mel spectrogram. An **encoder** transforms the spectrogram into vectors. A **decoder** then writes **tokens**,
pieces of words like those of [subword tokenization](subword-tokenization.md), and looks at the vectors and at
the tokens already written before choosing the next one:

```math
P(w_1, \dots, w_n \mid X) = \prod_{k=1}^{n} P(w_k \mid w_1, \dots, w_{k-1},\, X)
```

The first tokens are not words: they say the language and the task. Others mark times. The **greedy** decoder
takes the most probable token at each step. Whisper adds a check: when the text repeats itself too much, or when
its tokens were improbable, it decodes the window again, drawing tokens at random from a flatter distribution.

Nothing in that product asks whether each word was heard. The decoder is also a language model, and for a window
of silence or noise it may continue with a text that was common in its training: a caption such as "[music]", a
farewell, a repeated phrase. A study of Whisper found invented phrases in about 1% of its recordings, more often
where the speakers paused more.

### Worked example

The recording says "sem pressa" (without hurry). "Sem" (without) and "cem" (a hundred) sound alike, and the
network gives, with invented numbers:

| First token | Probability | Second token | Probability | Product |
|---|---|---|---|---|
| cem | 0.55 | pressa | 0.20 | 0.11 |
| sem | 0.45 | pressa | 0.80 | **0.36** |

The greedy decoder writes "cem pressa": at the first step 0.55 beats 0.45, and it never goes back. A **beam
search** keeps both beginnings for one more step and finds the other. It costs more time, since it runs the
decoder once for each beginning it keeps.

### Cost

The encoder does the same work for a window of 30 seconds, whatever it contains. A recording of 3 seconds costs
the encoder as much as one of 30, so short recordings look slow.

Speed is given as the **real-time factor**: the time recognition took, divided by the duration of the audio. At
0.1, ten seconds of speech take one second. Below 1 a recogniser can follow someone who is speaking. The number
belongs to a machine, a number of threads and a length of recording, and means little without them.

### In the code

`recognition/recognisers.py`, `Whisper`: whisper.cpp through `pywhispercpp`, with the language fixed in
Portuguese and `no_context=True`, so that the text of one recording does not guide the next one.

## The word error rate

Comparing a transcript with what was said position by position does not work: one lost word moves all the others.
The two texts are **aligned** first, and then the errors are counted.

### How it works

Each word of the reference is hit, **substituted** or **deleted**, and each word of the transcript that matches
no word of the reference is **inserted**. With $N$ words in the reference:

```math
\mathrm{WER} = \frac{S + D + I}{N}
```

The alignment is the one with the fewest errors, found by the algorithm of the edit distance. Let $d_{ij}$ be the
fewest errors between the first $i$ words of the reference and the first $j$ of the transcript:

```math
d_{i0} = i, \qquad d_{0j} = j, \qquad
d_{ij} = \min \begin{cases}
d_{i-1,\,j-1} + [r_i \ne h_j] & \text{hit or substitution} \cr
d_{i-1,\,j} + 1 & \text{deletion} \cr
d_{i,\,j-1} + 1 & \text{insertion}
\end{cases}
```

Going back from the last cell to the first, through the choices that gave each minimum, recovers the alignment.

### Worked example

Said: "a capivara atrasou o ônibus" (the capybara delayed the bus). Written: "capivara atrasou um ônibus hoje"
(capybara delayed a bus today).

| | | capivara | atrasou | um | ônibus | hoje |
|---|---|---|---|---|---|---|
| | **0** | 1 | 2 | 3 | 4 | 5 |
| **a** | **1** | 1 | 2 | 3 | 4 | 5 |
| **capivara** | 2 | **1** | 2 | 3 | 4 | 5 |
| **atrasou** | 3 | 2 | **1** | 2 | 3 | 4 |
| **o** | 4 | 3 | 2 | **2** | 3 | 4 |
| **ônibus** | 5 | 4 | 3 | 3 | **2** | **3** |

The path in bold goes down once (a deletion), then diagonally (two hits, a substitution and a hit), then right
once (an insertion):

```text
ref: a capivara atrasou o  ônibus *
hyp: * capivara atrasou um ônibus hoje
     D                  S         I
```

$S = D = I = 1$ and $N = 5$: the rate is $3/5$, or 60%.

### What the rate does and does not say

- **It can pass 100%.** Insertions have no limit. If nobody writes more than was said the worst is 100%, and a
  recogniser that invents a sentence after three words can reach 300%.
- **An empty reference has no rate.** Dividing by zero words is undefined. With no insertions the code calls it 0,
  and with insertions it calls it infinite. In a collection the question disappears: the errors enter the sum.
- **The total is fixed, its parts are not.** "a b" against "b a" can be two substitutions, or one deletion, one
  hit and one insertion: two errors either way. Among the alignments with the fewest errors, the code takes the
  one with the most hits.
- **The rate of a collection is not the mean of the rates.** Add up the errors and divide by the sum of the
  words. Three sentences with 0 errors in 10 words, 1 in 10 and 5 in 5 give $6/25$, or 24%; the mean of their
  rates is 36.7%, because it lets the shortest one weigh as much as the others.
- **All words weigh the same.** Losing "a" costs as much as losing "não" (not), which reverses the sentence.

### Cost

The table has $(N + 1)(M + 1)$ cells, where $M$ is the length of the transcript: $O(NM)$ time and memory, which is
nothing for sentences.

### In the code

`recognition/wer.py`, `align`. Each cell keeps two numbers, the errors and the hits with a minus sign, and Python
compares such pairs in that order, which breaks the ties:

```python
diagonal = (edits, hits - 1) if same else (edits + 1, hits)
up = (best[i - 1][j][0] + 1, best[i - 1][j][1])
left = (best[i][j - 1][0] + 1, best[i][j - 1][1])
best[i][j] = min(diagonal, up, left)
```

## Normalisation

"Quinze" and "15" are the same word said, and two different words written. One recogniser writes capitals, commas
and digits, and another writes none of them. Compared as they are, the first is punished for a spelling that the
reference may share or not.

### How it works

Both texts pass through the same function before the alignment. The levels of `recognition/normalise.py` add one
rule at a time: `raw` changes nothing, `plain` removes capitals and punctuation, `numbers` also spells out
numbers, money, percentages and units, and `accents` also removes the accents.

### Worked example

The reference is "Dona Zuleica comprou 2 galinhas." (Dona Zuleica bought 2 hens), and the transcript is "dona
zuleica comprou duas galinhas":

| Level | Reference | Transcript | Errors |
|---|---|---|---|
| `raw` | Dona Zuleica comprou 2 galinhas. | dona zuleica comprou duas galinhas | 4 of 5 |
| `plain` | dona zuleica comprou 2 galinhas | dona zuleica comprou duas galinhas | 1 of 5 |
| `numbers` | dona zuleica comprou dois galinhas | dona zuleica comprou dois galinhas | 0 of 5 |

The digit does not say its gender. "Duas" (two, feminine) is therefore written as "dois" (masculine) on both
sides, which gives "dois galinhas": wrong Portuguese, and the right comparison.

Every rule forgives something. `accents` makes "avó" (grandmother) and "avô" (grandfather) the same word, and
whoever confused the two people is now right. This is why a rate needs the name of its normalisation beside it,
and why the one without it should be shown too.

## How much the number is worth

A rate measured on some sentences is an estimate. Other sentences, or other people reading them, would give
another one.

### How it works

Words cannot be treated as independent draws: the errors of one sentence come together, because the same voice,
the same noise and the same unknown name spoil it. What is drawn is the **sentence**. The percentile bootstrap:

1. draws as many sentences as there are, with replacement: some come twice and some do not come;
2. computes the rate of that draw, total errors over total words;
3. repeats it thousands of times, and takes the middle 95% of the rates.

To compare two recognisers that heard the same sentences, both are scored on the **same draws**, and the interval
is that of the difference. A hard sentence is hard for both, and the difference does not feel it. Two intervals
that overlap may still belong to recognisers whose difference is clear.

### Worked example

Ten sentences of ten words. The recogniser $A$ makes 0, 0, 1, 1, 2, 2, 3, 3, 4 and 4 errors, and $B$ makes one
more in each. The rates are 20% and 30%. In the draws both swing by about 9 points up and down, so their
intervals overlap. The difference is 10 points in every draw, and its interval has no width at all.

### What the interval does not cover

The interval answers for other sentences like these, read by people like these. It does not know about other
accents, another microphone, a kitchen with the radio on, or a conversation. When a collection has few speakers,
or does not say how many, the sentences are less independent than the bootstrap believes, and the real
uncertainty is larger.

### In the code

`recognition/evaluate.py`, `interval` and `difference`: the same seed gives both recognisers the same draws.

## Common mistakes

- Taking the mean of the rates of the sentences for the rate of the collection.
- Comparing two rates with different normalisations, or a rate with another one measured on other recordings.
- Normalising only the transcript, or writing the rules while looking at the errors of one recogniser.
- Concluding that a recogniser "has 92% accuracy" from a rate of 8%: with insertions, $1 - \mathrm{WER}$ is not a
  share of anything, and may be negative.
- Comparing the speed of one recogniser on one thread with that of another on four, or including the time to load
  the model in one of them.
- Trusting a transcript because it reads well. The decoder that invents also punctuates.

## Check yourself

1. The reference has 4 words, and the transcript is empty. What is the rate? And if the transcript has the 4 words
   right and 6 more? (Answer: 100%, four deletions; and 150%, six insertions.)
2. Why does the greedy decoder of the example write "cem"? What would a beam of two beginnings write?
   (Answer: it only compares 0.55 with 0.45; the beam compares 0.11 with 0.36 and writes "sem".)
3. Run `./run self-study/speech/recognition run wer "o pato comeu o bolo" "o gato comeu bolo e fugiu"` and, before
   looking, count the errors by hand.
4. Run the same texts through `--level raw` with a capital and a comma added to one of them, and see what they cost.

## References

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. Recognition by search:
  the noisy channel, the acoustic model and the decoder, and the word error rate.
- RABINER, L. R. A tutorial on hidden Markov models and selected applications in speech recognition. Proceedings
  of the IEEE, 77(2), 257–286, 1989. Words as hidden Markov models.
- MOHRI, M.; PEREIRA, F.; RILEY, M. Weighted finite-state transducers in speech recognition. Computer Speech &
  Language, 16(1), 69–88, 2002. The graph of the search, and how its parts are composed.
- RADFORD, A. et al. Robust Speech Recognition via Large-Scale Weak Supervision. arXiv, 2022. Whisper: the windows,
  the tokens and the decoding.
- KOENECKE, A. et al. Careless Whisper: Speech-to-Text Hallucination Harms. The 2024 ACM Conference on Fairness,
  Accountability, and Transparency, 1672–1681, 2024. The text that nobody said.
- WAGNER, R. A.; FISCHER, M. J. The String-to-String Correction Problem. Journal of the ACM, 21(1), 168–173, 1974.
  The edit distance by dynamic programming.
- BISANI, M.; NEY, H. Bootstrap estimates for confidence intervals in ASR performance evaluation. ICASSP, 2004. The
  bootstrap over sentences, and the comparison of two systems on the same draws.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
