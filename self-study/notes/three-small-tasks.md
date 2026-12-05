**English** · [Português](three-small-tasks.pt-BR.md)

# What copying, reversing and adding ask of a transformer

On real text nobody knows the right next word, and a model that does well may be doing anything. On a task with one right answer,
a model either has it or has not, and it is possible to say beforehand where it must look. This note takes three such tasks, works
out what each one needs, and uses them to ask three questions about transformers: what the positions are for, what happens with
inputs longer than those of the training, and what an attention map can tell.

**Before reading:** [Attention and transformers](attention-and-transformers.md).
**In this repository:** [copy, reverse and add](../nlp/sequence-tasks/README.md), whose tests check every number worked out in
this note.

## A task as a text

The model only knows how to go on with a text, so the question and the answer are one text, with a sign between them:

```text
copy     p a t o > p a t o .
reverse  p a t o > o t a p .
add      3 8 + 4 5 = 3 8 0 .      38 + 45 = 083, from the units on
```

**What is learned.** The letters of the question are random and nobody could predict them. They are read, but they have no target:
the loss counts only what comes after `>` or `=`. In the code, a target of -100 is a place that the loss skips.

**What is right.** An answer is right when every symbol is. This is severe: a model that gets 99% of the symbols right, each
independently of the others, gets $0.99^9 = 0.914$ of the answers of nine symbols.

**How it is tested.** To test, the model should write by itself, each symbol after the ones that it wrote before. With the best
symbol at each step there is a shortcut. If the first symbol is right, the second is written after the same text as in the right
answer, and so on; so the whole answer is right exactly when, reading the right answer, the best symbol is the right one at every
place. One pass over the example is enough. A test of this work compares both ways.

**What was not seen.** There are $26^2 = 676$ words of two letters, and the training draws almost a hundred thousand examples: it
would see all of them. A model that memorised the pairs would look right. So one input in eight, chosen by a hash of its letters,
never appears in the training, and only those are in the tests.

## Where to look

Call $n$ the length of the word. The letters are at the places $0$ to $n - 1$, the sign at $n$, and the symbol number $i$ of the
answer, counted from 0, is written at the place $n + i$.

| Task | What the place $n + i$ needs | Where it is |
|---|---|---|
| copy | the letter $i$ | $n$ places back |
| reverse | the letter $n - 1 - i$ | the two places add up to $2n - 1$ |
| add | the digits of the place $i$ from the right, and the carry | two places, and the past of the answer |

Both rules of the words depend on $n$. Place 5 writes the second letter of a word of four letters and the first one of a word of
five. Before it can look, a position has to find out which one it is, and that is also in the text: the sign is there to be found.

### Copy and reverse with sines, by hand

Attention compares vectors, so a place has to become a vector. Put the places on a circle, one step of $\theta$ each: the place
$j$ is $(\cos j\theta, \sin j\theta)$. The dot product of two places only depends on how far apart they are:

$$
\cos a\theta \cos b\theta + \sin a\theta \sin b\theta = \cos((a - b)\theta).
$$

A matrix can rotate a vector, so the query of the place $p$ can be the place $p - n$: the highest score is then $n$ places back. A
matrix can also mirror it, $p \mapsto 2n - 1 - p$: that is the reverse. With $n = 3$, a step of 45° and the scores multiplied by
10 before the softmax, the place $p = 4$, which writes the second letter, gets in both cases a query at the place 1:

| Key at the place | 0 | 1 | 2 | 3 (the sign) |
|---|---|---|---|---|
| score | 0.707 | 1 | 0.707 | 0 |
| weight | 0.048 | 0.903 | 0.048 | 0.000 |

One head, written by hand, copies words of three letters. For words of four the rotation is another, so the query has to depend on
$n$, which an earlier layer can find. One circle is also not enough: after a whole turn two places are at the same point, and the
sines of the transformer have many circles, from fast to slow. The table shows that the task is within reach of the formula. It
does not say that a trained model does it like this.

Sines are only one way to write a place. With a learned table, the model is free to choose the vectors.

### The addition

On paper the sum starts with the units, because each digit needs the carry of the one before. A model that writes from the left to
the right has to start with the digit that depends on all the others: in $999 + 1$ the first digit is a 1 because of the last
pair. Writing the answer backwards lets each symbol depend on few things. For the place $i$, with the digits $a_i$ and $b_i$ and
the carry $c_i$:

$$
s_i = (a_i + b_i + c_i) \bmod 10, \qquad c_{i+1} = 1 \text{ if } a_i + b_i + c_i \ge 10 \text{ and } 0 \text{ otherwise.}
$$

The carry is not in the text, and has to be worked out again. Nine is the only difficult case. If $a_{i-1} + b_{i-1}$ is 10 or
more there is a carry, if it is 8 or less there is none, and if it is 9 there is one exactly when the digit just written is 0. For
$38 + 45$:

| Place | digits | carry in | sum | written | carry out |
|---|---|---|---|---|---|
| units | 8 and 5 | 0 | 13 | 3 | 1 |
| tens | 3 and 4 | 1 | 8 | 8 | 0 |
| the last | | 0 | 0 | 0 | |

