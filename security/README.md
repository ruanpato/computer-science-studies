**English** · [Português](README.pt-BR.md)

# Security

Public-key cryptography in practice: a program that breaks a small RSA key to read a message, and a
tutorial on signing Git commits with a GPG key.

| Folder | What it contains |
|---|---|
| [rsa](rsa/) | `rsa.c` and `rsa.js`, the same program in C and in JavaScript: given a public key $(n, e)$ and a ciphertext $c$, it factors $n$ to find $\varphi(n)$, takes the private exponent $d$ as the inverse of $e$ modulo $\varphi(n)$ with the extended Euclidean algorithm, and prints the message $c^d \bmod n$. With $n = 3233$, $e = 17$ and $c = 2790$ it prints 65. |
| [free-theme-tutorial/tutorial](free-theme-tutorial/tutorial/README.md) | a tutorial, in English, on creating an Ed25519 GPG key, adding its public part to GitHub and signing commits with Git |

Neither folder is a work yet: they have no `work.toml` and no tests, `rsa` has no README, and `rsa.js` reads
its input from a fixed absolute path.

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
| Signing commits with a GPG key, in [the tutorial](free-theme-tutorial/tutorial/README.md) | [8.4 Integrity and authenticity](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#84-integrity-and-authenticity); [8.9 Worked example — digital signatures](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#89-worked-example--digital-signatures); [2.11 Git and version control](https://github.com/ruanpato/cybersecurity-study-handbook/blob/main/en-US/HANDBOOK.md#211-git-and-version-control) |
