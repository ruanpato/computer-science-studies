**English** · [Português](attention-and-transformers.pt-BR.md)

# Attention and transformers

A transformer predicts the next token of a text by letting every position look at the positions before it and take what it needs
from them. The looking is one formula, attention, and the rest is there to make it trainable. This note builds the formula with
numbers small enough to follow by hand, puts the parts together into a decoder-only transformer, trains it, draws text from it,
and says what separates a model of two million parameters from the large ones.

**Before reading:** [N-gram language models](ngram-language-models.md), for the chain rule and perplexity; [Subword
tokenization](subword-tokenization.md); [Word embeddings](word-embeddings.md), for vectors, the softmax and the check of a
gradient by finite differences. Products of matrices.
**In this repository:** the [transformer](../nlp/transformer/README.md), whose tests check every number of this note.

## What an n-gram cannot see

The radio of Vila Marreca, a village of ducks, reads bulletins such as

```text
A pata Gertrudes perdeu o guarda-chuva na lagoa. O tempo segue úmido. Quem achar o guarda-chuva avise a pata Gertrudes.
```

The last words are certain to anyone who remembers the first ones. A 4-gram model sees three tokens, "o guarda-chuva avise", and
they say nothing about Gertrudes. A longer n-gram does not help: the umbrella, the place and the weather in between change from
one bulletin to the next, and the exact sequence was probably never counted.

What is needed is a way to **go back and fetch** one thing from the past, whatever is in between. Fetching means comparing: the
position that needs an owner asks a question, each earlier position says what it has, and the best match hands over its content.

## Attention

### Queries, keys and values

Each position gives three vectors:

- a **query** $q$: what this position is looking for;
- a **key** $k$: what this position can be found by;
- a **value** $v$: what this position gives when it is found.

The match of a query with a key is their dot product. The softmax turns the matches of one query into weights that are positive
and add up to one, and the answer is the mean of the values with these weights. With one query, key and value per row of the
matrices $Q$, $K$ and $V$, and $d$ numbers in a key:

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{Q K^{\top}}{\sqrt{d}}\right) V.
$$

This is **scaled dot-product attention**. It is a soft version of a dictionary: instead of the value under the key that is equal
to the query, it gives a mixture of all values, most of it from the keys that are close. Because nothing in it jumps, it has a
derivative, and the three vectors can be learned.

### Worked example

One query, $q = (1, 0)$, and three positions with the values 10, 20 and 30:

| Position | Key | $q \cdot k$ | divided by $\sqrt 2$ | exponential | weight |
|---|---|---|---|---|---|
| 1 | $(2, 0)$ | 2 | 1.414 | 4.113 | 0.576 |
| 2 | $(0, 2)$ | 0 | 0 | 1 | 0.140 |
| 3 | $(1, 1)$ | 1 | 0.707 | 2.028 | 0.284 |

The exponentials add up to 7.141, and each weight is its exponential over that sum. The answer is
$0.576 \cdot 10 + 0.140 \cdot 20 + 0.284 \cdot 30 = 17.08$: most of it from the first position, which has the key that points the
same way as the query.

### Why the square root

If the numbers of $q$ and $k$ are independent, with mean 0 and variance 1, their dot product is a sum of $d$ terms of variance 1
and has variance $d$. With $d = 64$ the scores would be about 8 apart, and the softmax of such scores is close to 1 for one
position and 0 for the others. That is bad for learning. With weights $w$ and scores $s$,

```math
\frac{\partial w_j}{\partial s_i} = w_j\,(\delta_{ij} - w_i), \qquad \delta_{ij} = 1 \text{ if } i = j \text{ and } 0 \text{ otherwise,}
```

and when one weight is near 1 and the rest near 0, all these products are near 0: the gradient does not pass. In the example
above, $\partial w_1 / \partial s_1 = 0.576 \cdot 0.424 = 0.244$. Dividing by $\sqrt{d}$ brings the variance of the scores back to
1 for any $d$.

### The causal mask

The model is trained to predict token $i + 1$ from tokens $1$ to $i$. If position $i$ could look at position $i + 1$, it would
copy the answer and learn nothing. So the score of every later position is replaced by $-\infty$ before the softmax, and its
weight is exactly 0:

```math
\begin{pmatrix} 1 & 9 & 9 \cr 0 & \ln 3 & 9 \cr 0 & 0 & \ln 2 \end{pmatrix}
\rightarrow
\begin{pmatrix} 1 & -\infty & -\infty \cr 0 & \ln 3 & -\infty \cr 0 & 0 & \ln 2 \end{pmatrix}
\rightarrow
\begin{pmatrix} 1 & 0 & 0 \cr 0.25 & 0.75 & 0 \cr 0.25 & 0.25 & 0.5 \end{pmatrix}
```

