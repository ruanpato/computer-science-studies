**English** · [Português](README.pt-BR.md)

# Attention and a small transformer from scratch

A language model in the shape of GPT, small enough to train on a laptop and to read in one sitting. Attention is written first in
NumPy and then in PyTorch, with no layer of the library but the linear ones, and a model of 2.2 million parameters learns from
eight novels of Machado de Assis. It goes on with a text, shows where each head looks, and is measured beside the n-grams of this
area: on a novel that it did not read, it spends 1.88 bits per character, and the best 4-gram 1.94.

| | |
|---|---|
| Area | [Self-study](../../README.md), natural language processing |
| Language and tools | Python 3.12 or newer with NumPy and PyTorch; matplotlib for the charts; the subwords of the [tokenizer](../bpe-tokenizer/README.md) and the Kneser-Ney models of the [n-grams](../ngram-models/README.md); ruff; unittest |
| Runs in | `python` |

It is written in Python because the tokenizer and the n-gram models that it reuses are Python packages, and PyTorch takes the
derivatives.

## What it asks

A study of what is inside a language model, with the attention written by hand.

- choose a short text with a clear licence and fetch it with a script that checks its checksum;
- write scaled dot-product attention and attention with several heads and a causal mask, in NumPy and in PyTorch, without the
  transformer of the library;
- build the block of a decoder from attention, a feed-forward network, residual sums and layer normalisation, with embeddings of
  tokens and of positions, for subwords and for characters;
- train on the text and draw the losses of the training and of the validation;
- generate text with a temperature and with top-k;
- show that no position sees a later one, that the attention is that of the library, and that the loss falls with a fixed seed;
- explain each part with its formula, and what separates this model from the large ones.

## How to run

### The text

