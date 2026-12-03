**English** · [Português](certificates.pt-BR.md)

# Certificates and trust

A public key lets strangers talk in secret and check signatures, as long as each one has the right key of the other. A
certificate is how a key arrives with a name that somebody checked. This note explains what is signed in it, how one
certificate leads to another up to a root, and why a right signature is only one of the things to check. The whole of
authorities, certificates and rules is called a **public key infrastructure**, PKI.

**Before reading:** the public and the private key of [RSA](rsa.md), and powers modulo $n$, in that note or in
[modular arithmetic](../../mathematics-for-computing/notes/modular-arithmetic.md).
**In this repository:** [a test authority and a chain verifier](../certificate-chain/README.md), with the
certificates of this note.

## The wrong key

An ant wants to order a cake from `party.test`. The server sends its public key, the ant encrypts the order with it,
and only the server can read the order. But keys have no face. Somebody in the middle may send another key in its
place, read the order, encrypt it again with the key of the server and pass it on. The mathematics worked all the
time, with the wrong key.

The ant needs somebody who knows the server, whom the ant already trusts, and who says in writing: *this key belongs
to this name*. That writing is the certificate, the somebody is a **certification authority**, and what makes it
impossible to forge is a signature.

## A signature

### How it works

With RSA, $d$ undoes $e$ and $e$ undoes $d$. The owner of the private exponent $d$ signs, and everybody verifies:

1. take the **digest** $h$ of the message, a number of fixed size that depends on all of it;
2. the signature is $s = h^d \bmod n$, which needs $d$;
3. who verifies computes the digest again, and compares it with $`s^e \bmod n`$, which needs only the public key.

### Worked example