Each row is one position, and looks at the columns up to itself. The first has only itself to look at. Thanks to the mask, the
outputs of a text of $t$ tokens are those of its $t$ beginnings, so one pass over the text trains $t$ predictions.

The mask is easy to get wrong and easy to test: change a later token, and no earlier output may change.

### Several heads

One softmax makes one choice, and a position may need several things: the owner, the last verb, the end of the sentence before.
**Multi-head attention** runs $h$ attentions side by side. The vector $x$ of each position, with $d$ numbers, is multiplied by
three learned matrices to give $q$, $k$ and $v$, each is cut into $h$ slices of $d/h$ numbers, each head works on its slice with a
softmax of its own, and the $h$ answers are put side by side and multiplied by a fourth matrix.

```mermaid
flowchart LR
    X["x<br/>(t × d)"] --> Q["× W_q"] & K["× W_k"] & V["× W_v"]
    Q & K & V --> S["cut into h slices"]
    S --> H1["attention 1"] & H2["attention 2"] & H3["attention h"]
    H1 & H2 & H3 --> J["side by side"] --> O["× W_o<br/>(t × d)"]
```

The cost is that of one head of the full width: the slices share the $d$ numbers.

### Cost

For $t$ positions of width $d$, every position is compared with every other: $O(t^2 d)$ operations, and $t^2$ weights per head to
keep in memory. Twice the context is four times the work. The matrices add $O(t d^2)$.

### In the code

`transformer/attention.py` has all of the above in NumPy, in some thirty lines, and `attend` in `transformer/model.py` is the same
in PyTorch. Both are compared with `scaled_dot_product_attention` and `nn.MultiheadAttention`.

## The rest of the block

### Where a token is

Attention compares vectors, and nothing in the formula says where they are: shuffle the keys together with their values, and the
answer is the same. For one layer without positions, "o gato viu o pato ontem" and "o pato viu o gato ontem" end in the same
scores. So the vector of a token is the sum of two: the **embedding** of the token, one row of a table with a row per token, and
the **position**, one row of a table with a row per place. The second table may be

- **learned**, like the first; a place that the training never reached keeps its random start;
- or **fixed**, with sines and cosines of growing wavelengths, $`\sin(p / 10000^{2i/d})`$ and $`\cos(p / 10000^{2i/d})`$ for the
  place $p$ in columns $2i$ and $2i + 1$.

### Adding instead of replacing

Attention moves information between positions. A small **feed-forward network**, the same at every position, then works on each
vector alone: a matrix that widens it four times, a smooth non-linearity (GELU), and a matrix that brings it back.

Neither replaces the vector. Each **adds** to it:

```text
x = x + attention(norm(x))
x = x + feed_forward(norm(x))
```

This is a **residual connection**. A block that has nothing to say can add almost nothing, and the gradient has a path through the
sums that no matrix shrinks, so many blocks can be stacked.

`norm` is **layer normalisation**: subtract the mean of the numbers of the vector, divide by their standard deviation, and then
multiply by a learned scale and add a learned shift, one per column. For $(1, 2, 3, 6)$ the mean is 3 and the variance is
$(4 + 1 + 0 + 9)/4 = 3.5$, so the result is $(-1.069, -0.535, 0, 1.604)$ before the scale and the shift. It keeps the numbers at
the same size however many blocks have added to them. The first transformer normalised after the sum; here, and in most models
since GPT-2, it is done inside, before attention and before the network, which keeps the gradients at the start of the training
under control.

### The whole model

```mermaid
flowchart LR
    I["ids"] --> E["embedding<br/>+ position"] --> B1["block 1"] --> B2["..."] --> BL["block L"] --> N["layer<br/>norm"] --> U["× embedding table<br/>= one score per token"] --> P["softmax"]
```

The last vector of each position is compared, by dot products, with the embedding of every token of the vocabulary, and the
softmax of these scores is the prediction. Using the same table at both ends is called **weight tying**: it saves a table, and
works at least as well.

### Counting the parameters

With $V$ tokens, context $T$, width $d$ and $L$ blocks, and no bias in attention:

| Part | Parameters | $V = 2048$, $T = 128$, $d = 192$, $L = 4$ |
|---|---|---|
| embeddings | $V d$ | 393,216 |
| positions | $T d$ | 24,576 |
| attention, per block | $4 d^2$ | 147,456 |
| feed-forward, per block | $8 d^2 + 5 d$ | 295,872 |
| two norms, per block | $4 d$ | 768 |
| last norm | $2 d$ | 384 |
| **all** | | **2,194,560** |

The heads are not in the table: their number changes how the matrices are read, not their size. Two thirds of each block is the
feed-forward network, not attention.