The text is the ten novels of Joaquim Maria Machado de Assis (1839–1908), in the corpus `machado` of the [data of
NLTK](https://www.nltk.org/nltk_data/), whose record gives the licence "Public Domain". It is not in the repository: fetch it
once, from the root, with the script that checks its SHA-256 (see [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py machado
```

With Python 3.11 or newer, `python3 tools/fetch_dataset.py` works the same way. Eight novels teach, one chooses the weights to
keep (*Casa Velha*) and one measures at the end (*Memorial de Aires*). The spelling is the one of the edition. The other text,
`--corpus village`, is invented by [village.py](transformer/village.py) and needs no file: the lost and found of the radio of Vila
Marreca, where the end of each bulletin repeats the thing and the owner of its beginning. The demo and the tests use it.

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run self-study/nlp/transformer test                                    # ruff and the 72 tests
./run self-study/nlp/transformer demo                                    # seven scenes, each checked, without the dataset
./run self-study/nlp/transformer run train                               # subwords of the novels, about an hour
./run self-study/nlp/transformer run train --tokens characters           # characters, about 25 minutes
./run self-study/nlp/transformer run                                     # a prompt that goes on with what is typed
./run self-study/nlp/transformer run generate --top-k 40 "Capitu"        # one text
./run self-study/nlp/transformer run attention --layer 1 --head 4 "— Capitu, disse Bentinho"   # a map
./run self-study/nlp/transformer run compare                             # both models beside the n-grams
./run self-study/nlp/transformer run time                                # with and without the cache
./run self-study/nlp/transformer run plot                                # the losses and the maps, in build/plots/
./run self-study/nlp/transformer shell                                   # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Every command but `demo` takes `--corpus village`, which trains
its model on the spot in less than a minute, and all but `compare` take `--tokens characters`. `generate` and the prompt take
`--temperature`, `--top-k`, `--length` and `--seed`, and `train` takes the settings: `--steps`, `--batch`, `--context`, `--width`,
`--heads`, `--layers`, `--vocabulary`, `--dropout`, `--rate` and `--seed`. `--no-color` (before the command) or the `NO_COLOR`
variable turns the colours off, and `python -m transformer --help` lists the commands.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer and `pip install numpy torch`; `pip install matplotlib` for the charts and the tests; ruff for the format and lint checks; the whole repository, because the tokenizer and the n-grams are in other folders | `python3 -m transformer`, `python3 -m transformer demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project --with numpy --with torch python -m transformer demo` and `uv run --no-project --with numpy --with torch --with matplotlib python -m unittest discover -s tests -v` |

The tests and every command of this README ran in the container (Python 3.14.10, NumPy 2.5.5, PyTorch 2.15.0 for the processor,
ruff 0.17.6). Nothing was run natively: the Windows machine of this work has Python only through `uv`, without PyTorch.

### Example

The prompt and `generate` go on with what they get. `■` is the end of a text, which the model also sees before the first token,
and `␣` is a space. In the map, a head of the first layer that joins the pieces of a word: `inho` looks at `ent`, and `ent` at
`␣B`.

```text
$ ./run self-study/nlp/transformer run generate --top-k 10 --temperature 0.5 --length 60 --seed 3 "— Não me diga isso"
— Não me diga isso?
— Queres?
— Não é preciso. E querer?
— Não, não!
— Não sei.
— Amanhã, eu, que me peço de mim, e não quero ver que me não.
— Pois não.
— Porque

$ ./run self-study/nlp/transformer run attention --layer 1 --head 4 "— Capitu, disse Bentinho"
Each row shares 100% among the columns: ░ from 5%, ▒ from 20%, ▓ from 40%, █ from 70%.

layer 1, head 4
           0         5
  0       ■██
  1       —▒▒██
  2 ␣Capitu░░██░░
  3       ,░░▒▒▓▓░░
  4  ␣disse  ▒▒▒▒▒▒░░
  5      ␣B  ▒▒▒▒▒▒░░░░
  6     ent░░  ░░    ▓▓░░
  7    inho    ░░  ░░░░▓▓
the last position looks at 60% on 'ent' (6), 14% on '␣B' (5), 6% on '␣disse' (4)
```

## Results

All of it with the seed 0, on four threads of a 13th-generation Intel i7 laptop that was also doing other things, so the times are
only an order of size.

### On the novels of Machado de Assis

| | subwords | characters |
|---|---:|---:|
| vocabulary | 2,048 | 124 |
| context | 128 tokens | 128 characters |
| layers, heads, width | 4, 6, 192 | 4, 6, 192 |
| parameters | 2,194,560 | 1,825,152 |
| dropout | 0.2 | 0.1 |
| tokens of the training text | 860,325 | 2,646,097 |
| tokens read in 4,000 steps of 32 windows | 16.4 million | 16.4 million |
| time | 61 minutes | 25 minutes |
| lowest validation loss | 3.684 | 1.241 |
| loss on the test novel | 4.018 | 1.323 |
| **bits per character on the test novel** | **1.882** | **1.908** |

The machine was busier during the training of the subwords, so the two times do not compare the models. `run train` prints both
curves, here for the subwords:

```text
  training    █▆▅▄▄▃▃▃▂▂▂▂▂▂▁▁▁▁▁▁
  validation  ▆▅▄▄▃▃▃▂▂▂▂▂▂▂▂▂▂▂▂▂
  step    200   training 5.5817   validation 4.8698
  step  3,800   training 3.5624   validation 3.6836   kept
  step  4,000   training 3.5471   validation 3.6844
  test: 4.0183 nats per token, 1.882 bits per character
```

The validation loss stopped falling at the last steps, where the rate of learning is a tenth of its highest. With the dropout off,
the subword model gives its own training text 3.352 nats per token and the validation novel 3.684. So it knows the novels that it
read better than others, and it does not know them by heart. The characters are the same story, with 1.198 and 1.241. The test
novel is harder than the validation one for both. `run plot` draws both losses.

### Beside the n-grams

The Kneser-Ney models of [ngram-models](../ngram-models/README.md) learned from the same tokens, and their discount was the best
of three on the validation novel:

```text
$ ./run self-study/nlp/transformer run compare
The test part of the novels of Machado de Assis

model                 tokens                   perplexity  bits per character
3-gram                124 characters                 7.12               2.832
5-gram                124 characters                 4.33               2.113
7-gram                124 characters                 3.94               1.980
transformer           124 characters                 3.75               1.908
2-gram                2,048 subwords                94.88               2.132
3-gram                2,048 subwords                64.03               1.948
4-gram                2,048 subwords                62.34               1.935
transformer           2,048 subwords                55.61               1.882
```

A perplexity per token only compares models with the same tokens. The last column compares them all, because it shares the
surprise of the same text among the same characters. The transformer is the best of each group, and by little: 0.053 bits per
character below the 4-gram of subwords, and 0.072 below the 7-gram of characters. With eight novels, a table of counts with good
smoothing comes close. What the n-gram cannot do is cross a distance, and that shows in the village (below) more than in an
average over a novel, where most of the next characters depend on the last few. The subwords do better than the characters for
every model: each token has more text behind it.

### What it writes

Three texts from the same beginning, not chosen, with `generate --top-k 40 --length 120 --count 3 --seed 1 "Capitu"`:

```text
-- seed 1
Capitu foi uma idéia de Virgília. D. Plácida, por que ele, sem arrancar o espírito de Luís Alves, se a fosse propósito de um aspecto, e um região de alheio, não decerto, nem de todos os que lhe fez, e os mesmos gabinetes, como se podia vir, para ele, declarou a porta dos bens de uma capolotalha de um canto de cavalo, que lhe pareceu-lhe o último e o próprio. Foi uma das belez
-- seed 2
Capitu ficou a olhar para a mesa que tinha. A declaração da promessa, não tinha nenhum aventura, nem a revolução de Luís Garcia, mas o coração parecia-lhe a sua mãe.
— Deixe-me bem, disse ele.
— Decerto.
Uma vez que a enteada ia pensando com as palavras do seu secreto.
— Antes de lhe maneiras? perguntou ela; a voz de Estácio, depois de alguns instantes de silêncio, — continuou Félix.
— Não lhe disse ele; eu
-- seed 3
Capitu foi a mais tarde que o nosso amigo lhe dera. Eles, um dos três ou três, outras, em que os sonhos davam os olhos, as mesmas pessoas que iam de um e outro, e os olhos de ambos. A dor do pai era ainda não a mesma, mas, por outra parte de lhe dar-lhe mais feita, como um sentimento de uma mulher, uma das mãos, e no crime, que, e a dedinha, e o outro lado, quando eu a minha mãe se me dissesse: 'Te a
```

The words are nearly all words, the verbs mostly agree with their subjects, dialogues open with a dash and go on with "disse ele",
and the names come from the novels. No sentence knows where it is going, the characters of different books meet, and there are
words that do not exist. A lower temperature gives cleaner and duller text: it repeats the commonest turns of the author.

### Where it looks

In the village the right place to look is known, and one head of the first layer finds it: at `avise`, the word before the owner,
it puts 99% of its weight on the owner of the beginning, 31 tokens back. On the 40 test bulletins the transformer names the owner
40 times and the 4-gram 3, with eight owners to choose from. The demo prints this map.

In the novels there is no such place, and the maps are harder to read. On the first 48 tokens of the test novel, most heads of the
first layer spread their weight over everything before, with little difference, and one joins the pieces of a word. In the third
and fourth layers there are vertical stripes: many positions in a row look at the same earlier token, until another one takes its
place. That is what the maps say; [the concept note](../../notes/attention-and-transformers.md#reading-an-attention-map) explains
what they do not.

### The cache

Without the cache, each new token passes the whole text through the model again. With it, the keys and values of the past are
kept:

```text
$ ./run self-study/nlp/transformer run time
4 layers of 6 heads, width 192, context 128, 2,048 subwords, 2,194,560 parameters
median of 5 runs, 4 threads

 tokens   without cache   with cache   ratio
     32          0.04 s       0.03 s    1.4x
     64          0.09 s       0.05 s    1.7x
    127          0.26 s       0.13 s    1.9x
    256          0.61 s       0.22 s    2.8x

The text was the same with and without it.
```

For 127 tokens the cache reads 127 positions and the rest reads $127 \cdot 128 / 2 = 8128$, 64 times more, and the gain is far
from that: for so small a model most of the time of a step is fixed, and a pass over 100 positions costs little more than one over
a single position. When the text outgrows the context, the window moves half a context at a time, and each move computes the cache
again. The times change from run to run on a busy machine; the text does not.

## Concepts

- **Attention.** Each position asks with a query, is found by a key and gives a value: $\mathrm{softmax}(QK^{\top}/\sqrt{d}) V$.
  The division keeps the scores at the same size for any width.
- **The causal mask.** The scores of the later positions become $-\infty$ before the softmax, so a text of $t$ tokens trains $t$
  predictions at once and none sees its answer.
- **Several heads.** The width is cut into slices, and each one makes its own choice.
- **Position.** The formula does not see the order, so a vector of the place is added to that of the token.
- **The block.** $x + \mathrm{attention}(\mathrm{norm}(x))$, and then the same with a feed-forward network. Each part adds to the
  vector and none replaces it.
- **Training.** Cross-entropy of the next token, AdamW, a rate that rises and then falls, and the weights of the lowest validation
  loss.
- **Generation.** A temperature that sharpens or flattens the distribution, the $k$ best tokens, and a cache of keys and values.
- **Bits per character.** The surprise of the whole text shared among its characters, to compare different vocabularies.

The full explanation, with worked examples, the count of the parameters and what separates this model from the large ones, is in
[Attention and transformers](../../notes/attention-and-transformers.md).

## The model, for other works

[model.py](transformer/model.py) knows nothing about text, and [training.py](transformer/training.py) takes its batches from a
function. Another work can train the same model on sequences of its own, as [three small tasks](../sequence-tasks/README.md) does:

```python
import sys

sys.path.insert(0, "/work/self-study/nlp/transformer")
from transformer.model import Config, Transformer
from transformer.training import Settings, fit

model = Transformer(Config(vocabulary=28, context=25, width=64, heads=4, layers=2))
run = fit(model, draw, Settings(steps=1500))  # draw(generator) gives ids and targets
model(ids)  # the scores of every next token: (batch, t, vocabulary)
model.attention_maps(ids)  # (layers, batch, heads, t, t)
```

`Config(positions=...)` is `learned`, `sinusoidal` or `none`, and a target of -100 is not part of the loss.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 72 tests of
`tests/` with unittest, each named after what it shows:

- `test_attention.py`: attention against the double loop of its definition; NumPy and PyTorch against
  `scaled_dot_product_attention` and `nn.MultiheadAttention`, with the same weights;
- `test_model.py`: a later token never changes an earlier output; the model against one made of the layers of the library;
  gradients against finite differences; the parameters counted by hand; the cache against the whole text; and one layer without
  positions, which sees a bag of tokens;
- `test_training.py`: the loss falls with a fixed seed and a planted rule is learned; the same seed repeats the training; the
  rate, the decay and the weights that are kept;
- `test_generation.py`: temperature and top-k by hand, the frequencies of 3,000 draws, and the same text with and without the
  cache;
- `test_evaluation.py`: every token measured once, and the n-grams with the same tokens and characters as the transformer;
- `test_tokens.py` and `test_corpora.py`: the texts that come back exactly, the bulletins, and the novels without the lines of the
  edition, which only run when they have been fetched;
- `test_note.py`: every number of the worked examples of the concept note;
- `test_cli.py`: the interface from end to end, the prompt with lines piped in, the maps, the charts, the messages and the demo.

```sh
./run self-study/nlp/transformer test
```

## Limitations

- **The text is the prose of one man of the nineteenth century**, with the opinions of his characters and of his time about
  enslaved people, women and the poor. The model imitates whatever is there. It does not know that a novel is fiction, and it
  answers no questions.
- One seed of each model was trained. How much the losses change with the seed was not measured.
- The number of steps, the rate and the dropout came from a few short tries on the validation novel, and not from a search.
- The character model sees 128 characters, about two lines, and the subword model about three times as many, so part of the
  difference between them is the context.
- The test part is one novel, of 280,996 characters with the end of the text. It says how the model does on this author, and not
  on Portuguese.
- The n-grams of the comparison are those of this area. A 7-gram of characters sees 6 characters, and longer ones were not tried,
  because the counts are Python dictionaries.
- Everything runs on the processor in 32-bit numbers. There is no mixed precision, no accumulation of gradients and no graphics
  card.
- Another computer may give other weights with the same seed, because the sums of PyTorch depend on the processor and on the
  number of threads.

## Beyond the assignment

- **Maps of the attention in the terminal and as SVG**: `run attention` and `run plot`.
- **The n-grams of the area on the same tokens**, with perplexity and bits per character: `run compare`.
- **A cache of keys and values**, with the time with and without it and a test that the text does not change: `run time`.
- **An invented text whose surprise is known**, with a dependency that no n-gram crosses: `--corpus village`.
- **Attention in NumPy**, compared with the one of PyTorch: [attention.py](transformer/attention.py).
- **A scripted demo** of seven scenes, each checked: `demo`.

## References

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017.
- BA, J. L.; KIROS, J. R.; HINTON, G. E. Layer Normalization. arXiv, 2016.
- XIONG, R. et al. On Layer Normalization in the Transformer Architecture. arXiv, 2020.
- HENDRYCKS, D.; GIMPEL, K. Gaussian Error Linear Units (GELUs). arXiv, 2016.
- PRESS, O.; WOLF, L. Using the Output Embedding to Improve Language Models. EACL, 157–163, 2017.
- LOSHCHILOV, I.; HUTTER, F. Decoupled Weight Decay Regularization. arXiv, 2017.
- FAN, A.; LEWIS, M.; DAUPHIN, Y. Hierarchical Neural Story Generation. ACL, 889–898, 2018.
- PyTorch documentation, `scaled_dot_product_attention`, `MultiheadAttention` and `AdamW`.

Where and when each entry was checked is in the [self-study references](../../../docs/references/self-study.md).