The small key of the [RSA note](../../mathematics-for-computing/notes/modular-arithmetic.md#rsa-with-small-numbers) has
$n = 3233$, $e = 17$ and $d = 2753$. Let the digest be the sum of the codes of the letters, a bad one that can be done
by hand:

| Message | Digest $h$ | Signature $h^{2753} \bmod 3233$ | Back: $s^{17} \bmod 3233$ |
|---|---:|---:|---:|
| `party.test` | 1054 | 2133 | 1054 |
| `pasty.test` | 1055 | 1311 | 1055 |

If somebody changes a letter and leaves the signature, the digest is 1055 and the signature still gives 1054. They
are not the same, and the message is refused. To make 1311 they would need $d$.

Now change the order of two letters: `patry.test` has the digest 1054 too, so **the signature of `party.test` is
good for it**. A signature is only as good as its digest, and this one is very bad. Nobody knows two messages with
the same SHA-256. Two with the same SHA-1 are known, and that is why `chain` refuses signatures with it.

### The block

The digest alone would be a number much smaller than $n$, and powers have structure: the product of two signatures
is the signature of the product. So what is raised to $d$ is a block as large as $n$, with a fixed form:

```text
00 01 ff ff ff ... ff 00 | the name of the digest, in DER | the digest
```

There is a right block for each message, and one only. `is_valid`, in
[`signature.py`](../certificate-chain/chain/signature.py), makes that block and compares all of it:

```python
return power(number, key.e, key.n).to_bytes(size) == padded(message, algorithm, size)
```

The other way would be to open the block, skip the `ff`, and read the digest. It looks the same, and is not: a
program that does not check that the digest is at the very end leaves room for bytes that somebody can choose, and
with a small $e$ that may be enough to make a signature without $d$.

## A certificate

### What is signed

A certificate has three parts: the signed one, the algorithm, and the signature. The signed part has the name of who
gave it (`issuer`), the name of the owner (`subject`), the key of the owner, two dates, a serial number and the
extensions. The [work](../certificate-chain/README.md#the-fields-of-a-certificate) has a table with each field.

A signature is over bytes, so everybody has to agree on the bytes of a name or of a date. **DER** is that agreement.
Each element is a tag, a length and a content, and the content may be more elements:

```text
30 11                          a SEQUENCE, with 17 bytes
   06 03 55 04 03              an OBJECT, with 3: 2.5.4.3, the common name (CN)
   0c 0a 70 61 72 74 79 ...    a UTF8STRING, with 10: "party.test"
```

A content with 128 bytes or more has a length in several bytes: `82 03 83` means that the length is in the next 2
bytes, and is 899. Nobody may write a length with more bytes than it needs, and the same goes for numbers and truth
values. With two ways to write one value, two programs could read different things in the same signed bytes.

### Worked example

What identifies an object is a list of numbers in a tree, such as 2.5.4.3. The first two share one byte, $40 \cdot 2
+ 5 = 85 = \mathtt{55}_{16}$, and each of the others has its own: `55 04 03`. A number above 127 takes several
bytes, with 7 bits in each one, and the first bit says that there is more: 113549 is $6 \cdot 128^2 + 119 \cdot 128
+ 13$, and becomes `86 f7 0d`.

## A chain

There are too many servers for the ant to know who signs each one. It starts with a few **roots**, which came with the
system. A root signs intermediates, and an intermediate signs servers:

```mermaid
flowchart TB
    R["<b>Anthill Root</b><br>issuer: Anthill Root<br>the ant has it already"]
    K["<b>Anthill Kitchen</b><br>issuer: Anthill Root<br>CA, pathlen 0"]
    P["<b>party.test</b><br>issuer: Anthill Kitchen<br>not a CA"]
    R -- "key of the root<br>checks the signature of" --> K
    K -- "key of the kitchen<br>checks the signature of" --> P
```

The server sends its certificate and that of the kitchen. The ant reads them from the bottom up, looking for who has
the name of the issuer, until it comes to a root that it has. Trust goes from the top down: the ant knows the key of
the root, so it can check the kitchen; then it knows the key of the kitchen, and can check the server.

The root signs itself, and that proves nothing about it: anybody can make a certificate that says "Anthill Root" and
sign it. What counts is that this one, byte for byte, was already with the ant.

### Why an intermediate

The key of an authority that signs every day has to be near the network. If somebody takes it, whoever trusts the
authority is in trouble. With an intermediate, the key of the root can be in a safe, and is needed only when an
intermediate is made or taken back. To change an intermediate is a signature. To change a root is to change every
computer that has it.

### How to find the way

```text
verify(certificate):
    for each way, from the certificate through issuers with right signatures, to a trusted root:
        check every certificate of the way
        if nothing is wrong: accept
    refuse
```

A name may have several certificates: an intermediate that two roots signed, or an old one and its successor. So the
first way that does not work is not the end. The certificates come from a stranger, who may send two that signed
each other, or a hundred with the same name. The program does not use a certificate twice in a way, and counts the
signatures that it checks.

## Why a right signature is not enough

The certificate of the party has a key, and any key can sign. Let the server sign a certificate for
`sweets.party.test`, and send it with its own and that of the kitchen. Every signature of that chain is right. If
nothing else counted, whoever had a certificate for one name could make one for any other name in the world.

So a certificate also says what its owner may do, and who verifies has to look:

| What is asked | Where it is | What goes wrong without it |
|---|---|---|
| Is the issuer an authority? | `basicConstraints`, CA | a server signs for other names |
| May its key sign certificates? | `keyUsage`, `keyCertSign` | a key for something else becomes an authority |
| How many may be under it? | `basicConstraints`, `pathlen` | an authority for one purpose makes others |
| Is it in date? | `validity` | a key that was lost years ago still works |
| Was it taken back? | a list that the issuer signs | the same, for a key that was lost yesterday |
| Is it for this use? | `extendedKeyUsage` | the certificate of a client pretends to be a server |
| Is it for this name? | `subjectAltName` | any good certificate is good for any site |
| Is there something else? | an extension that is **critical** | a limit that the verifier does not know is not a limit |

The last row is the one that makes the others possible in the future. Somebody invents a new limit and marks it as
critical. The verifiers of before do not know it, and refuse the certificate instead of ignoring the limit.

### Worked example: pathlen

`pathlen` counts the intermediates below an authority, and not the last certificate, which is not one of them. The
kitchen has `pathlen:0`:

| Chain, from the server up | Intermediates under the kitchen | |
|---|---:|---|
| `party.test` ← Kitchen ← Root | 0 | accepted |
| `party.test` ← Pantry ← Kitchen ← Root | 1, the pantry | refused, as 1 is more than 0 |

The pantry has a right signature of the kitchen, and says that it is an authority. It is the kitchen that could not make
one.

### Revocation

A certificate with a lost key is good until its last day, unless somebody says otherwise. The issuer signs a list of
the serial numbers that it took back, with a date for the next list. The date matters: without it, somebody in the
middle could keep giving the list of last year, where the number is not. And when there is no list, the one who
verifies has to choose between refusing a good certificate and accepting one that may have been taken back. `chain`
refuses, when it was asked to look at revocation. The other answer to the same problem is to make certificates that
last a few days.

## What a certificate does not say

It says that the authority checked that the key belongs to the name. It does not say that `party.test` is honest,
that the cake is good, or that the server is well kept. And all of it depends on every root that the computer has:
any of them can sign for any name. That is why one test root in the list of a system is a real hole.

## Common mistakes

- **Trusting the root that came with the chain.** Everybody can send a root. The one that counts is the one that was
  here before.
- **Checking the signatures and stopping.** The chain of the server that signs for others is the example: look at
  `basicConstraints` in every issuer.
- **Comparing the name with `CN`.** It is a text for people. The names of a server are in `subjectAltName`.
- **A star that covers too much.** `*.party.test` is `cake.party.test`, and neither `party.test` nor
  `big.cake.party.test`.
- **Skipping an unknown critical extension.** A verifier that skips it works in every test with good certificates.
- **Turning verification off because it complains.** The connection is then encrypted for whoever answers. Give the
  program the root that it needs, for that connection only.
- **Keeping the key in the repository.** A key that was published once is public for ever, even if the next commit
  removes it.

## Check yourself

1. With $n = 3233$ and $e = 17$, is 2133 a signature for a message with the digest 1055?
   ($`2133^{17} \bmod 3233 = 1054`$: no.)
2. Find another name with the same digest as `party.test` in the worked example. Why does SHA-256 not have this
   problem in practice?
3. The kitchen loses its key. Who has to do what, and which certificates stop working?
4. Remove the check of `basicConstraints` from `check_authority` and run the tests. Which of them notice?
5. Who could read the order of the ant if a thief had the key of the root, and not that of the server?

## References

Where and when each entry was checked is in the [security references](../../docs/references/security.md).

- COOPER, D. et al. Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile.
  RFC 5280, 2008. Section 4 for the fields, section 5 for the lists, and section 6 for the verification of a path.
- MORIARTY, K. (ed.) et al. PKCS #1: RSA Cryptography Specifications Version 2.2. RFC 8017, 2016. Section 8.2 for
  this kind of signature, and section 9.2 for the block.
- SAINT-ANDRE, P.; SALZ, R. Service Identity in TLS. RFC 9525, 2023. Section 6 for the comparison of names.
- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed. Springer, 2010.
  Chapter 10, for digital signatures.
