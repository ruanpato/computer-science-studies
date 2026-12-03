**English** · [Português](README.pt-BR.md)

# Breaking a small RSA key

Given an RSA public key $(n, e)$ and a ciphertext $c$, `rsa.c` finds the private key and prints the
message. It factors $n$ to get $\varphi(n)$, takes the private exponent $d$ as the inverse of $e$ modulo
$\varphi(n)$ with the extended Euclidean algorithm, and computes $c^d \bmod n$ by square-and-multiply. It
shows each step of RSA, and why the modulus has to be large: when $n$ has nine digits, the private key is
about ten thousand divisions away.

| | |
|---|---|
| Area | [Security](../README.md) |
| Language and tools | C (GNU C11), GCC, Make, Valgrind (Memcheck), clang-format |
| Runs in | `c-cpp` |

## What it asks

Someone published an RSA public key with a modulus small enough to factor, and a message encrypted with it.
The program has to recover the private key from the public one and read the message.

- read the modulus $n$, the public exponent $e$ and the ciphertext $c$, on one line of standard input;
- find $\varphi(n)$ by factoring $n$;
- find $d$, the inverse of $e$ modulo $\varphi(n)$;
- print the message $m = c^d \bmod n$.

The same program in JavaScript is the work [rsa/javascript](javascript/README.md), and the two are checked
against the same cases.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run security/rsa test                                          # build, check the format and run the checks
./run security/rsa run < security/rsa/tests/cases/textbook.in    # decrypt one case: prints 65
echo "143 7 81" | ./run security/rsa run                         # n = 143, e = 7, c = 81: prints 42
./run security/rsa shell                                         # open a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. PowerShell has no `<`, so pipe the input in:

```powershell
Get-Content security\rsa\tests\cases\textbook.in | .\run.ps1 security/rsa run    # prints 65
"143 7 81" | .\run.ps1 security/rsa run                                          # prints 42
```

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make` from the package manager; `valgrind` and `clang-format` for the tests | `make && build/rsa < tests/cases/textbook.in`, and `make test` |
| macOS | the Xcode command line tools (`xcode-select --install`) | `make && build/rsa < tests/cases/textbook.in` |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ echo "3233 17 2790" | build/rsa
65
$ build/rsa < tests/cases/five-digit-primes.in
123456
$ echo "3233 2753 65" | build/rsa
2790
$ echo "3233 2 2790" | build/rsa
error: e = 2 has no inverse modulo phi(n) = 3120, so there is no private key
```

The third command gives the private exponent $d = 2753$ in place of $e$: the program then takes $17$ as the
inverse and encrypts 65, the message of the first line, back into 2790. In the last one, $e = 2$ and
$\varphi(3233) = 3120$ are both even, so there is no $d$; the program says so and exits with 1, as it does
when the input is not three integers with $n > 1$, $e > 0$ and $c \ge 0$.

## Concepts

- **RSA keys.** Two primes $p$ and $q$ give the modulus $n = pq$ and $\varphi(n) = (p - 1)(q - 1)$. The
  public exponent $e$ has no factor in common with $\varphi(n)$, and the private exponent is
  $d = e^{-1} \bmod \varphi(n)$. A message $m < n$ is encrypted as $c = m^e \bmod n$ and decrypted as
  $m = c^d \bmod n$.
- **Euler's totient by trial division.** `calculate_phi` divides $n$ by $2, 3, \dots$ up to $\sqrt{n}$ and
  applies $\varphi(n) = n \prod_{p \mid n} (1 - 1/p)$, one prime factor at a time. It takes
  $O(\sqrt{n})$ divisions: about 10,000 for the largest case here, and far more than can ever be done for
  the 2048-bit moduli in use today.
- **Extended Euclidean algorithm.** `extended_gcd` finds $x$ and $y$ with $ex + \varphi(n) y = 1$, so
  $x \bmod \varphi(n)$ is $d$. It takes $O(\log \varphi(n))$ steps. It also leaves $\gcd(e, \varphi(n))$ in
  `d`; when that is not 1, $e$ has no inverse and the program stops with an error.
- **Square-and-multiply.** `fast_exp` reads the bits of the exponent from the lowest, squares the base at
  each bit and multiplies it into the result when the bit is 1: $O(\log d)$ multiplications instead of $d$.

