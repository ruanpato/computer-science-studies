**English** · [Português](modular-arithmetic.pt-BR.md)

# Modular arithmetic, up to a small RSA

Keep only the remainder by $n$, and the whole numbers become a circle with $n$ places. Sums and products still work there, powers
are cheap however large the exponent is, and some products can be undone. These three facts make RSA, and this note goes from the
division of two numbers to a message that comes back.

**Before reading:** division with remainder, prime numbers, and
[proofs by induction](counting-and-recurrences.md#proofs-by-induction).
**In this repository:** [discrete-mathematics](../discrete-mathematics/README.md) has every function below and prints every number.
The note [RSA](../../security/notes/rsa.md) tells how the programs of [security/rsa](../../security/rsa/README.md) break a small
key, with the recursive form of Euclid's algorithm. The primes come from the
[Miller-Rabin test](../../probability-and-statistics/notes/randomised-algorithms.md).

$a \equiv b \pmod n$ says that $n$ divides $a - b$, so $a$ and $b$ have the same remainder by $n$. The remainder itself is
$a \bmod n$, from 0 to $n - 1$. If $a \equiv b$ and $c \equiv d$, then $a + c \equiv b + d$ and $ac \equiv bd$, because
$ac - bd = a(c - d) + d(a - b)$. So it makes no difference if the remainder is taken after each operation or only at the end.

## Euclid's algorithm

### How it works

With $a = qb + r$, whatever divides $b$ and $r$ divides $a$, and whatever divides $a$ and $b$ divides $r = a - qb$. The pairs
$(a, b)$ and $(b, r)$ have the same common divisors, so

$$
\gcd(a, b) = \gcd(b, a \bmod b), \qquad \gcd(a, 0) = a .
$$

The second number goes down at each step and never passes zero, so the algorithm ends.

### The combination

The greatest common divisor is also a sum $xa + yb$, with $x$ and $y$ whole numbers, perhaps negative. Write a row for each number,
with the $x$ and the $y$ that make it. The first two rows are $a = 1a + 0b$ and $b = 0a + 1b$. Each new row is the one two above
minus $q$ times the one above, in the three columns. If two rows are true equations, their difference is one too, so by induction
all of them are.

### Worked example

$\gcd(240, 46)$, as `gcd 240 46` prints it. The quotient of a row divides the value above by this one:

| Value | Quotient | $x$ | $y$ | Check |
|---:|---:|---:|---:|---|
| 240 | | 1 | 0 | |
| 46 | 5 | 0 | 1 | |
| 10 | 4 | 1 | −5 | $240 - 5 \cdot 46$ |
| 6 | 1 | −4 | 21 | $46 - 4 \cdot 10$ |
| 4 | 1 | 5 | −26 | $10 - 6$ |
| 2 | 2 | −9 | 47 | $-9 \cdot 240 + 47 \cdot 46 = -2160 + 2162$ |
| 0 | | 23 | −120 | $4 - 2 \cdot 2$ |

The last value above zero is the gcd, 2. The row of zero has $46/2$ and $240/2$, up to the signs.

### Cost

How small can $a > b$ be, when the algorithm takes $k$ divisions? At least $F_{k+2}$ and $F_{k+1}$, two neighbours of the Fibonacci
sequence. By induction on $k$:

- one division needs $b \ge 1 = F_2$ and $a \ge 2 = F_3$;
- suppose it is true for $k$, and let $(a, b)$ take $k + 1$. After the first division, $(b, r)$ takes $k$, with $b > r$, so
  $b \ge F_{k+2}$ and $r \ge F_{k+1}$. The quotient is at least 1, and $a \ge b + r \ge F_{k+3}$. ∎

Since $F_k$ grows like $1.618^k / \sqrt 5$, the number of divisions is at most about 4.8 for each decimal digit of $b$. A number
with 600 digits takes at most some 2,900.

### In the code

```python
rows = [Row(a, 1, 0), Row(b, 0, 1)]
while rows[-1].value:
    before, last = rows[-2:]
    q = before.value // last.value
    rows[-1] = last._replace(quotient=q)
    rows.append(Row(before.value - q * last.value, before.x - q * last.x, before.y - q * last.y))
```

It is `extended_rows` of [modular.py](../discrete-mathematics/discrete/modular.py). Only the last two rows are needed for the
answer, and the others are there to be shown.

## Inverses

An **inverse** of $a$ modulo $n$ is an $x$ with $ax \equiv 1$. It undoes the product: $(ma)x \equiv m$.

It exists exactly when $\gcd(a, n) = 1$:

- if the gcd is 1, the combination $xa + yn = 1$ says that $xa \equiv 1$;
- if $g > 1$ divides $a$ and $n$, it divides every $ax - kn$, and none of these is 1.

There is only one from 0 to $n - 1$: if $ax \equiv ay \equiv 1$, then $x \equiv x(ay) = (ax)y \equiv y$.

**Worked example.** `inverse 17 3120` finds $-367 \cdot 17 + 2 \cdot 3120 = 1$. So the inverse is $-367 + 3120 = 2753$, and
$17 \cdot 2753 = 46{,}801 = 15 \cdot 3120 + 1$. The tests compare the function with every $x$, for each modulus up to 120.

## Powers

To compute $a^e \bmod n$, read the bits of $e$ from the highest one. Start with 1. For each bit, square the result, and multiply it
by $a$ when the bit is 1. Squaring doubles the exponent that was read so far and the product adds 1 to it, which is what writing one
more bit does to a binary number.

**Worked example.** $65^{17} \bmod 3233$, with $17 = 10001_2$ (`power 65 17 3233`):

| Bit | The exponent so far | Value | How |
|---:|---:|---:|---|
| 1 | 1 | 65 | |
| 0 | 2 | 992 | $65^2 = 4{,}225$ |
| 0 | 4 | 1,232 | $992^2$ |
| 0 | 8 | 1,547 | $1232^2$ |
| 1 | 17 | 2,790 | $1547^2 \cdot 65$ |

**Cost.** The first bit only copies $a$. Each of the others needs a square, and each other 1 a product: for $b$ bits with $w$ ones,
$b + w - 2$ products, never more than $2(b - 1)$. Here 5, and not 16. The
[note on RSA](../../security/notes/rsa.md#square-and-multiply) does the same from the lowest bit, with one more variable.

## The Chinese remainder theorem

**Statement.** If $\gcd(m, n) = 1$, then for every $r$ from 0 to $m - 1$ and every $s$ from 0 to $n - 1$ there is exactly one $x$
from 0 to $mn - 1$ with $x \equiv r \pmod m$ and $x \equiv s \pmod n$.

**Proof.** The numbers $x = r + mt$ are the ones that satisfy the first. The second one asks for $mt \equiv s - r \pmod n$, and $m$
has an inverse modulo $n$, so $`t = (s - r)\,m^{-1} \bmod n`$ works, and $x$ is at most $(m - 1) + m(n - 1) = mn - 1$. If two
numbers work, $m$ and $n$ both divide their difference. Without a common factor, $mn$ divides it too, and two different numbers from
0 to $mn - 1$ are closer than that. ∎

**Worked example.** The remainder by 61 is 4, and by 53 it is 12. From the second one, $x = 12 + 53t$, and
$53t \equiv 4 - 12 \pmod{61}$. The inverse of 53 modulo 61 is 38, because $53 \cdot 38 = 2{,}014 = 33 \cdot 61 + 1$. So
$t = -8 \cdot 38 \bmod 61 = 1$, and $x = 65$.

`remainder` joins any number of remainders, one at a time. The theorem says that a number below $mn$ and the pair of its remainders
are the same information, and the rest of this note uses it twice: for a proof, and for speed.

## RSA with small numbers

### The key

| Step | Function | Here |
|---|---|---|
| two different odd primes | `random_prime` of the Miller-Rabin test | $p = 61$, $q = 53$ |
| the modulus | | $n = pq = 3{,}233$ |
| its totient | | $\varphi = (p - 1)(q - 1) = 3{,}120$ |
| the public exponent, with no factor in common with $\varphi$ | `gcd` | $e = 17$ |
| the private exponent, the inverse of $e$ modulo $\varphi$ | `inverse` | $d = 2{,}753$ |

Everybody may know $n$ and $e$. The message is a number $m$ from 0 to $n - 1$. Anyone encrypts it with $c = m^e \bmod n$, and the
owner of $d$ decrypts with $c^d \bmod n$. With $m = 65$: $65^{17} \equiv 2{,}790$, and $2790^{2753} \equiv 65 \pmod{3233}$. It is
the case `textbook` of the tests of [security/rsa](../../security/rsa/README.md), and the program there gives the same message.

### Why the message comes back

**Fermat's little theorem.** If $p$ is prime and does not divide $a$, then $a^{p-1} \equiv 1 \pmod p$.

**Proof.** Multiply each of $1, 2, \dots, p - 1$ by $a$. No product is 0 modulo $p$, and no two are equal, because $a$ has an
inverse. So they are the same numbers in another order, and their products are equal: $`a^{p-1}\,(p - 1)! \equiv (p - 1)!`$. Each
factor of $(p - 1)!$ has an inverse, and what is left is $a^{p-1} \equiv 1$. ∎

**Theorem.** If $ed \equiv 1 \pmod{(p-1)(q-1)}$, then $m^{ed} \equiv m \pmod{pq}$ for *every* $m$.

**Proof.** Write $ed = 1 + k(p - 1)(q - 1)$, and look at it modulo $p$. If $p$ divides $m$, both sides are 0. If not,

$$
m^{ed} = m \cdot \left(m^{p-1}\right)^{k(q-1)} \equiv m \cdot 1 = m \pmod p .
$$

Modulo $q$ it is the same. So $m^{ed}$ and $m$ have the same two remainders, and by the Chinese remainder theorem they are the same
modulo $pq$. ∎

The two primes have to be different: modulo $p^2$ the last line fails, and the square root of $n$ gives $p$ away. The demo sends all
the 3,233 messages of this key and back, and the tests do it for every pair of primes from 3 to 23. The multiples of $p$ and of $q$
are among them.

### Half of the size, a quarter of the work

The owner of the key knows $p$ and $q$, and can compute the two remainders of $m$ apart:

```mermaid
flowchart LR
    C["c = 2790"] --> P["c mod 61 = 45"]
    C --> Q["c mod 53 = 34"]
    P --> MP["45^53 mod 61 = 4"]
    Q --> MQ["34^49 mod 53 = 12"]
    MP --> H["h = (4 − 12) · 38 mod 61 = 1"]
    MQ --> H
    H --> M["m = 12 + 1 · 53 = 65"]
    MQ --> M
```

By Fermat's theorem, the exponents matter only modulo $p - 1$ and $q - 1$: $2753 \bmod 60 = 53$ and $2753 \bmod 52 = 49$. The last
step is the Chinese remainder theorem, as in the example above, with $q^{-1} \bmod p = 38$ computed once and kept with the key:

```math
m_p = c^{\,d \bmod (p-1)} \bmod p, \quad m_q = c^{\,d \bmod (q-1)} \bmod q, \quad h = (m_p - m_q)\, q^{-1} \bmod p, \quad m = m_q + hq .
```

**Cost.** With primes of $b$ bits, the direct way makes about $2b$ squares of numbers with $2b$ bits. The halves make twice $b$
squares of numbers with $b$ bits: as many products, each with half the digits on both sides. When the product of two numbers costs
the square of their size, as on paper, it is a quarter of the work. For this key there are 15 products both ways, and
$15 \cdot 12^2 = 2{,}160$ against $15 \cdot 6^2 = 540$. The work counts products and does not time them.

## What is missing

This RSA teaches, and protects nothing. What a real one has, and this one does not:

- **Size.** Trial division finds $3{,}233 = 53 \cdot 61$ at once, and from there `broken` makes the private key as the owner did. A
  modulus in use has 2,048 bits or more, and the primes here stop at 24.
- **Padding.** The same message always gives the same ciphertext. Whoever guesses the message encrypts the guess with the public key
  and compares. Padding mixes random bytes with the message before the power.
- **Protection of the products.** $(m_1 m_2)^e = m_1^e m_2^e$. With the key above, 6 encrypts to 824 and 7 to 2,369. The product
  $824 \cdot 2369 \bmod 3233 = 2{,}557$ decrypts to 42, which nobody encrypted. The padding has a structure that a product destroys,
  and the decryption checks it.
- **A message that is not too small.** With $e = 3$ and $m^3 < n$, the remainder does nothing, and the cube root of $c$ is the
  message. `make_key` takes the smallest $e$ that works, which is often 3.
- **Primes that are far from each other.** If $p$ and $q$ are close, $n$ is a square minus a small square:
  $100{,}160{,}063 = 10{,}008^2 - 1^2 = 10{,}007 \cdot 10{,}009$, found at the first try.
- **Random numbers that nobody can guess.** With a seed, `rsa --random` uses the generator of Python, which is for simulations.
  Without one it asks the operating system.
- **Time that tells nothing.** The power does one product more for each 1 in $d$, so the time, or the energy, of a decryption says
  something about the key.
- **A check of the result.** If one of the halves goes wrong, by a fault in the machine, the wrong message gives the key away. With
  $m_p = 5$ in the place of 4, the halves give $m' = 2{,}079$. It is still right modulo $q$ and wrong modulo $p$, so
  $\gcd((m')^{17} - 2790, 3233) = 53$ is the secret prime $q$.

RFC 8017 defines the paddings and the form of the keys. For anything that matters, use a library that others have examined.

## Common mistakes

- **A negative remainder.** The combination often has a negative $x$, as $-367$ above. In Python `%` gives a number from 0 to
  $n - 1$, and in C it keeps the sign.
- **An inverse that does not exist.** Without a check that the gcd is 1, the algorithm still ends with some $x$, and $ax$ is the
  gcd.
- **Dividing modulo $n$.** From $6 \cdot 3 \equiv 6 \cdot 8 \pmod{15}$ it does not follow that $3 \equiv 8$. Only what has an
  inverse may be cut from both sides.
- **The exponent modulo $n$.** Exponents go around modulo $\varphi(n)$, or modulo $p - 1$ for a prime, and not modulo $n$.
- **The order of the halves.** $q^{-1} \bmod p$ goes with $m = m_q + hq$. With $p$ and $q$ exchanged in only one of the places, the
  message is wrong.

## Check yourself

1. What are the gcd of 89 and 55 and the number of divisions, and why are these two the worst of their size? (1, with 9 divisions.
   They are $F_{11}$ and $F_{10}$.)
2. Which numbers have an inverse modulo 12? (1, 5, 7 and 11, and each one is its own.)
3. Which number below 120 has the remainders 2, 3 and 7 by 3, 5 and 8? (23.)
4. Make the key of $p = 5$, $q = 11$ with the smallest $e$, and send $m = 9$. Try `rsa --p 5 --q 11 --message 9`. ($e = 3$, $d = 27$
   and $c = 14$.)
5. How many products does the exponent $65{,}537 = 2^{16} + 1$ take, and how many does one with 17 bits take in the worst case? (16 +
   1 = 17, and 32.)
6. Two of your friends use keys with a prime in common, $n_1 = pq_1$ and $n_2 = pq_2$. What does a fox do with the two public keys?
   (It computes $\gcd(n_1, n_2) = p$.)

## References

- ROSEN, K. H. Matemática discreta e suas aplicações. 6. ed. McGraw-Hill, 2009. Divisibility, Euclid, congruences, the Chinese
  remainder theorem and RSA.
- LIPSCHUTZ, S.; LIPSON, M. Matemática discreta. 2. ed. Bookman, 2004. Properties of the integers and congruences, with solved
  problems.
- GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. Matemática concreta: fundamentos para a ciência da computação. 2. ed. LTC, 1995. Number
  theory, with the same notation of remainders.
- RIVEST, R. L.; SHAMIR, A.; ADLEMAN, L. A method for obtaining digital signatures and public-key cryptosystems. Communications of
  the ACM, 21(2), 120-126, 1978. RSA, by its authors.
- GARNER, H. L. The residue number system. IRE Transactions on Electronic Computers, EC-8(2), 140-147, 1959. Arithmetic with the
  remainders, and the way back to the number.
- QUISQUATER, J.-J.; COUVREUR, C. Fast decipherment algorithm for RSA public-key cryptosystem. Electronics Letters, 18(21), 905-907, 1982.
  The decryption in halves.
- BONEH, D.; DEMILLO, R. A.; LIPTON, R. J. On the importance of checking cryptographic protocols for faults. Advances in Cryptology,
  EUROCRYPT '97, 37-51, 1997. What a wrong half gives away.
- RFC 8017. PKCS #1: RSA cryptography specifications version 2.2. 2016. The paddings and the numbers of a private key.

Where and when each entry was checked is in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
