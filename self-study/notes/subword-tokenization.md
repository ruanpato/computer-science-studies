**English** · [Português](subword-tokenization.pt-BR.md)

# Subword tokenization

A language model reads numbers, not letters. Something has to cut a text into units, the **tokens**, and give each
one a number, its **id**. This text explains why the units of today are parts of words, how byte-pair encoding (BPE)
learns them from a corpus, how it encodes a text it has never seen, and why starting from bytes means that nothing is
ever lost.

**Before reading:** what a corpus and a vocabulary are, as in
[N-gram language models](ngram-language-models.md), and that a computer stores a text as bytes.
**In this repository:** the [byte-pair encoding tokenizer](../nlp/bpe-tokenizer/README.md), whose tests check the
numbers of the examples below.

## Words or characters?

Two units come to mind first, and each one fails on one side.

**Words** give short sequences, but their list has no end. In the training sentences of the Bosque treebank there are
32,791 different strings between blanks, and 17% of those in its test sentences are not among them. A model with a
vocabulary of words has to replace them all by one token such as `<unk>`, and the text they came from is gone.
*Investigar*, *investigou* and *investigação* are also three unrelated numbers.

**Characters** are few, and almost none is ever new. The sequences are six times as long, though, and a model has to
spend work on finding out again and again that *d*, *e* and a space make *de*.

A **subword** vocabulary mixes both: it has the characters, the words that are frequent and the parts of words that are
frequent. *De* is one token, *impermeabilização* is several, and nothing is unknown.

```mermaid
flowchart LR
    C["characters<br/>few units, long sequences"] --> S["subwords<br/>a chosen number of units"]
    S --> W["words<br/>short sequences, no end of units"]
```

## Bytes

### How it works