## Training

The loss is the cross-entropy that the n-grams are measured with: the mean of $-\ln P(\text{next token})$ over all positions. A
new model has small random weights, gives about the same probability to every token, and starts at $\ln V$: for 2,048 tokens,
7.62. A loss far from that at step 0 is a mistake in the code.

Each step takes some random windows of the text, computes the loss and its gradient, and moves the weights with AdamW, a gradient
descent that gives each weight a step of its own size. Three habits of transformers are in `transformer/training.py`: the learning
rate rises for a few steps and then falls along a cosine, a gradient that is too large is scaled down, and the matrices shrink a
little at every step (weight decay).

**Two numbers to watch.** The loss on the training windows says whether the model learns. The loss on a validation text says
whether what it learned holds elsewhere. When the first keeps falling and the second starts to rise, the model is memorising; the
weights to keep are those of the lowest validation loss, and a third text, never looked at before, gives the number to report.

**Perplexity and bits per character.** $e^{\text{loss}}$ is the perplexity per token, and it compares models with the same
vocabulary only. A character model has an easier task at each step and many more steps. The surprise of the whole text can be
compared: divide the total loss by $\ln 2$ and by the number of characters. A model with a loss of 3.5 nats on tokens of 3
characters, on average, spends $3.5 / (3 \ln 2) = 1.68$ bits per character.

## Drawing text

The model gives a probability to every token. Draw one, put it at the end of the text, and ask again.

### Temperature and top-k

Divide the scores by a **temperature** $\tau$ before the softmax. Below 1 the differences grow, and the likely tokens become
likelier; as $\tau$ goes to 0, the best token always wins. **Top-k** keeps the $k$ best tokens and shares the probability of the
others among them, so that the thousands of unlikely tokens, which together are not so unlikely, never appear. For the scores
$(2, 1, 0, -1)$:

| | token 1 | token 2 | token 3 | token 4 |
|---|---|---|---|---|
| $\tau = 1$ | 0.644 | 0.237 | 0.087 | 0.032 |
| $\tau = 0.5$ | 0.865 | 0.117 | 0.016 | 0.002 |
| $k = 2$ | 0.731 | 0.269 | 0 | 0 |

### The cache of keys and values

To add token $t + 1$, the model needs the query of the last position only, and the keys and values of all. Those of the earlier
positions do not change, because nobody looks ahead. Keep them, and each new token costs one position instead of $t$: for $n$
tokens, $n$ positions instead of $n(n+1)/2$. The price is memory, two vectors per position, layer and head.

The cache must not change the text, and that is the test. It also ends when the text outgrows the context: the first tokens leave,
every other token changes place, and all keys and values are computed again. The program moves the window by half a context at a
time, so that this is rare.

## Reading an attention map

A map of the weights of one head, with a row for each position that looks and a column for each one that it looks at, is easy to
draw and tempting to over-read. In the village, some head of the trained model looks from "avise" straight at the owner, and that
is what happened in that head. It is not, by itself, the reason for the answer:

- a weight says how much of a value was taken, not what the value carried nor what the next layers did with it;
- from the second layer on, a position carries a mixture of what it took before, and not just its own token;
- other heads do other things at the same time, and a different seed spreads the work in another way;
- different weights can lead to the same output.

To claim a cause, change something and see whether the output follows: exchange the owner at the beginning and check that the end
changes with it. [Three small tasks](three-small-tasks.md) has problems where it is known where a head should look, and compares
the maps with what is lost when a head is switched off.

## From this model to the large ones

A large language model of the GPT family is this model with other numbers, and with training that goes on after this one ends.

| | the transformer on Machado de Assis | GPT-3, the largest (2020) |
|---|---|---|
| blocks | 4 | 96 |
| width | 192 | 12,288 |
| heads | 6 | 96 |
| context, in tokens | 128 | 2,048 |
| parameters | 2.2 million | 175 billion |
| tokens read in training | 16 million, the same novels 19 times | 300 billion |

**What is the same.** The task, predicting the next token. The causal mask, the sum of the blocks, the normalisation inside them,
the cross-entropy, and the generation token by token with a temperature and a cache.

**What changed in the parts.** Later models keep the layout and exchange pieces: a normalisation without the mean (RMSNorm), a
feed-forward network with a gate (SwiGLU), positions that rotate the queries and keys instead of being added to the vectors
(rotary embeddings), as in LLaMA. Heads that share keys and values make the cache smaller.

