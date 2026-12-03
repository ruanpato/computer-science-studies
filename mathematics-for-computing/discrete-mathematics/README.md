**English** · [Português](README.pt-BR.md)

# Discrete mathematics

Counting, recurrences, proofs by induction and modular arithmetic, as programs small enough to be read beside the mathematics. Most
numbers are computed in at least two ways that share nothing: a formula and a list of everything it counts, a recurrence and its
closed form, an inverse and all the numbers tried one by one. The last functions put the others together in a small RSA, where every
number of the key and of the message can be seen.

| | |
|---|---|
| Area | [Mathematics for computing](../README.md) |
| Language and tools | Python 3.12 or newer, with the standard library alone; ruff; unittest |
| Runs in | `python` |

It is written in Python because its integers have no size, so the formulas are the ones of the book, with nothing about overflow in
the middle.

## What it asks

- count permutations, combinations and binomial coefficients, and list the small cases to check the counts;
- compute recurrences, among them the Stirling numbers of both kinds, and compare them with closed forms where there are any;
- prove a few identities by induction, and put beside each proof a program that checks it for small $n$;
- implement Euclid's algorithm, its extended form, modular powers and modular inverses;
- follow RSA with small numbers through these functions: the key, the encryption and the decryption;
- explain each subject with its formulas.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run mathematics-for-computing/discrete-mathematics test                          # ruff and the 76 tests
./run mathematics-for-computing/discrete-mathematics run count                     # the pairs of four snacks, listed and counted
./run mathematics-for-computing/discrete-mathematics run count a b c --way arrangements --take 2
./run mathematics-for-computing/discrete-mathematics run pascal                    # the binomial coefficients, from sums
./run mathematics-for-computing/discrete-mathematics run stirling second           # or first: the Stirling numbers
./run mathematics-for-computing/discrete-mathematics run recurrence derangements   # a rule beside its closed form
./run mathematics-for-computing/discrete-mathematics run check cassini             # an identity for small n
./run mathematics-for-computing/discrete-mathematics run check chords              # a guess that fails at the sixth case
./run mathematics-for-computing/discrete-mathematics run gcd 240 46                # Euclid's algorithm, row by row
./run mathematics-for-computing/discrete-mathematics run power 65 17 3233          # a modular power, bit by bit
./run mathematics-for-computing/discrete-mathematics run inverse 17 3120           # the number that undoes a product
./run mathematics-for-computing/discrete-mathematics run rsa                       # a key, a message and its way back
./run mathematics-for-computing/discrete-mathematics run rsa --random --bits 20    # the same with two random primes
./run mathematics-for-computing/discrete-mathematics demo                          # eight scenes, each one checked
./run mathematics-for-computing/discrete-mathematics shell                         # a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `--no-color` (before the command) or the `NO_COLOR` variable turns
the colours off. `python -m discrete --help` lists the commands, and each command has its own `--help`.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | Python 3.12 or newer, and no library; ruff for the format and lint checks | `python3 -m discrete rsa`, `python3 -m discrete demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in PowerShell, or `uv` | `uv run --no-project python -m discrete demo` and `uv run --no-project python -m unittest discover -s tests -v` |

The package imports the Miller-Rabin test of
[randomised-algorithms](../../probability-and-statistics/randomised-algorithms/README.md) from its place in this repository, and the
tests read files of two other works, so the folder has to stay where it is.

The tests and every command of this README ran in the container (Python 3.14.10, ruff 0.17.6). The demo and the tests also ran
natively on Windows, with Python 3.12.15 from `uv`.

### Example

The key of the case `textbook` of [security/rsa](../../security/rsa/README.md), and its message (`run rsa`):

```text
Making the key
1. Two primes, p = 61 and q = 53.
2. The modulus, n = p q = 3,233.
3. Its totient, (p - 1)(q - 1) = 3,120.
4. The public exponent, e = 17: gcd(17, 3,120) = 1.
5. The private exponent, d = 2,753, the inverse of e modulo the totient: e d = 46,801 = 15 * 3,120 + 1.
Public: n = 3,233, e = 17. Private: d = 2,753, and p, q and the totient.