[UTF-8](https://www.rfc-editor.org/rfc/rfc3629) writes each character in one to four bytes. The 128 characters of ASCII
take one; the accented letters of Portuguese take two; most Chinese characters, three; emoji, four.

| Character | Code point | Bytes |
|---|---|---|
| a | U+0061 | `61` |
| ã | U+00E3 | `c3 a3` |
| 鴨 | U+9D28 | `e9 b4 a8` |
| 🦆 | U+1F986 | `f0 9f a6 86` |

If the vocabulary has the 256 bytes, it can write every text there is, including letters, signs and alphabets that its
corpus never had. The price is that a token may be a **part of a character**: the byte `c3` alone is not a letter.
That does no harm while the tokens stay together, since the bytes side by side are the text again. A list of ids cut in
the middle of a character, as happens while a model writes one id at a time, has an end that cannot be read yet.

### Two ways to write the same letter

Unicode can write `ã` as one character, U+00E3, or as two: `a` and the combining tilde U+0303. They look the same on the
screen and have different bytes, `c3 a3` and `61 cc 83`, so they get different tokens. A tokenizer may *normalise* the
text first, which makes them equal and loses which one it was. One that promises to give back exactly what came in
cannot do that.

## Learning the merges

### How it works

Byte-pair encoding was a method of compression. Sennrich, Haddow and Birch used it to cut words: start with the
characters of each word, count the pairs of neighbouring symbols in the whole corpus, replace the most frequent pair by
a new symbol, and repeat. How many times to repeat is the only thing to choose. With bytes in the place of the
characters, it is the byte-level BPE of Wang, Cho and Gu.

```text
words ← each different piece of the text, as its bytes, and how many times it occurs
merges ← empty list
while there are fewer merges than asked for:
    count the pairs of neighbours of every piece, times how often the piece occurs
    pair ← the most frequent one; in a tie, the one with the lowest ids
    if pair occurs only once: stop
    append pair to merges; its token gets the next id
    replace the pair by its token in every piece, from left to right
```

Three details decide the result:

- **The pieces.** The text is cut first, here into words with the space before them, numbers and punctuation, and no
  pair crosses a cut. Each different piece is kept once, with a count, and the corpus shrinks to a list of pieces. It also
  keeps the end of one word from sticking to the start of the next.
- **Ties.** Several pairs often have the same count. Some rule has to choose, and two programs with different rules learn
  different lists. The rule here is the lowest left id, then the lowest right id.
- **Runs.** In `aaa` the pair `a a` occurs twice, but only one can be merged. The first two letters are.

### Worked example

The text `papa pata pato` has the pieces `papa`, `␣pata` and `␣pato`, where `␣` is a space.

| Step | Pieces | Most frequent pairs | Merge |
|---|---|---|---|
| 0 | p a p a · ␣ p a t a · ␣ p a t o | p a: 4 · ␣ p: 2 · a t: 2 | `pa`, id 256 |
| 1 | pa pa · ␣ pa t a · ␣ pa t o | ␣ pa: 2 · pa t: 2 | `␣pa`, id 257 |
| 2 | pa pa · ␣pa t a · ␣pa t o | ␣pa t: 2 | `␣pat`, id 258 |
| 3 | pa pa · ␣pat a · ␣pat o | all of them: 1 | none |

In step 1 there is a tie. The left token of the first pair is the space, byte 32, and that of the second is 256, so the
first one wins. Notice what was found: a common start of words, `␣pat`, without anyone saying what a word or a stem is.

### A merge inside a character

The text `pão mão cão` has the letter `ã` three times, as the bytes `c3 a3`, always followed by `o`, the byte `6f`. The
pairs `c3 a3` and `a3 6f` both occur three times. The byte `a3` is lower than `c3`, so the first token learned is
`a3 6f`: the second half of an `ã` with a whole `o`. The second merge joins `c3` to it, and the token 257 is `ão`. In a
large corpus `ã` is also followed by other letters, and `c3 a3` comes first.

### No string is learned twice

Could `abc` be made once as `ab` + `c` and later as `a` + `bc`? No. Take a place in the corpus where `abc` ends up as one
token, so that no merge before that crossed its two ends. Inside those ends, the merges did what they would do to `abc`
alone, the same in every such place. All of them therefore reach `ab` and `c` together, and the merge that joins them
joins them everywhere. That is why a file of merges can name the tokens by their text.

### Cost

Let $P$ be the total length of the different pieces and $M$ the number of merges. Counting again at each step reads all
the pieces $M$ times:

```math
T_{\text{recount}} = O(P\,M).
```

Each merge, however, changes only the pieces that have its pair. Keep the count of each pair, the set of pieces where it
is, and a heap ordered by count. For the piece $w$, of length $|w|$, the work is $O(|w|)$ each time one of its pairs is
merged, which happens at most $|w| - 1$ times, since every merge makes the piece shorter:

$$
T_{\text{update}} = O\Bigl(\sum_{w} |w|^2\Bigr) \text{ changes of counts},
$$

plus the heap. Pieces are short, so this is close to a small multiple of $P$, whatever $M$ is. The
heap may have old entries: when one comes out, its count is compared with the current one, and it goes back if it fell.
This is enough because a count never rises after its pair enters the heap; a pair that gains occurrences has the token
that was just made, and is new. In the work, updating learns 3,839 merges in less time than recounting takes for 50.

Zouhar and others go further: with linked lists, a corpus of $N$ symbols takes $O(N \log M)$ instead of $`O(N\,M)`$.

### In the code

`pieces.py` cuts the text, `train.py` has `train_naive`, the pseudocode above, and `train`, the one that updates. The
tests give both the same corpora, and also compare them with the library tokenizers.

## Encoding and decoding

### How it works

The model is the list of merges, in order. To encode a new text, cut it into the same kind of pieces, start with the
bytes of each one, and:

```text
repeat
    among the pairs of neighbours, take the one that was learned first
    if none was learned: stop
    replace it by its token, from left to right
```

Learned first, and not longest: a longer token may exist and not come out. The order is the one of the training, so a
piece that the corpus had is cut exactly as it was cut there. The result is the same as going through the whole list of
merges and applying each one, because a token can only be part of a pair after it has been made: the pairs that a merge
creates always come later in the list.

To decode, put the bytes of the tokens side by side. The ids of a piece always spell the bytes of the piece, so

$$
\mathrm{decode}(\mathrm{encode}(x)) = x \quad \text{for every text } x.
$$

The converse is not true: `112 97` and `256` both decode to *pa*, and only the second is what the encoder gives.

### Worked example

With the three merges above, `pata papai` has the pieces `pata` and `␣papai`:

- `pata`: p a t a has the pair p a, merge 1, and gives `pa` t a. The pair `pa` t was never learned, only `␣pa` t. Ids
  256, 116, 97.
- `␣papai`: merge 1 applies twice and gives ␣ `pa` `pa` i; then merge 2 gives `␣pa` `pa` i. Ids 257, 256, 105.

The same letters, *pat*, are three tokens, two or one according to what is around them. At the start of a text, without
the space, a word may be cut in another way than in the middle.

### Special tokens

A model also needs marks that are not text, such as the end of a document. They get ids after all the others, and the
merges never touch them. Their names, such as `<|endoftext|>`, may also be written inside a document by anyone. If the
encoder turned every such name into the mark, the writer of a document could end it and start another; so the name is
plain text unless the program asks for the mark.

## How large a vocabulary?

Since the merges are learned in order, one training gives every smaller vocabulary: take the start of the list. On the
test sentences of Bosque, the tokenizer of the work gives:

| Ids | Tokens per word | Words that are one token |
|---|---|---|
| 257 | 6.298 | 1.5% |
| 512 | 3.079 | 35.4% |
| 1,024 | 2.474 | 44.8% |
| 2,048 | 2.088 | 53.7% |
| 4,096 | 1.807 | 64.1% |
| 8,192 | 1.599 | 73.9% |

The first merges are worth the most, as the frequencies of letters and words suggest, and each doubling is worth less
than the one before. A larger vocabulary shortens the sequences, and needs a vector for each id in the model. Those of
the last merges are learned from a handful of examples: at 8,192 ids, the last pair merged occurs 5 times in the corpus.

## Common mistakes

- Encoding with the longest token that fits, instead of the merge that was learned first: the text still comes back, but
  the tokens are not those of the training.
- Measuring tokens per word on the text the merges came from: it flatters the tokenizer, because its rare words were there.
- Decoding the ids one by one and joining the results: the halves of a character become two replacement signs. Join the
  bytes first.
- Comparing two tokenizers without looking at their ties and at how they cut the text: equal algorithms then give
  different lists.
- Reading a text in a mode that changes its line ends, and blaming the tokenizer for what did not come back.
- Taking the tokens for morphemes. `ização` came out because it is frequent, and other cuts make no sense in the grammar.

## Check yourself

1. After the three merges of `papa pata pato`, what are the ids of ` pato` and of `pato`? (Answers: 258, 111; and 256,
   116, 111.)
2. Run `./run self-study/nlp/bpe-tokenizer run explain 'pão mão cão chão não lã'`. Why is the first merge now `c3 a3`?
   (Answer: the `ã` of `lã` has no `o` after it, so `c3 a3` occurs 6 times and `a3 6f` only 5.)
3. Why can a tokenizer that starts with bytes do without `<unk>`?
4. Run `./run self-study/nlp/bpe-tokenizer run sizes --sizes 257 512 4096 8192 12000` and say what the last thousands of
   ids are worth.

## References

- SENNRICH, R.; HADDOW, B.; BIRCH, A. Neural Machine Translation of Rare Words with Subword Units. ACL 2016. Section 3.2:
  byte-pair encoding for words, with the number of merges as the only choice.
- WANG, C.; CHO, K.; GU, J. Neural Machine Translation with Byte-Level Subwords. AAAI 2020. Section 3: the merges over
  bytes and the tokens that are parts of characters.
- ZOUHAR, V. et al. A Formal Perspective on Byte-Pair Encoding. Findings of the ACL 2023. The formal definition, how far
  the greedy choice may be from the best one, and the faster algorithm.
- YERGEAU, F. RFC 3629: UTF-8, a transformation format of ISO 10646. 2003. Section 3: the bytes of each character.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
