**English** · [Português](rsa.pt-BR.md)

# RSA

RSA is a public-key cipher: anyone can encrypt with the public key $(n, e)$, and only the holder of the
private exponent $d$ can decrypt. This note explains how the keys are made, how encryption and decryption
work and why they undo each other, and why a small modulus gives the private key away, which is what the
programs of this area do.

**Before reading:** integer division and its remainder, $a \bmod n$; prime numbers; the greatest common
divisor, $\gcd(a, b)$.
**In this repository:** [breaking a small RSA key](../rsa/README.md), in C, and
[the same in JavaScript](../rsa/javascript/README.md). The [GPG tutorial](../free-theme-tutorial/tutorial/README.md)
signs commits with an Ed25519 key, which is public-key cryptography of another family.

## Key generation

Two secret primes make a public modulus; two exponents, one public and one private, undo each other
modulo a number that only someone who knows the primes can compute.

### How it works

1. Choose two distinct primes $p$ and $q$.
2. The modulus is $n = pq$.
3. Compute Euler's totient $\varphi(n) = (p - 1)(q - 1)$.
4. Choose the public exponent $e$, with $1 < e < \varphi(n)$ and $\gcd(e, \varphi(n)) = 1$.
5. Compute the private exponent $d = e^{-1} \bmod \varphi(n)$: the number in $[1, \varphi(n))$ with
   $e \cdot d \equiv 1 \pmod{\varphi(n)}$.

The public key is $(n, e)$. The private key is $d$; $p$, $q$ and $\varphi(n)$ must stay secret too,
because any of them gives $d$.

### Worked example

With $p = 11$ and $q = 13$:

- $n = 11 \cdot 13 = 143$;
- $\varphi(143) = 10 \cdot 12 = 120$;
- $e = 7$, since $\gcd(7, 120) = 1$;
- $d = 103$, since $7 \cdot 103 = 721 = 6 \cdot 120 + 1$.

This is the key of the case `two-digit-primes` of the tests.

### Euler's totient

$\varphi(n)$ counts the integers in $[1, n]$ that have no factor in common with $n$. For any $n$ with
distinct prime factors $p_1, \dots, p_k$,

$$
\varphi(n) = n \prod_{i=1}^{k} \left(1 - \frac{1}{p_i}\right),
$$

and for $n = pq$ this is $(p - 1)(q - 1)$: of the $pq$ numbers, the $q$ multiples of $p$ and the $p$
multiples of $q$ share a factor with $n$, and $pq$ itself was counted twice.

`calculate_phi` in [`rsa.c`](../rsa/rsa.c) applies the product one prime at a time. It tries
$i = 2, 3, \dots$ while $i^2 \le n$; when $i$ divides $n$, it divides $i$ out of $n$ and does
`result -= result / i`, which is $\text{result} \cdot (1 - 1/i)$. Whatever is left of $n$ above 1 at the
end is one last prime. For $n = 143$:

| $i$ | divides? | $n$ after | result |
|---|---|---|---|
| 2 to 10 | no | 143 | 143 |
| 11 | yes | 13 | $143 - 143/11 = 130$ |
| 12 | $12^2 > 13$: the loop stops | 13 | 130 |
| last prime 13 | | | $130 - 130/13 = 120$ |

### The extended Euclidean algorithm

Euclid's algorithm finds $\gcd(a, b)$ from $\gcd(a, b) = \gcd(b, a \bmod b)$ and $\gcd(a, 0) = a$. The
extended version also finds integers $x$ and $y$ with

$$
a x + b y = \gcd(a, b).
$$

With $a = e$ and $b = \varphi(n)$ the gcd is 1, so $e x \equiv 1 \pmod{\varphi(n)}$ and $`d = x \bmod
\varphi(n)`$.

```text
extended_gcd(a, b):
    if b = 0: return x = 1, y = 0                 # a·1 + 0·0 = a
    x1, y1 = extended_gcd(b, a mod b)             # b·x1 + (a mod b)·y1 = g
    return x = y1, y = x1 − ⌊a / b⌋ · y1          # since a mod b = a − ⌊a/b⌋·b
```

