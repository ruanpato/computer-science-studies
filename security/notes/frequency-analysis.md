**English** · [Português](frequency-analysis.pt-BR.md)

# Frequency analysis

Frequency analysis reads a ciphertext without the key, by comparing how often its letters and pairs of letters
appear with how often they appear in the language of the message. Against the substitution cipher, whose
$2^{88}$ keys nobody could try, a page of text and a fraction of a second are enough. This note goes from
counting letters to a search that finds the key alone, and says how much text it needs.

**Before reading:** [the substitution cipher](substitution-cipher.md); logarithms and conditional probability;
the matrix product.
**In this repository:** [breaking the substitution cipher](../breaking-substitution/README.md), which attacks
[the cipher of the area](../huffman-and-substitution/README.md).

## Counting letters

Every language uses some letters much more than others. In the corpus of the work, newspaper text in
Portuguese without its accents:

| Letter | a | e | o | s | r | i | d | n | t | c |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Share | 13.8% | 12.1% | 10.9% | 7.8% | 7.0% | 6.9% | 5.4% | 5.3% | 4.9% | 4.4% |

The cipher changes the names of the letters and keeps their counts. So the most frequent letter of the
ciphertext probably stands for a, e or o.

### How it works

Sort the letters of the ciphertext from the most to the least frequent, sort those of the language in the same
way, and match the two lists in order. This is the **first guess** of the key.

It gets few letters right. The order of a short text is not that of the language: s, r and i are about as
frequent as each other, and so are n, t and c, and a small difference swaps them. In the measurements of the
work, the first guess gets 23% of the letters right with 100 letters of text, and 54% with 1,600. It is a
place to start from.

## Counting pairs

A single letter says how often it appears, and nothing about its neighbours. A **pair** says more. In
Portuguese, q is followed by u almost always, two vowels like *ao* are common, and a pair like *tp* almost
never happens. A wrong key produces many pairs that the language does not have, and they accuse it.

### The score of a key

From a corpus, count how many times each letter $b$ comes after each $a$, and estimate

```math
P(b \mid a) = \frac{c(ab) + k}{c(a) + k\,|A|},
```

where $|A|$ is the number of symbols, 27 with the separator of words, and $k = 0.5$ avoids a probability of
zero for a pair that the corpus never had. This is a bigram model whose units are letters, the simplest case
of the [n-gram language models](../../self-study/notes/ngram-language-models.md).

Let $p(x)$ be the plain letter that a key gives to the cipher letter $x$, and $N_{xy}$ the number of times
that the pair $xy$ appears in the ciphertext. The **score** of the key is the logarithm of the probability of
the text it decrypts to:

$$
S(p) = \sum_{x, y} N_{xy} \log_2 P\big(p(y) \mid p(x)\big).
$$

The best key is the one with the highest score. The ciphertext enters only through the table $N$, so each key
costs a sum over a table of $27 \times 27$ and not another reading of the text.

### Worked example

A language with two letters, a and m, has $P(a \mid a) = \tfrac14$, $P(m \mid a) = \tfrac34$,
$P(a \mid m) = \tfrac78$ and $P(m \mid m) = \tfrac18$. The ciphertext is XYXYXX, with the pairs XY twice, YX
twice and XX once.

| Key | Text | XY, twice | YX, twice | XX, once | Score |
|---|---|---|---|---|---:|
| X = a, Y = m | amamaa | $2 \log_2 \tfrac34 = -0.83$ | $2 \log_2 \tfrac78 = -0.39$ | $\log_2 \tfrac14 = -2$ | $-3.22$ |
| X = m, Y = a | mamamm | $2 \log_2 \tfrac78 = -0.39$ | $2 \log_2 \tfrac34 = -0.83$ | $\log_2 \tfrac18 = -3$ | $-4.22$ |

The first key wins by 1 bit: its text is twice as likely. With more text, the difference grows.

## Hill climbing

Nobody can compute the score of $26!$ keys, but a good key can be improved little by little. The neighbours of
a key are the ones where two letters were exchanged: $\binom{26}{2} = 325$ of them.

### How it works

```text
CLIMB(p)
    repeat
        compute the gain of each of the 325 exchanges
        if no gain is positive, return p
        p = p with the best exchange

ATTACK(N)
    climb from the first guess
    climb from many keys drawn at random
    return the end with the highest score
```

A climb ends at a key that no exchange improves. This is a **local** maximum, and there may be a higher one
elsewhere, behind keys that are worse. The random **restarts** are the answer: each one may fall on another
slope, and only one has to fall on the right one. The seed of the draw is fixed, so the attack is repeatable.

### Worked example

The message "Atenção, agente Dolores: a pamonha foi vista no forno da cozinha velha…" has 143 letters. Some
steps of the climb that won, with the score divided by the number of pairs:

| Step | Exchange | Score | Beginning of the text |
|---:|---|---:|---|
| 0 | start | $-7.28$ | `Fivowfr, favoiv Crtrnvg: a jfhrosf mrq uqgif` |
| 5 | g, x | $-4.51$ | `Avirwao, afirvi Cotonig: a jahorsa moe uegva` |
| 11 | b, w | $-3.75$ | `Atendao, afente Couores: a jahonga moi vista` |
| 16 | e, n | $-3.50$ | `Atendao, afente Couores: a pamonha goi vista` |
| 21 | l, n | $-3.27$ | `Atencao, agente Dolores: a pamonha foi vista` |

It began at a random key, and it passes through words that do not exist and are almost words. The letters that
appear often find their places first.

### The gain of an exchange