```mermaid
flowchart LR
    I["n e c"] --> P["calculate_phi(n)<br/>trial division"]
    P --> D["multiplicative_inverse(e, φ)<br/>extended Euclid"]
    D --> M["fast_exp(c, d, n)<br/>square-and-multiply"]
    M --> O["m"]
```

The full explanation, with a worked example of each step, is in [RSA](../notes/rsa.md).

## Tests

`tests/run-tests.sh`, which `make test` runs, compares with `tests/expected/`:

- `build`: the build with `gcc -std=gnu11 -Wall -Wextra -Wpedantic` prints no warning;
- `format`: `rsa.c` follows the `.clang-format` of the repository;
- `memcheck`: on the textbook case, Memcheck, the memory error detector of Valgrind, finds no invalid read
  or write and no leak;
- `undefined`: every case runs with a build under UndefinedBehaviorSanitizer (`make build/rsa-ubsan`), and
  none overflows an `int` or divides by zero;
- one check per file of `tests/cases/`: the message the program prints, or its error, and its exit status.
  Each case runs under `timeout 60`, so a case that does not end fails with exit status 124.

| Case | $n = p \cdot q$ | $e$ | $c$ | $d$ | Message |
|---|---|---|---|---|---|
| `two-digit-primes` | $143 = 11 \cdot 13$ | 7 | 81 | 103 | 42 |
| `textbook` | $3233 = 61 \cdot 53$ | 17 | 2790 | 2753 | 65 |
| `three-digit-primes` | $11413 = 101 \cdot 113$ | 3533 | 5761 | 6597 | 9726 |
| `four-digit-primes` | $1022117 = 1009 \cdot 1013$ | 65537 | 517537 | 832193 | 2023 |
| `five-digit-primes` | $100160063 = 10007 \cdot 10009$ | 65537 | 57043641 | 35910881 | 123456 |
| `large-totient` | $`1\,433\,895\,289 = 37747 \cdot 37987`$ | 65537 | $`1\,067\,818\,341`$ | $`714\,229\,721`$ | 271828 |
| `largest-int-prime` | $`2^{31} - 1 = 2\,147\,483\,647`$, a prime | 65537 | $`240\,663\,796`$ | $`1\,431\,677\,609`$ | 31415926 |

In `large-totient`, $\varphi(n)$ is above $2^{30}$, so $x + \varphi(n)$ no longer fits in an `int`; in
`largest-int-prime`, the trial division goes up to 46340, the largest $i$ with $i^2$ below $2^{31}$. The
other cases check the input:

| Case | Input | What the program prints |
|---|---|---|
| `extra-spaces` | the textbook case, with two spaces and two tabs between the numbers | 65 |
| `empty` | nothing | `error: the input must be three integers "n e c" with n > 1, e > 0 and c >= 0`, exit status 1 |
| `zero-modulus` | `0 17 2790` | the same error |
| `no-inverse` | `3233 2 2790` | `error: e = 2 has no inverse modulo phi(n) = 3120, so there is no private key`, exit status 1 |

The work [rsa/javascript](javascript/README.md) runs `rsa.js` on the same cases and compares with the same
expected files, so both programs decrypt every case to the same message.

```sh
./run security/rsa test
```

A failed check prints the difference between the expected file and what the program printed.
`sh tests/run-tests.sh --record` writes the expected files again from what the program prints now.

## Limitations

- $n$, $e$ and $c$ are read as `int` with `scanf`, so they must be below $2^{31}$; a larger value overflows
  without a message, and the program works on another number.
- The error for the input does not say which of the three numbers is wrong.
- It is textbook RSA, with no padding, so the same message always gives the same ciphertext; RSA in use
  pads the message first (OAEP for encryption).
- It decrypts only; it does not generate keys. [Randomised algorithms](../../probability-and-statistics/randomised-algorithms/README.md)
  draws primes for keys of this size, and its tests send 306 messages through this program.

## References

- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed.
  Springer, 2010. Chapter 6, Introduction to Public-Key Cryptography, and chapter 7, The RSA Cryptosystem.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall,
  2008.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
