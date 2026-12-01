**English** · [Português](README.pt-BR.md)

# Mathematics for computing

The mathematics that other areas of the repository compute with, written as code and checked against a
reference library. Each folder below is a work of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [linear-algebra](linear-algebra/README.md) | the package `linear_algebra` and a terminal tool: Gaussian elimination with partial pivoting, printed stage by stage; LU with determinants and inverses; Cholesky; QR by Householder reflections; least squares by the normal equations and by QR; the power method, inverse iteration and deflation; condition numbers with the Hilbert and Läuchli matrices; every routine compared with NumPy on random matrices, and timed against it | `python` |

From the root of the repository:

```sh
./run mathematics-for-computing/linear-algebra test                                        # ruff and the 103 tests
./run mathematics-for-computing/linear-algebra demo                                        # nine scenes, each checked against NumPy
./run mathematics-for-computing/linear-algebra run solve examples/potion-shop.txt --steps   # the elimination, stage by stage
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The README of the work gives the native
commands.

The works of this area are written in Python with NumPy, the language of the machine-learning works that
build on them: the package `linear_algebra` is made to be imported by the [linear regression](../self-study/machine-learning/linear-regression/README.md) and the
principal component analysis of the machine-learning self-study.

## Concepts

| Note | What it explains |
|---|---|
| [Linear algebra on a computer](notes/linear-algebra.md) | Gaussian elimination and why it pivots, LU with determinants and inverses, condition numbers and backward stability, least squares by the normal equations, Cholesky and Householder QR, and eigenvalues by the power method, inverse iteration and deflation, with a worked example of each on the sample matrices |

The books and papers are in the
[mathematics for computing references](../docs/references/mathematics-for-computing.md).