Computing $S$ again for each of the 325 neighbours would repeat almost the whole sum. Exchanging the letters
$i$ and $j$ changes only the rows and the columns $i$ and $j$ of the table. With
$M_{xy} = \log_2 P(p(y) \mid p(x))$, the part of the rows, away from the four cells where $i$ and $j$ meet, is

$$
\sum_{y \ne i, j} (N_{iy} - N_{jy})(M_{jy} - M_{iy}),
$$

and the part of the columns is the same with the indices exchanged. The sums over all $y$ come from the matrix
product $N M^{\mathsf T}$, and those of the columns from $N^{\mathsf T} M$. So two products of $27 \times 27$
matrices give the 325 gains at once. This is the structure of a **quadratic assignment problem**: to give
places to things when the cost depends on pairs of them.

### In the code

`pair_gains` in [`attack.py`](../breaking-substitution/breaker/attack.py) computes the matrix of gains, and
the climb is short:

```python
path = [Move(p, "", 0.0)]
while True:
    gain = gains(p)
    best = int(np.argmax(gain))
    if gain[best] <= EPSILON:
        return path
    i, j = int(FIRST[best]), int(SECOND[best])
    p = p.copy()
    p[[i, j]] = p[[j, i]]
    path.append(Move(p, LATIN[i] + LATIN[j], float(gain[best])))
```

The tests compare each gain with the difference of two complete scores.

## Triples

The same score with $P(c \mid ab)$, the probability of a letter given the **two** before it, sees more: *nha*
and *que* are whole pieces of Portuguese. There are $27^3 = 19{,}683$ triples, many of them rare, so the
estimate leans on the pairs where the corpus has little to say:

```math
P(c \mid ab) = \frac{c(abc) + \mu\, P(c \mid b)}{c(ab) + \mu}, \qquad \mu = 4 .
```

Each step now costs a sum over the different triples of the ciphertext for each of the 325 neighbours. So the
work climbs on the pairs from many keys, and only the five best ends climb again on the triples. In the
example above, the pairs alone end at *coxinha velha* and the triples at *cobinha velha*, and the message says
*cozinha velha*. In a text of 143 letters, z, b and j appear once or twice, and there is little to say which
is which. A person mends them by reading.

## How much text is needed

Shannon's estimate compares two quantities. The key has $\log_2 26! \approx 88.4$ bits to be discovered. A
letter of text could bring $\log_2 26 \approx 4.70$ bits, and in a real text it brings only its entropy $H$,
because the language is predictable. The difference, the **redundancy**, is what each letter says about the
key. The **unicity distance** is

$$
U = \frac{\log_2 26!}{\log_2 26 - H} .
$$

With the pair model of the corpus, without spaces, $H \approx 3.47$ and $U \approx 88.4 / 1.23 \approx 72$
letters. A better model of the language has a smaller $H$ and needs less text. Below $U$, several keys give
texts that are about as likely as the message, and no search can choose among them. The demo of the work shows
a case: for "A pamonha sumiu da cozinha ontem.", with 27 letters, the attack finds "A paseria costo ma dentria
erqus.", which the pairs take for better Portuguese.

The measurements agree with the estimate. The table has the share of passages read, with at least 95% of the
letters right, among 100 of each length:

| Letters | 50 | 75 | 100 | 150 | 200 | 400 | 800 |
|---|---:|---:|---:|---:|---:|---:|---:|
| with spaces, pairs | 1% | 14% | 32% | 55% | 77% | 99% | 100% |
| with spaces, triples | 22% | 57% | 75% | 88% | 97% | 100% | 100% |
| without spaces, pairs | 0% | 3% | 14% | 33% | 60% | 89% | 98% |
| without spaces, triples | 2% | 31% | 53% | 77% | 96% | 100% | 100% |

## What stops it

The attack works because each letter always becomes the same one. A cipher resists it when equal letters of
the message become different ones of the ciphertext, in a way that depends on the position and on a key, and
the counts of what comes out are flat. Modern ciphers do that with whole blocks of bits, and any simple count
of their output looks like that of random data.

## Common mistakes

- **Trusting the first guess.** Matching the two sorted lists rarely gives a readable text, even with a
  thousand letters.
- **Giving probability zero to what the corpus never had.** One rare pair in the message would refuse the
  right key. Smooth the counts.
- **Stopping at the first summit.** One climb may end far from the best key. Restart, and look at how many
  climbs end at the same score: many of them is a good sign.
- **Taking the highest score for the truth.** In a short text, a wrong text may score more than the message.
- **Measuring on the text that was counted.** Passages of the corpus itself would be easier than any real
  message. The work holds out a tenth of the corpus for the measurements.
- **Counting the spaces of a telegram.** In groups of five letters the spaces separate nothing; the model has
  to ignore them.

## Check yourself

1. In the worked example with two letters, what are the two scores if the ciphertext is YXYXYY? (Answer: the
   same two, with the keys exchanged.)
2. A ciphertext keeps the spaces, and the words of one letter are only K, J and F. Which plain letters can
   they be, in Portuguese without accents?
3. Run `./run security/breaking-substitution run attack --trace` with a message of yours, encrypted by
   `./run security/huffman-and-substitution run encrypt`. At which step can you read it?
4. Why does the score divided by the number of pairs allow comparing texts of different lengths?
5. What happens to $U$ if the alphabet has 38 letters, with the accented ones, and $H$ grows little?

## References

- JAKOBSEN, T. A fast method for cryptanalysis of substitution ciphers. Cryptologia, 19(3), 265–274, 1995.
  Exchanges of two letters of the key, judged by the table of pairs of the ciphertext, without decrypting it
  again.
- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.
  Redundancy and the unicity distance.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