For $e = 7$ and $\varphi(n) = 120$, the calls go down to $(1, 0)$ and the answers come back up:

| Call $(a, b)$ | $\lfloor a/b \rfloor$ | $x$ | $y$ | Check: $ax + by$ |
|---|---|---|---|---|
| $(1, 0)$ | | 1 | 0 | $1$ |
| $(7, 1)$ | 7 | 0 | $1 - 7 \cdot 0 = 1$ | $0 + 1 = 1$ |
| $(120, 7)$ | 17 | 1 | $0 - 17 \cdot 1 = -17$ | $120 - 119 = 1$ |
| $(7, 120)$ | 0 | $-17$ | $1 - 0 \cdot (-17) = 1$ | $-119 + 120 = 1$ |

So $x = -17$, and $d = -17 \bmod 120 = 103$. In C and JavaScript `-17 % 120` is $-17$, which is why
`multiplicative_inverse` returns `(x % m + m) % m`.

### Cost

In Euclid's algorithm the larger number at least halves every two steps, so it takes
$O(\log \varphi(n))$ steps. The trial division of `calculate_phi` takes up to $\sqrt{n}$ steps; that is
the part that cannot scale, and the reason RSA is safe at all (see
[breaking a small key](#breaking-a-small-key)).

## Encryption and decryption

A message is a number $m$ with $0 \le m < n$. Encryption and decryption are the same operation, a modular
power, with the two exponents:

$$
c = m^e \bmod n, \qquad m = c^d \bmod n.
$$

```mermaid
sequenceDiagram
    participant A as Alice
    participant B as Bob
    B->>B: makes p, q, n, e, d; keeps d secret
    B->>A: public key (n, e) = (143, 7)
    A->>A: c = 42^7 mod 143 = 81
    A->>B: c = 81
    B->>B: m = 81^103 mod 143 = 42
```

### Why decryption undoes encryption

Since $e d \equiv 1 \pmod{\varphi(n)}$, there is an integer $k$ with $e d = 1 + k \varphi(n)$. Euler's
theorem says that $m^{\varphi(n)} \equiv 1 \pmod n$ when $\gcd(m, n) = 1$, so

$$
c^d \equiv \left(m^e\right)^d = m^{1 + k \varphi(n)} = m \cdot \left(m^{\varphi(n)}\right)^k \equiv m \cdot 1^k = m \pmod n.
$$

The result also holds when $m$ is a multiple of $p$ or of $q$, by the same argument modulo $p$ and modulo
$q$ separately. And since $e$ and $d$ play the same part, encrypting with $d$ and decrypting with $e$ works
too, which is how RSA signatures work: see [certificates and trust](certificates.md).

### Square-and-multiply

$81^{103}$ has about 200 digits, and an exponent of 2048 bits gives a number that no computer could write
down. The trick is to reduce modulo $n$ after every multiplication, and to use the bits of the exponent:
$`m^{d} = \prod_{i \,:\, d_i = 1} m^{2^i}`$, where $d_i$ is bit $i$ of $d$, and each $m^{2^{i+1}}$ is the
square of $m^{2^i}$.

```text
fast_exp(p, q, m):            # p^q mod m
    r = 1
    while q > 0:
        if q is odd: r = r · p mod m
        p = p · p mod m
        q = q / 2, rounded down
    return r
```

For $81^{103} \bmod 143$, with $103 = 1100111_2$, read from the lowest bit:

| Bit $i$ | $d_i$ | $p = 81^{2^i} \bmod 143$ | $r$ after the step |
|---|---|---|---|
| 0 | 1 | 81 | 81 |
| 1 | 1 | $81^2 \bmod 143 = 126$ | $81 \cdot 126 \bmod 143 = 53$ |
| 2 | 1 | $126^2 \bmod 143 = 3$ | $53 \cdot 3 \bmod 143 = 16$ |
| 3 | 0 | 9 | 16 |
| 4 | 0 | 81 | 16 |
| 5 | 1 | 126 | $16 \cdot 126 \bmod 143 = 14$ |
| 6 | 1 | 3 | $14 \cdot 3 \bmod 143 = 42$ |

Seven squarings and five multiplications instead of 102 multiplications.

### Cost

For a $b$-bit exponent, square-and-multiply does $b$ squarings and at most $b$ multiplications, each of
numbers below $n$, so $O(b)$ multiplications. Each product is below $n^2$, twice as many bits as $n$:
`fast_exp` in `rsa.c` multiplies as `long long`, and `fastExp` in `rsa.js` as `BigInt`.

### In the code

```c
for (; q; q >>= 1) {
    if (q & 1)
        r = (r * p) % m;
    p = (p * p) % m;
}
```

## Breaking a small key

Anyone who can factor $n$ gets $p$ and $q$, then $\varphi(n)$, then $d$, exactly as the owner of the key
did. That is all the programs of this area do:

```mermaid
flowchart LR
    K["public key (n, e)"] --> F["factor n<br/>trial division"]
    F --> PH["φ(n)"]
    PH --> D["d = e⁻¹ mod φ(n)<br/>extended Euclid"]
    C["ciphertext c"] --> M
    D --> M["m = c^d mod n<br/>square-and-multiply"]
```

Trial division needs up to $\sqrt{n}$ divisions, so for a $b$-bit modulus about $2^{b/2}$:

| $n$ | Bits | Divisions, about |
|---|---|---|
| $143$ | 8 | 11 |
| $100160063 = 10007 \cdot 10009$ | 27 | $10^4$ |
| a 2048-bit modulus | 2048 | $2^{1024} \approx 10^{308}$ |

Factoring methods much faster than trial division exist, but none is known that factors a 2048-bit
modulus on a classical computer in any useful time. Shor's algorithm would do it on a large quantum
computer, which is what post-quantum cryptography prepares for.

## Common mistakes

- **An $e$ with no inverse.** If $\gcd(e, \varphi(n)) \ne 1$ there is no $d$, and the extended Euclidean
  algorithm still gives an $x$. The programs check the gcd: with $n = 3233$, $e = 2$ and $c = 2790$ they
  stop with an error instead of printing a number.
- **A negative remainder.** In C and JavaScript the extended Euclidean algorithm can give a negative $x$,
  and `%` keeps the sign; add the modulus before the last `%`.
- **Overflow.** $m^e$ must be reduced after every product, and the product of two numbers below $n$ needs
  twice the bits of $n$. Even a sum or a test can overflow: `x % m + m` can pass $2^{31}$ when $\varphi(n)$ is
  above $2^{30}$, and `i * i <= n` passes it when $n$ is near $2^{31}$, so `rsa.c` adds as `long long` and
  tests `i <= n / i` (see the [tests](../rsa/README.md#tests)).
- **A message as large as $n$.** Decryption gives $m \bmod n$, so a message $m \ge n$ comes back as
  another number.
- **RSA without padding.** Textbook RSA is deterministic, so the same message always gives the same
  ciphertext and a guessed message can be checked by encrypting it. RSA in use pads the message with
  random bytes first, and comes from a library, not from code of one's own.

## Check yourself

1. With $p = 5$, $q = 11$ and $e = 3$, what are $n$, $\varphi(n)$ and $d$? Encrypt $m = 9$ and check with
   `echo "55 3 14" | ./run security/rsa run`. (Answer: $n = 55$, $\varphi(n) = 40$, $d = 27$, $c = 14$, and
   the program prints 9.)
2. Why is $d$ the inverse of $e$ modulo $\varphi(n)$ and not modulo $n$?
3. `echo "3233 2753 65" | ./run security/rsa run` prints 2790, the ciphertext of 65 under the public key
   $(3233, 17)$. Why does a program that decrypts also encrypt?
4. Follow `fast_exp` for $42^7 \bmod 143$, with $7 = 111_2$, and check that it gives 81.
5. How many divisions does `calculate_phi` do for the case `five-digit-primes`, and how many would it do
   for a modulus of 64 bits?

## References

- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed.
  Springer, 2010. Chapter 6, Introduction to Public-Key Cryptography, and chapter 7, The RSA
  Cryptosystem: a textbook account of everything in this note, for engineers.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall,
  2008. A textbook on cryptography in Portuguese, with public-key cryptography and RSA.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