So a digit needs two digits of its place, two of the place before and the last symbol written: five positions, for numbers of any
length.

## Without positions

Attention does not see the order: shuffle the keys together with their values, and the answer is the same. One would expect a
model with no vector of positions not to tell `abc>` from `bca>`.

It is not quite so, because of the causal mask. Each place sees one symbol more than the place before. With equal scores, the sign
at the place $n$ has the weight $1/(p + 1)$ at the place $p$:

| $p$, for $n = 3$ | 3 | 4 | 5 | 6 |
|---|---|---|---|---|
| weight of the sign | 0.250 | 0.200 | 0.167 | 0.143 |

The weight says how far the sign is, and the next layer can read it. The differences get smaller and smaller, so this way of
counting is clear over short distances and dim over long ones. In the experiments of this repository a model without positions
learns short words and loses the long ones, and the published studies of language models without positions found the same source
of information.

## Longer than ever seen

A model trained on words of 2 to 8 letters and asked for 9 gets nothing right, with learned positions and with sines. With the
first kind it is easy to see why: the last places have a row in the table that no example has ever moved, and it is still the
random start. With sines every place has a vector, but the matrices that use them were fitted to the places of the training, and
nothing in the training asked them to be right beyond.

The model learned to copy words of 2 to 8 letters, and not to copy. Both fit every example that it saw.

## Reading the map

For these tasks it is known which position each answer needs, so a map of attention can be measured and not only looked at: for
each head, how much of the 100% of an answering position goes to the place that it needs, on average over many inputs.

The map says where the weights went. To learn whether the answer depends on it, change the model: set to zero what one head gives,
leave the rest as it was, and count the right answers again. This is an **ablation**. The two measures may disagree, in both
directions:

- a head may look at the right place, and the answers may survive without it, because another head carries the same letter;
- a head may look elsewhere and be indispensable, because it finds out which place the next layer should look at;
- several heads may share the work. In the models of this repository, each head of the first layer looks at the right letter for
  some symbols of the answer and nowhere near it for the others, and together they cover all of them: no head has the whole map.

An ablation has limits too. The rest of the model was trained with that head there, and gets numbers that it has never seen when
the head is silent. A fall means that the model as it was trained uses the head, and not that a model of this kind needs it. And
another seed gives the same accuracy with another division of the work.

## Luck

The same training with another seed starts from other weights and draws other examples, and may end elsewhere. One run says
little. Two habits help:

- **Look at each seed, not only at the mean.** In the addition of four digits, some seeds had every sum right and others one in
  ten. The mean of the two describes no model.
- **Know what zero failures mean.** If a check passes with 30 seeds out of 30, the chance of a failure may still be well above
  zero. With a chance $p$, all 30 pass with probability $(1 - p)^{30}$, and this is above 5% as long as $p$ is below 9.5%. The
  short form is the *rule of three*: after $m$ tries without a failure, the chance of one is below about $3/m$, here 10%.

## Common mistakes

- **Counting the question in the loss.** Most of the loss is then the randomness of the letters, and the curve looks as if nothing
  was learned.
- **Testing with inputs of the training.** Short inputs are few, and all of them appear.
- **Measuring symbols and reporting answers.** The second number is lower, and the longer the answer, the more.
- **Testing only the lengths of the training** and concluding that the model copies.
- **Choosing the head with the most beautiful map** and telling a story about it.
- **One seed.**

## Check yourself

1. For `copy` with a word of five letters, which place writes the last letter, and where does it look? And for `reverse`?
2. What are the scores of the table if the step is 90° instead of 45° and the keys are the places 0 to 5? What goes wrong?
3. Work out $57 + 48$ from the units on. Which carries can be read from the two digits alone?
4. A check passes with 100 seeds out of 100. What can be said of its chance of failing?
5. Run `./run self-study/nlp/sequence-tasks run maps "copy pato"`. Which heads can be switched off? Train with `--seed 1` and look
   again.

## References

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017. The sines and cosines, chosen because a shift is a product with a
  matrix.
- HAVIV, A. et al. Transformer Language Models without Positional Encodings Still Learn Positional Information. Findings of EMNLP,
  1382–1390, 2022. How the causal mask gives away the place.
- KAZEMNEJAD, A. et al. The Impact of Positional Encoding on Length Generalization in Transformers. arXiv, 2023. Inputs longer
  than those of the training.
- LEE, N. et al. Teaching Arithmetic to Small Transformers. arXiv, 2023. How the format of the examples changes what is learned.
- MICHEL, P.; LEVY, O.; NEUBIG, G. Are Sixteen Heads Really Better than One? arXiv, 2019. Heads that can be taken away.
- JAIN, S.; WALLACE, B. C. Attention is not Explanation. NAACL, 3543–3556, 2019; and WIEGREFFE, S.; PINTER, Y. Attention is not
  not Explanation. EMNLP-IJCNLP, 11–20, 2019.

Where and when each entry was checked is in the [self-study references](../../docs/references/self-study.md).
