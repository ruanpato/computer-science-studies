**English** · [Português](README.pt-BR.md)

# Security

Coding and cryptography in practice: a program that breaks a small RSA key to read a message, Huffman
coding, a substitution cipher and the attack that breaks it, a test certificate authority with a verifier of its
chains, and a tutorial on signing Git commits with a GPG key.

Each folder below is a work of its own, with its README and its tests, except the tutorial, which is a
text to follow.

| Work | What it shows | Runs in |
|---|---|---|
| [rsa](rsa/README.md) | `rsa.c`: given a public key $(n, e)$ and a ciphertext $c$, it factors $n$ to find $\varphi(n)$, takes the private exponent $d$ as the inverse of $e$ modulo $\varphi(n)$ with the extended Euclidean algorithm, and prints the message $c^d \bmod n$. With $n = 3233$, $e = 17$ and $c = 2790$ it prints 65 | `c-cpp` |
| [rsa/javascript](rsa/javascript/README.md) | `rsa.js`, the same program in JavaScript, checked against the same cases and expected files as `rsa.c` | `node` |
| [huffman-and-substitution](huffman-and-substitution/README.md) | Huffman coding, with the tree, the code table, canonical codes and a compressed file that detects damage, compared with `gzip`; and a monoalphabetic substitution cipher, with keys that are permutations of the alphabet. A text and its ciphertext compress to the same size | `python` |
| [breaking-substitution](breaking-substitution/README.md) | an attack that reads a Portuguese text enciphered with the cipher above, without the key: a first guess from the frequencies of the letters, hill climbing on the frequencies of pairs and triples counted in a public corpus, and a measure of how often it works for each length | `python` |
| [certificate-chain](certificate-chain/README.md) | a root, an intermediate and the certificate of a server, made with OpenSSL at run time, and a verifier in Python that reads them byte by byte, checks the RSA signatures and follows them up to the root. Thirty good and bad certificates, each with the answer of `openssl verify` beside it | `python` |
| [free-theme-tutorial/tutorial](free-theme-tutorial/tutorial/README.md) | a tutorial, in English and in Portuguese, on creating an Ed25519 GPG key, adding its public part to GitHub and signing commits and tags with Git | your own machine, with `gpg` and `git` |

From the root of the repository:

```sh
./run security/rsa test                                          # build, check and run rsa.c on every case
./run security/rsa/javascript test                               # check rsa.js and run it on the same cases
./run security/rsa run < security/rsa/tests/cases/textbook.in    # rsa.c reads "n e c" from its input: prints 65
./run security/rsa/javascript run ../tests/cases/textbook.in     # rsa.js reads the file it is given: prints 65
./run security/huffman-and-substitution test                     # check Huffman coding and the cipher
./run security/huffman-and-substitution demo                     # eight scenes on both, each checked
./run security/breaking-substitution test                        # check the attack on the cipher
./run security/breaking-substitution demo                        # a message read without its key, in seven scenes
./run security/certificate-chain test                            # make a test authority and check the verifier
./run security/certificate-chain demo                            # good and bad certificates, in seven scenes
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. PowerShell has no `<`, so pipe the input of
`rsa.c` in:

```powershell
Get-Content security\rsa\tests\cases\textbook.in | .\run.ps1 security/rsa run    # prints 65
```

The README of each work gives the native commands.

## Concepts

| Note | What it explains |
|---|---|
| [RSA](notes/rsa.md) | key generation, Euler's totient and the extended Euclidean algorithm, encryption and decryption by square-and-multiply and why they undo each other, and why a small modulus gives the private key away, with a worked example of each step |
| [Certificates and trust](notes/certificates.md) | what is signed and why a digest is not enough, the bytes of DER, how a chain goes up to a root, and everything to check besides the signatures, with a signature and the limit of intermediates worked by hand |
| [Huffman coding](notes/huffman-coding.md) | prefix-free codes, the tree built by hand, why no code by symbol is shorter, entropy as the limit, and the canonical codes that files store |
| [The substitution cipher](notes/substitution-cipher.md) | the key as a permutation and its inverse, how many keys there are and why that is not enough, and what the cipher does not hide |
| [Frequency analysis](notes/frequency-analysis.md) | the frequencies of letters and pairs, the score of a key worked by hand, hill climbing with restarts, the gain of an exchange, and how much text an attack needs |

The books and manuals are in the [security references](../docs/references/security.md).

## Further study: the cybersecurity handbook

The [Cybersecurity Handbook & Study Roadmap](https://github.com/ruanpato/cybersecurity-study-handbook) is
an introductory book and a study roadmap, in English and in Portuguese, that goes on from here: ethics and
a safe lab, computer science and programming for security, operating systems, networks, web security,
cryptography, identity and access, defence, authorised offence and career, with a catalogue of labs and
projects. Its [cryptography chapter](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#chapter-8--cryptography)
covers the topics of this area:

| Topic here | Section of the handbook |
|---|---|
| RSA keys, the private exponent and decryption, in [rsa](rsa/) | [8.3 Symmetric vs asymmetric](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#83-symmetric-vs-asymmetric); [8.7 Common implementation mistakes](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#87-common-implementation-mistakes), among them using a cipher of your own; [8.8 Post-quantum cryptography](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#88-post-quantum-cryptography-pqc), on factoring and RSA |
| A cipher for study, in [huffman-and-substitution](huffman-and-substitution/) | [8.7 Common implementation mistakes](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#87-common-implementation-mistakes), among them using a cipher of your own |
| Signing commits with a GPG key, in [the tutorial](free-theme-tutorial/tutorial/README.md) | [8.4 Integrity and authenticity](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#84-integrity-and-authenticity); [8.9 Worked example — digital signatures](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#89-worked-example--digital-signatures); [2.11 Git and version control](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#211-git-and-version-control) |