**What size brings.** Measured over several orders of magnitude, the loss falls as a power of the number of parameters, of the
amount of text and of the computation: each further step down costs several times more than the one before. The two sizes should
grow together. A model of 70 billion parameters trained on 1.4 trillion tokens, 20 for each parameter, did better than larger ones
trained on less text. The transformer of this note is at the other end: 860 thousand different tokens for 2.2 million parameters,
0.4 for each. It reads the same novels over and over. Dropout, which sets a random fifth of the numbers of each block to zero at
every training step, is there so that it cannot lean on any one of them to recite what it has read.

**What this model does not show.**

- *Tasks from examples.* GPT-3 does tasks that it was not trained for from a description and a few examples in the text. A model
  that has read eight novels goes on with a novel, and asked a question it writes more novel.
- *Facts.* What a large model knows about the world comes from the amount and the variety of its text. It is stored in the same
  weights that make up plausible sentences, and nothing in the loss tells one from the other.
- *Following instructions.* A model that predicts text is not yet an assistant. That takes further training, on examples of
  instructions with good answers and then, in most assistants, on which of two answers people prefer. With the examples alone, a
  model of 137 billion parameters did better than the 175 billion of GPT-3 on 20 of 25 tasks that its examples did not have.
- *The engineering.* Many processors working at once, and text that has to be found and filtered.

## Common mistakes

- **Dividing by the wrong size.** The square root is that of the width of one head, $d/h$, not of the model.
- **Masking after the softmax.** The weights of a row then no longer add up to 1, and the later positions have already taken part
  in the sum. The mask goes on the scores.
- **The target in the wrong place.** Inputs and targets are the same window one token apart. Without the shift, the model learns
  to copy its input and the loss goes to zero at once.
- **Measuring with dropout on.** The validation loss comes out too high and changes from call to call.
- **Comparing perplexities across vocabularies.** Use bits per character, on the same text.
- **Judging by the samples.** A low temperature makes any model look fluent. Look at the loss on text that it has not seen.
- **Resetting the positions with the cache.** The new token is at place $t$, not at place 0.

## Check yourself

1. In the worked example, what would the weights be without the division by $\sqrt 2$? And with the query $(2, 0)$?
2. Why does the first row of every attention map have a single dark square?
3. How many parameters does a model get when the number of heads doubles? And when the width doubles?
4. The scores of a new model over 400 tokens give a loss of 2.1 at step 0. What is wrong?
5. Run
   `./run self-study/nlp/transformer run attention --corpus village --layer 1 "A pata Gertrudes perdeu a sanfona na lagoa. O tempo segue úmido. Quem achar a sanfona avise"`
   and find the head that looks at the owner. Exchange the owner: does the same head follow?

## References

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017. The transformer, scaled dot-product attention, several heads and the
  sines and cosines.
- BAHDANAU, D.; CHO, K.; BENGIO, Y. Neural Machine Translation by Jointly Learning to Align and Translate. arXiv, 2014. Attention
  before the transformer.
- BA, J. L.; KIROS, J. R.; HINTON, G. E. Layer Normalization. arXiv, 2016.
- XIONG, R. et al. On Layer Normalization in the Transformer Architecture. arXiv, 2020. Why to normalise before.
- HE, K.; ZHANG, X.; REN, S.; SUN, J. Deep Residual Learning for Image Recognition. CVPR, 770–778, 2016. Residual connections.
- HENDRYCKS, D.; GIMPEL, K. Gaussian Error Linear Units (GELUs). arXiv, 2016.
- PRESS, O.; WOLF, L. Using the Output Embedding to Improve Language Models. EACL, 157–163, 2017. Weight tying.
- LOSHCHILOV, I.; HUTTER, F. Decoupled Weight Decay Regularization. arXiv, 2017. AdamW.
- FAN, A.; LEWIS, M.; DAUPHIN, Y. Hierarchical Neural Story Generation. ACL, 889–898, 2018. Top-k sampling.
- POPE, R. et al. Efficiently Scaling Transformer Inference. arXiv, 2022. What generation costs in large models.
- JAIN, S.; WALLACE, B. C. Attention is not Explanation. NAACL, 3543–3556, 2019; and WIEGREFFE, S.; PINTER, Y. Attention is not
  not Explanation. EMNLP-IJCNLP, 11–20, 2019. What a map of weights does and does not say.
- BROWN, T. B. et al. Language Models are Few-Shot Learners. arXiv, 2020. GPT-3: its sizes and tasks from examples.
- KAPLAN, J. et al. Scaling Laws for Neural Language Models. arXiv, 2020; and HOFFMANN, J. et al. Training Compute-Optimal Large
  Language Models. arXiv, 2022. What size brings, and how much text it needs.
- WEI, J. et al. Finetuned Language Models Are Zero-Shot Learners. arXiv, 2021. From predicting text to following instructions.
- TOUVRON, H. et al. LLaMA: Open and Efficient Foundation Language Models. arXiv, 2023. The parts that later models exchanged.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
