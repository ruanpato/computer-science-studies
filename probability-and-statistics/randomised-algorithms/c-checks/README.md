**English** · [Português](README.pt-BR.md)

# The randomised algorithms beside C

Two bridges between the Python package of the [folder above](../README.md) and C. Keys made from random primes go through the RSA
program of [security/rsa](../../../security/rsa/README.md), as it is, in both directions. And `bloom.c`, 53 lines that were written
from the format of the Bloom filter, reaches the same hashes, the same positions and the same bytes.

| | |
|---|---|
| Area | [Probability and statistics](../../README.md) |
| Language and tools | C (C11), GCC with its sanitizers, clang-format; Python 3.12 or newer, with the standard library only |
| Runs in | `c-cpp` |

It is a work of its own because it needs a C compiler, and the image of the Python work has none.

## What it asks

- primes of the size that the RSA program of this repository accepts, without changing that program;
- a message that is encrypted with them, and comes back through it;
- the same bits from the same keys, in another language.

## How to run

### In a container

From the root of the repository (see the [running guide](../../../docs/running.md) for the first-time setup):

```sh
./run probability-and-statistics/randomised-algorithms/c-checks test       # build both programs and run the 4 checks
./run probability-and-statistics/randomised-algorithms/c-checks shell      # a shell in the c-cpp image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. There is no `run` nor `demo`: the interface is the one of the folder
above.

### Natively

| System | Requirements | Commands, from this folder |
|---|---|---|
| Linux | GCC, clang-format 19 or newer and Python 3.12 or newer | `sh run-checks.sh` |
| macOS | the same, with GCC from Homebrew in the place of `gcc` | the same |
| Windows | WSL, with the packages of Linux | the same |

The checks ran in the container, with GCC 14 and Python 3.13. Nothing was run natively.

### Example

After `test`, inside the container (`shell`):

```text
$ build/bloom 32 3 pastel coxinha pamonha brigadeiro
132d2c2fc4af358c 12 27 10
582e3812be178d4c 12 31 18
bd07c60df20574fc 28 9 22
5eb4dcfbb4326143 3 30 25
08 16 44 da
```

Each line has the mixed hash of a key and its positions, and the last one has the bytes of the filter.

## Concepts

- **The range of the primes.** `rsa.c` reads $n$ as an `int`, so $n = pq < 2^{31}$. Primes from $2^{15}$ to 46,340, which is
  $\lfloor \sqrt{2^{31}} \rfloor$, always fit, and the modulus always has 31 bits.
- **One program, both directions.** `rsa.c` computes $x^{e'} \bmod n$, where $e'$ is the inverse of the exponent that it reads.
  Given $(n, e, c)$ it decrypts. Given $(n, d, m)$, the inverse of $d$ is $e$, and it encrypts.
- **Arithmetic modulo $2^{64}$.** The hash of the filter multiplies 64-bit numbers and keeps the lower half. In C that is what
  `uint64_t` does, and Python needs a mask.

The note of both works is [Randomised algorithms](../../notes/randomised-algorithms.md).

## Tests

`run-checks.sh` runs four checks:

- `format`: `bloom.c` follows the `.clang-format` of the repository;
- `build`: `security/rsa/rsa.c` and `bloom.c` build with `-Wall -Wextra -Wpedantic -Werror`, and also with the address and undefined
  behaviour sanitizers;
- `rsa`: 300 keys from seed 2026, each with a random message, and the smallest and the largest pair of primes of the range with the
  messages 0, 1 and $n - 1$: 306 cases. Python encrypts and C decrypts, and then C encrypts and has to find the number of Python.
  Each case runs with the plain build and with the sanitizers;
- `bloom`: the filter of the example and 200 filters of 1 to 1,999 bits and 1 to 11 positions, with keys that have accents and
  spaces.

```sh
./run probability-and-statistics/randomised-algorithms/c-checks test
```

## Limitations

- `bloom.c` adds keys and prints. It does not ask for a key, and the keys come from the command line, so they cannot have the byte 0.
- The message is a whole number below $n$, without padding.
- The keys are broken by the program that reads them: that is what `rsa.c` does, by trial division.

## References

- RFC 9923. The FNV non-cryptographic hash algorithm. 2026.

Where and when it was checked is in the
[probability and statistics references](../../../docs/references/probability-and-statistics.md).