A message and its way back
65^17 = 2,790 modulo 3,233: the ciphertext.
2,790^2,753 = 65 modulo 3,233: the message.

The same way back in halves
Modulo p: 45^53 = 4 modulo 61. Modulo q: 34^49 = 12 modulo 53.
h = (4 - 12) * 38 = 1 modulo 61, and 12 + 1 * 53 = 65.
Products: 15 and 15. Their cost, with b^2 for a product of b bits: 2,160 and 540, 4.00 times less.

The message came back, both ways.
```

## Concepts

The proofs, the derivations and the worked examples are in two notes:
[Counting, recurrences and induction](../notes/counting-and-recurrences.md) and
[Modular arithmetic, up to a small RSA](../notes/modular-arithmetic.md). In short:

- **Counting.** Choosing $k$ of $n$ things gives $n!/(n-k)!$ lists when the order matters, and each group appears in $k!$ of them,
  so there are $`\binom nk = \frac{n!}{k!\,(n-k)!}`$ groups. The last thing is in the group or not, and this is Pascal's rule,
  $\binom nk = \binom{n-1}{k} + \binom{n-1}{k-1}$.
- **Recurrences.** The last of $n$ things alone in its group or with others gives the Stirling numbers of the second kind,
  $`S(n, k) = S(n-1, k-1) + k\,S(n-1, k)`$. At round tables it gives the ones of the first kind,
  $`c(n, k) = c(n-1, k-1) + (n-1)\,c(n-1, k)`$. The second kind has a closed form,
  $`S(n, k) = \frac{1}{k!}\sum_j (-1)^{k-j}\binom kj j^n`$, and so do the towers of Hanoi, the sequence of Fibonacci and the others
  of `recurrence`.
- **Generating functions.** The terms become the coefficients of one series, and the rule becomes an equation for it. For Fibonacci,
  $F(x) = x/(1 - x - x^2)$, and the long division of the two polynomials gives the terms.
- **Induction.** A base and a step prove an identity for every $n$. A program checks as many cases as one likes and proves none of
  the others: the regions of a circle cut by the chords of $n$ points are 1, 2, 4, 8, 16 and then 31.
- **Euclid.** $\gcd(a, b) = \gcd(b, a \bmod b)$. Writing each remainder as $xa + yb$ gives $\gcd(a, b) = xa + yb$, and when it is 1,
  $x$ is the inverse of $a$ modulo $b$.
- **Powers.** One square for each bit of the exponent, and a product for each 1.
- **RSA.** With $n = pq$ and $ed \equiv 1 \pmod{(p-1)(q-1)}$, $m^{ed} \equiv m \pmod n$ for every $m$. The owner of the key computes
  the two halves modulo $p$ and modulo $q$ and joins them with the Chinese remainder theorem, for about a quarter of the work.

### Where it meets other works

- The triangles of [stirling-triangles](../../computer-organization/stirling-triangles/README.md), in RISC-V assembly with unsigned
  integers of 64 bits, are compared with the ones of this work line by line: every recorded triangle, up to row 21 of the first kind
  and 26 of the second. The next rows do not fit there, and here nothing stops them.
- The primes of the random keys come from `random_prime` of
  [randomised-algorithms](../../probability-and-statistics/randomised-algorithms/README.md), which draws numbers until one passes
  the Miller-Rabin test, with fixed bases that are proven for this size.
- The seven cases of [security/rsa](../../security/rsa/README.md) whose modulus is the product of two primes are broken here too,
  with the same messages, and the case without an inverse is refused for the same reason.

## Tests

`tests/run-tests.sh` runs three checks: `ruff format --check`, `ruff check` with the rules of `ruff.toml`, and the 76 tests of
`tests/` with unittest, each named after what it shows:

- `test_counting.py`: the lists against `itertools`, for up to 6 items and in the same order; each formula against the length of a
  list; the identities of the note for $n$ up to 20;
- `test_recurrences.py`: the Stirling numbers against every split of up to 8 things and every permutation of up to 7, against the
  closed forms up to row 40, and against the outputs and the published rows of `stirling-triangles`; each recurrence against its
  closed form and against what it counts; the generating functions;
- `test_induction.py`: the three identities for every $n$ up to 25, the steps of their proofs, a wrong identity that is caught, and
  the regions of a circle counted in three ways, one of them with coordinates;
- `test_modular.py`: the gcd against every divisor and the inverse against every number, for moduli up to 120; powers and inverses
  against Python, with 200 to 300 digits; the worst pairs for Euclid; RSA with all the keys of primes from 3 to 23, with 300 random
  keys, and with the cases of `security/rsa`;
- `test_note.py`: the numbers, the tables and the charts of the two concept notes and of this README, in both languages;
- `test_cli.py`: the interface from end to end, the reports against `tests/expected/`, the messages for wrong values, the colours
  and the demo.

```sh
./run mathematics-for-computing/discrete-mathematics test
```

The random keys of the tests have fixed seeds, except the ones of `rsa --random` without a seed, which must give the message back
whatever the primes are.

## Limitations

- The RSA is for reading. It has no padding, its primes have at most 24 bits when they are random and 40 when they are typed, it
  often takes $e = 3$, and its powers take a time that depends on the key. The note lists
  [what is missing](../notes/modular-arithmetic.md#what-is-missing) and shows what each gap costs. For anything that matters, use a
  library that others have examined.
- The programs check identities, and the proofs are in the note, written by hand. Nothing here checks a proof.
- The lists stop at 1,000 lines, the triangles at 30 rows, the recurrences at 100 terms and the identities at $n = 40$. The
  functions have none of these limits.
- The first kind of Stirling numbers has closed forms here for the columns 1 to 3 only.
- The work of a decryption is counted in products, each with the square of the size as its cost, and is not timed. Python multiplies
  large numbers with a faster method, and the reductions cost too.
- `power_steps` and `extended_rows` keep every step to show it. The functions that only need the answer use them too, and take more
  memory than they could.

## Beyond the assignment

- **Generating functions** for Fibonacci, Hanoi, Catalan and the columns of the second kind, with the long division of series that
  makes each one a recurrence again (`series.py`).
- **The decryption in halves**, with the Chinese remainder theorem, and the work of both ways: `run rsa`.
- **What a small RSA gives away**, with numbers: the factors, the guessed message, the product of two ciphertexts, and the key that
  comes out of one wrong half.
- **A false guess** that agrees with the first five cases: `run check chords`.
- **Exact closed forms** where the formula has a $\sqrt 5$ or an $e$, and the first $n$ where floating point fails.
- **A term without the ones before it**, for any linear recurrence, by squaring polynomials: `linear_term`.
- **The closed form of merge sort**, from the bits of the numbers below $n$.
- **A scripted demo** in eight scenes, each one checked: `demo`.

## References

- GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. Matemática concreta: fundamentos para a ciência da computação. 2. ed. LTC, 1995.
- ROSEN, K. H. Matemática discreta e suas aplicações. 6. ed. McGraw-Hill, 2009.
- GERSTING, J. L. Fundamentos matemáticos para a ciência da computação: um tratamento moderno de matemática discreta. 5. ed. LTC, 2004.
- LIPSCHUTZ, S.; LIPSON, M. Matemática discreta. 2. ed. Bookman, 2004.
- RIVEST, R. L.; SHAMIR, A.; ADLEMAN, L. A method for obtaining digital signatures and public-key cryptosystems. Communications of
  the ACM, 21(2), 120-126, 1978.
- QUISQUATER, J.-J.; COUVREUR, C. Fast decipherment algorithm for RSA public-key cryptosystem. Electronics Letters, 18(21), 905-907, 1982.
- RFC 8017. PKCS #1: RSA cryptography specifications version 2.2. 2016.

Where and when each entry was checked, and the other papers of the notes, are in the
[mathematics for computing references](../../docs/references/mathematics-for-computing.md).
