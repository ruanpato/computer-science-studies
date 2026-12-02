**English** · [Português](substitution-cipher.pt-BR.md)

# The substitution cipher

A monoalphabetic substitution cipher replaces each letter of a message with another one, always the same. It
is one of the oldest ways to write a secret, it has more keys than anyone could try, and it is still weak.
This note explains the key as a permutation, encryption and decryption as a permutation and its inverse, how
many keys there are, and what the cipher does not hide.

**Before reading:** functions and their inverses; factorials.
**In this repository:** [Huffman coding and a substitution cipher](../huffman-and-substitution/README.md), and
[the attack on it](../breaking-substitution/README.md).

## The key is a permutation

Let $A$ be the alphabet, here the 26 letters from a to z. A **key** is a permutation $\pi$ of $A$: a function
that gives each letter another letter of $A$ (or itself), without giving the same one twice. It is written as
a second row under the alphabet:

```text
plain   a b c d e f g h i j k l m n o p q r s t u v w x y z
cipher  p a m o n h b c d e f g i j k l q r s t u v w x y z
```

The second row alone is the key: `pamonhbcdefgijklqrstuvwxyz`. It is valid when it has each letter of the
alphabet exactly once. If a letter appeared twice, two letters of the message would become the same one, and
nobody could tell them apart when decrypting.

### How it works

To encrypt, apply $\pi$ to each letter; to decrypt, apply the inverse $\pi^{-1}$, which reads the table from
the second row to the first:

$$
c_i = \pi(m_i), \qquad m_i = \pi^{-1}(c_i) = \pi^{-1}(\pi(m_i)).
$$

### Worked example

With the key above, the message "Esconda a pamonha":

| Plain | E | s | c | o | n | d | a | a | p | a | m | o | n | h | a |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cipher | N | s | m | k | j | o | p | p | l | p | i | k | j | c | p |

The result is "Nsmkjop p lpikjcp". To decrypt, look for each letter in the second row: N is under e, s is
under s, m is under c.

### Keys from a word

A shuffled alphabet is hard to remember. The classical way out is a keyword: its letters first, each of them
once, and then the rest of the alphabet in order. The key above comes from *pamonha*. It is easy to remember,
and weaker: from q to z each letter becomes itself. The s of the example stayed an s.

### Drawing a key

To draw one of all the permutations with the same chance, the Fisher-Yates shuffle goes from the last position
to the first, and exchanges each one with a position drawn among those not yet fixed, itself included. The
numbers of a real key have to come from the random source of the operating system. A generator with a seed
repeats the same key, which is good for tests and bad for secrets.

## The number of keys

There are 26 choices for the letter that replaces a, 25 for b, and so on:

$$
26! \approx 4.03 \cdot 10^{26} \approx 2^{88.4}.
$$

Trying a billion keys per second, all of them would take more than 12 billion years. By this number alone, the
cipher would be fine. But nobody has to try all the keys: a guess for one letter can be checked without
knowing the other 25, and the text itself suggests the guesses. **Many keys are necessary, and not enough.**

Encrypting twice does not help either. With the keys $\pi_1$ and $\pi_2$, the result is $\pi_2(\pi_1(m))$, and
the composition of two permutations is another permutation: one key would do the same.

## What the cipher does not hide

Every e of the message becomes the same letter. So the number of times that $\pi(x)$ appears in the ciphertext
is the number of times that $x$ appears in the message:

$$
\mathrm{count}_c(\pi(x)) = \mathrm{count}_m(x).
$$

The names of the letters change, and the list of counts does not. The same goes for pairs of letters, for
repeated words, for doubled letters as in *carro*, and for the length of each word when the spaces are kept.

A consequence that can be measured: the size of a Huffman code depends only on the list of counts (see
[Huffman coding](huffman-coding.md)), so a text and its ciphertext compress to the same number of bytes. The
last scene of the demo of the work shows it. How to use these counts to find the key is in [Frequency
analysis](frequency-analysis.md).

### Characters outside the alphabet

A cipher over 26 letters has to decide what to do with the rest, and each choice gives something away or loses
something:

| Choice | "Não há pão às 7h." | What happens |
|---|---|---|
| keep | `Jãk cá lãk às 7c.` | the original comes back, and ã, á and à show their letters |
| strip the accents | `Jpk cp lpk ps 7c.` | no accent is left to help, and decrypting gives "Nao ha pao as 7h." |
| only letters, in groups of five | `JPKCP LPKPS C` | the words disappear too; the reader has to find the spaces again |
| a larger alphabet, with the accented letters | depends on the key | the original comes back, and the accents are hidden like any letter |

### In the code

`Key` in [`substitution.py`](../huffman-and-substitution/coding/substitution.py) checks the permutation when
it is made and builds the two tables, one for $\pi$ and one for $\pi^{-1}$, with the capitals next to the
small letters:

```python
def _table(source: str, target: str) -> dict[int, str]:
    return {
        ord(case(a)): case(b)
        for a, b in zip(source, target, strict=True)
        for case in (str.lower, str.upper)
    }
```

Encryption is `text.translate(table)`: one look-up per character, linear in the size of the text.

## Common mistakes

- **Counting only the keys.** A key space of $2^{88}$ says nothing about attacks that do not try every key.
- **Accepting a key with a repeated letter.** It encrypts without any error, and the message is lost. Check
  that the key is a permutation before using it.
- **Inverting by encrypting again.** It only works when $\pi$ is its own inverse, as when the letters are
  exchanged in pairs.
- **Encrypting the letters and forgetting the rest.** Spaces, accents, capitals and signs that stay in place
  are clues.
- **Using it for a real secret.** It is a cipher to learn from; real ones come from a library, not from code
  of one's own.

## Check yourself

1. With the key of *pamonha*, decrypt `Mpldvprp` by hand, and check with
   `./run security/huffman-and-substitution run decrypt --text Mpldvprp --key pamonhbcdefgijklqrstuvwxyz`.
   (Answer: Capivara.)
2. Write the inverse of the permutation $a \to b$, $b \to c$, $c \to a$ of a three-letter alphabet. How many
   times do you have to encrypt to get the message back?
3. How many keys are there for an alphabet of 3 letters? In how many of them does no letter stay in place?
4. Why do two letters of the ciphertext never stand for the same letter of the message?
5. A text of 2,000 letters, with its spaces, was encrypted. Which letter would you look for in the words of
   one letter, in Portuguese?

## References

- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.
  Simple substitution as a secrecy system, the product of two ciphers, and how much text a solution needs.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall, 2008.
  A textbook on cryptography in Portuguese.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
