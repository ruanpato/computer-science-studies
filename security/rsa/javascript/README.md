**English** · [Português](README.pt-BR.md)

# Breaking a small RSA key, in JavaScript

`rsa.js` is the program of [rsa](../README.md) written in JavaScript, as an ES module run with Node.js.
Given an RSA public key $(n, e)$ and a ciphertext $c$, it factors $n$ to get $\varphi(n)$, takes the
private exponent $d$ as the inverse of $e$ modulo $\varphi(n)$ with the extended Euclidean algorithm, and
prints the message $c^d \bmod n$. It shows the same steps as the C version, and what changes when the
numbers are JavaScript numbers.

| | |
|---|---|
| Area | [Security](../../README.md) |
| Language and tools | JavaScript (ES module), Node.js, prettier, eslint |
| Runs in | `node` |

## What it asks

The same as [rsa](../README.md#what-it-asks): recover the private key from a public key whose modulus is
small enough to factor, and read the message.

- read $n$, $e$ and $c$ from the first line of the file given as the argument;
- find $\varphi(n)$ by factoring $n$;
- find $d$, the inverse of $e$ modulo $\varphi(n)$;
- print the message $m = c^d \bmod n$.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run security/rsa/javascript test                               # check the format and the lint, and run the checks
./run security/rsa/javascript run ../tests/cases/textbook.in     # decrypt one case: prints 65
./run security/rsa/javascript shell                              # open a shell in the node image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The path of the file is relative to
`security/rsa/javascript`, the folder of the work.

### Natively

| System | Requirements | Run |
|---|---|---|
| Linux | Node.js; `prettier` and `eslint` on the path for the tests (`npm install --global prettier eslint`) | `node rsa.js ../tests/cases/textbook.in`, and `sh tests/run-tests.sh` |
| macOS | Node.js, from nodejs.org or Homebrew | `node rsa.js ../tests/cases/textbook.in` |
| Windows | Node.js, from nodejs.org | `node rsa.js ../tests/cases/textbook.in` |

`node rsa.js` was checked inside the container, with Node.js 26.13, and on Windows, with Node.js 24.20;
`sh tests/run-tests.sh` was checked inside the container only, with prettier 3.10 and eslint 10.15. Nothing
was checked on macOS.

### Example

```text
$ node rsa.js ../tests/cases/textbook.in
65
$ node rsa.js ../tests/cases/five-digit-primes.in
123456
$ node rsa.js tests/cases/large-exponent.in
3206150494
$ node rsa.js ../tests/cases/no-inverse.in
error: e = 2 has no inverse modulo phi(n) = 3120, so there is no private key
$ node rsa.js
usage: node rsa.js <file>, where the first line of the file is "n e c"
```

The numbers of the first line may be separated by any run of spaces and tabs. A file that cannot be read,
a line that is not three integers with $n > 1$, $e > 0$ and $c \ge 0$, and an $e$ with no inverse modulo
$\varphi(n)$ each stop the program with an error and exit status 1, with the same messages as `rsa.c`.

## Concepts

The steps are those of [rsa](../README.md#concepts): Euler's totient by trial division in `calculatePhi`,
the extended Euclidean algorithm in `extendedGCD` and `multiplicativeInverse`, and square-and-multiply in
`fastExp`. What is particular to JavaScript:

- **Numbers.** A JavaScript number is a 64-bit float, exact for integers up to $2^{53}$. The products of
  `fastExp` reach $n^2$, so it multiplies as `BigInt` and turns the remainder back into a number.
- **Bits without bitwise operators.** `&` and `>>` turn their operands into 32-bit signed integers, and
  $d$ can pass $2^{31}$, so `fastExp` reads the lowest bit of the exponent with `q % 2` and drops it with
  `Math.trunc(q / 2)`.

```mermaid
flowchart LR
    F["file: n e c"] --> P["calculatePhi(n)"]
    P --> D["multiplicativeInverse(e, φ)"]
    D --> M["fastExp(c, d, n)<br/>BigInt products"]
    M --> O["m"]
```

The full explanation, with a worked example of each step, is in [RSA](../../notes/rsa.md).

## Tests

`tests/run-tests.sh` runs these checks:

- `format`: `rsa.js`, `eslint.config.js` and `package.json` follow prettier, with the indentation of the
  `.editorconfig` of the repository;
- `lint`: `rsa.js` and `eslint.config.js` pass the rules of `eslint.config.js`: `no-undef`,
  `no-unused-vars`, `no-redeclare`, `no-shadow`, `no-var`, `prefer-const` and `eqeqeq`;
- `no-file`: without an argument, the program prints how to call it and exits with 2;
- `unreadable`: with a file that does not exist, the program prints `error: cannot read`, the file and the
  reason, and exits with 1;
- one check per file of `../tests/cases/`, compared with `../tests/expected/`, the files that `rsa.c` is
  checked against: both programs give the same message, or the same error, for the same case. The cases
  are listed in [rsa](../README.md#tests);
- one check per file of `tests/cases/`, the cases of this work alone, compared with `tests/expected/`.
  `large-exponent` is $`n = 9\,999\,999\,967`$, a prime, $e = 65537$ and $c = 12345$: $n$ does not fit in the
  `int` of `rsa.c`, and $`d = 5\,251\,079\,525`$ is above $2^{31}$. The message is $`3\,206\,150\,494`$.

```sh
./run security/rsa/javascript test
```

A failed check prints the difference between the expected file and what the program printed.
`sh tests/run-tests.sh --record` writes `tests/expected/` again; the files of the cases belong to the C
work and are not written.

## Limitations

- `calculatePhi` and `extendedGCD` work on numbers, which are exact only up to $2^{53}$, and nothing checks
  that $n$, $e$ and $c$ are below it.
- Only the first line of the file is read; `rsa.c` reads the three numbers wherever they are in its input.
- The error for the input does not say which of the three numbers is wrong.
- It is textbook RSA, with no padding, and it decrypts only, like the C version.

## References

- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed.
  Springer, 2010. Chapter 7, The RSA Cryptosystem.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall,
  2008.

Where and when each entry was checked is in the [security references](../../../docs/references/security.md).
