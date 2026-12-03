**English** · [Português](README.pt-BR.md)

# A test certificate authority and a chain verifier

Two scripts make a small certificate authority with OpenSSL: a root, an intermediate and the certificate of a server.
`chain`, a verifier in Python, reads those certificates byte by byte, follows the signatures up to the root and says why
it accepts or refuses each one. Thirty good and bad certificates get the same question from `openssl verify`.

This is for study. The keys have no password and the verifier does only a part of what a real one has to do, so use
neither to protect anything. Nothing here is added to the certificates that your system or your browser trusts, and you
should not add the test root to them either: whoever has its key could then pass for any site on your computer.

| | |
|---|---|
| Area | [Security](../README.md) |
| Language and tools | shell and OpenSSL for the certificates; Python 3.14 for the verifier, with the standard library and the modular power of the [discrete mathematics](../../mathematics-for-computing/discrete-mathematics/README.md); Ruff |
| Runs in | `python` |

## What it asks

Make a test authority and find out whether a certificate can be trusted:

- create a root, an intermediate and the certificate of a server with OpenSSL, with all the keys made at run time;
- explain each step: the key pair, the signing request, the signature, the extensions and the chain;
- write a verifier in Python that checks the signatures, the dates, who may sign for others and the way to a trusted
  root;
- show certificates that have to be refused: expired, from the wrong issuer, changed after the signature, and signed by
  who is not an authority;
- explain the fields of a certificate and how certificates, authorities and trust fit together.

## Contents

| File | What it holds |
|---|---|
| [openssl/make-chain.sh](openssl/make-chain.sh) | the authority, with one command for each step |
| [openssl/make-cases.sh](openssl/make-cases.sh) | the other certificates and the lists of revoked ones |
| [openssl/extensions.cnf](openssl/extensions.cnf), [openssl/revocation.cnf](openssl/revocation.cnf) | what each kind of certificate may do, and how the lists are made |
| [chain/der.py](chain/der.py) | the reader of DER, the encoding of certificates |
| [chain/certificate.py](chain/certificate.py) | the fields of a certificate and of a list |
| [chain/signature.py](chain/signature.py) | the check of an RSA signature |
| [chain/verify.py](chain/verify.py) | the way to a root, and everything that each step has to satisfy |
| [chain/cases.py](chain/cases.py) | the thirty cases, and the same question for `openssl` |
| [chain/https.py](chain/https.py) | a server with the test certificate, and clients |
| [chain/cli.py](chain/cli.py), [chain/report.py](chain/report.py), [chain/demo.py](chain/demo.py) | the commands, what they print, and the scripted session |
| [tests/](tests/) | the tests |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run security/certificate-chain test             # make a fresh authority and run the tests
./run security/certificate-chain demo             # a scripted session, in seven scenes
./run security/certificate-chain run cases        # every case, with openssl beside it
./run security/certificate-chain run https        # a server and three clients, in the container
./run security/certificate-chain run show build/pki/party.crt
./run security/certificate-chain shell            # open a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The build makes the certificates in `build/pki`,
which Git ignores, and keeps them while the scripts do not change. `run make --again` makes new ones.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | Python 3.13 or newer, and OpenSSL 3.4 or newer; `ruff` for the tests | `python3 -m chain make`, `python3 -m chain cases` and `sh tests/run-tests.sh` |
| macOS | the same, from a package manager: the `openssl` of the system is LibreSSL | the same commands |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, with Python 3.14.10 and OpenSSL 3.5.9, and not on macOS or
Windows.

### Commands

| Command | What it does |
|---|---|
| `make` | makes the authority and the cases, unless they are there |
| `show FILE` | the fields of the certificates, or of the list of revoked ones |
| `der FILE` | every element of a certificate, with its place, its size and its value |
| `signature FILE ISSUER` | the signature raised to the public exponent, beside the block that it should give |
| `verify FILE --root ROOT` | verifies a certificate; the status is 0 when it is accepted, 1 when it is refused and 2 for a file that cannot be read |
| `cases` | the thirty cases, with `openssl verify` beside `chain` |
| `https` | a server on 127.0.0.1 and three clients |

`verify` also takes `--untrusted` (certificates that may help to find a way), `--host`, `--purpose`, `--list` (lists
of revoked certificates) and `--at` (a date in the place of today). `--no-color` and the `NO_COLOR` variable turn
the colours off.

### Example

The file of the server has its certificate and the intermediate. The reader has the root.

```text
$ python -m chain verify build/pki/party-chain.crt --root build/pki/root.crt --host cake.party.test
0  O=Anthill, CN=party.test
   ok  signed by O=Anthill, CN=Anthill Kitchen
   ok  valid from 2026-01-01 to 2036-01-01
   ok  made for party.test, *.party.test, 127.0.0.1
1  O=Anthill, CN=Anthill Kitchen
   ok  signed by O=Anthill, CN=Anthill Root
   ok  valid from 2026-01-01 to 2046-01-01
   ok  an authority, with at most 0 under it
2  O=Anthill, CN=Anthill Root
   ok  one of the trusted roots
   ok  valid from 2026-01-01 to 2056-01-01
   ok  an authority

Accepted.
```

Then the server signs a certificate with its own key. Every signature is right, and that is not enough:

```text
$ python -m chain verify build/pki/by-server.crt --root build/pki/root.crt --untrusted build/pki/party-chain.crt
0  O=Anthill, CN=sweets.party.test
   ok  signed by O=Anthill, CN=party.test
   ok  valid from 2026-01-01 to 2036-01-01
1  O=Anthill, CN=party.test
   ok  signed by O=Anthill, CN=Anthill Kitchen
   ok  valid from 2026-01-01 to 2036-01-01
   no  signed a certificate, and is not an authority (basicConstraints)
   no  signed a certificate, and keyUsage has no keyCertSign
2  O=Anthill, CN=Anthill Kitchen
   ok  signed by O=Anthill, CN=Anthill Root
   ok  valid from 2026-01-01 to 2046-01-01
   no  allows 0 authorities under it (pathlen), and has 1
3  O=Anthill, CN=Anthill Root
   ok  one of the trusted roots
   ok  valid from 2026-01-01 to 2056-01-01
   ok  an authority

Refused: the issuer is not an authority; the issuer may not sign certificates; too many authorities under one.
```

## The authority, step by step

[make-chain.sh](openssl/make-chain.sh) has the whole commands. In this walk-through, `PKI` is the folder and the
dates are left to the script.

**1. A key pair for each one.** The file has the private key, and whoever has the private key can compute the public
one. A real authority keeps its private key in a device that signs and never shows it.

```sh
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/root.key"
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/kitchen.key"
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PKI/party.key"
```

**2. The root.** It is a certificate that its own key signed. The signature proves only that the root has that key. The
root is trusted because the reader decided to, before any certificate came.

```sh
openssl req -x509 -new -key "$PKI/root.key" -subj "/O=Anthill/CN=Anthill Root" \
    -config openssl/extensions.cnf -extensions root -out "$PKI/root.crt"
```

**3. A signing request.** The kitchen writes its name and its public key, and signs both with its private key. With that
the authority knows that who asks has the private key. The private key does not leave the kitchen.
`openssl req -in "$PKI/kitchen.csr" -noout -text -verify` shows it.

```sh
openssl req -new -key "$PKI/kitchen.key" -subj "/O=Anthill/CN=Anthill Kitchen" \
    -config openssl/extensions.cnf -out "$PKI/kitchen.csr"
```

**4. The signature of the authority.** Before this step, a real authority checks that the name belongs to who asks.
Then it puts its own name as the issuer, a serial number, the dates and the extensions, and signs all of it. The
extensions come from the file of the authority: a request that asked to be an authority would not become one.

```sh
openssl x509 -req -in "$PKI/kitchen.csr" -CA "$PKI/root.crt" -CAkey "$PKI/root.key" \
    -extfile openssl/extensions.cnf -extensions intermediate -out "$PKI/kitchen.crt"
```

**5. The server.** It asks in the same way, and the kitchen signs. The root is needed only to sign and to take back
intermediates, so its key can stay away from any network.

```sh
openssl req -new -key "$PKI/party.key" -subj "/O=Anthill/CN=party.test" \
    -config openssl/extensions.cnf -out "$PKI/party.csr"
openssl x509 -req -in "$PKI/party.csr" -CA "$PKI/kitchen.crt" -CAkey "$PKI/kitchen.key" \
    -extfile openssl/extensions.cnf -extensions server -out "$PKI/party.crt"
```

**6. The chain.** A server sends its certificate and the intermediates. It does not need to send the root: a root
that came with the rest would prove nothing.

```sh
cat "$PKI/party.crt" "$PKI/kitchen.crt" > "$PKI/party-chain.crt"
openssl verify -CAfile "$PKI/root.crt" -untrusted "$PKI/kitchen.crt" "$PKI/party.crt"
```

## The fields of a certificate

`show build/pki/party.crt` prints them. The names are those of the standard, RFC 5280.

| Field | What it says | In the certificate of the party |
|---|---|---|
| `version` | 3 is the one that has extensions | 3 |
| `serialNumber` | tells it from the others of the same issuer; a list of revoked certificates has these numbers | a random number of 160 bits |
| `signature` | the algorithm of the signature. It is written again outside of the signed part, and the two have to be the same | `sha256WithRSAEncryption` |
| `issuer` | who signed it. It has to be the `subject` of the next certificate of the chain | `O=Anthill, CN=Anthill Kitchen` |
| `validity` | the first and the last second in which it may be used | from 2026 to 2036. A real one lasts weeks or months |
| `subject` | whose certificate it is | `O=Anthill, CN=party.test` |
| `subjectPublicKeyInfo` | the public key of the subject | RSA, with $n$ of 2048 bits and $e = 65537$ |
| extensions | the rest, each one with a name and a value. Who does not know a *critical* one has to refuse the certificate | the table below |
| signature of the issuer | the only field outside of the signed part, besides the algorithm | 256 bytes |

| Extension | What it says | In the certificate of the party |
|---|---|---|
| `basicConstraints` | whether the subject is an authority, and how many intermediates may be under it (`pathlen`) | it is not an authority; the kitchen is, with `pathlen:0` |
| `keyUsage` | what the key may do: sign data, sign certificates (`keyCertSign`), sign lists of revoked ones (`cRLSign`) | `digitalSignature`, which a TLS handshake needs |
| `extendedKeyUsage` | what the certificate is for | `serverAuth`: a TLS server |
| `subjectAltName` | the names of the server. Today a client looks here and not at `CN` | `party.test`, `*.party.test` and `127.0.0.1` |
| `subjectKeyIdentifier` | a short name for the key of the subject | the SHA-1 of the key, which here is a name and protects nothing |
| `authorityKeyIdentifier` | the same for the key of the issuer, for when two certificates have the same name | that of the kitchen |

## What the verifier checks

1. **The bytes.** Each length, tag and number has one right form, and everything that is read is expected. An error
   says where it is.
2. **The way.** From the certificate, it tries who has the name of the issuer, checks the signature, and goes on
   from there up to a trusted root. There may be several ways. It tries at most 100 signatures and 10 certificates.
3. **The signatures.** RSA from 2048 to 8192 bits with SHA-256, SHA-384 or SHA-512. It makes the whole block again
   and compares.
4. **Each certificate of the way.** The dates, the critical extensions, and, when asked, the purpose and the revocation.
5. **Each issuer.** `basicConstraints` says that it is an authority, `keyUsage` lets it sign certificates when it is
   there, and there are no more intermediates under it than `pathlen` allows.
6. **The name**, when asked: it has to be in `subjectAltName`. A star is one whole part of the name.

## The cases, beside `openssl verify`

`cases` asks both the same question, on the same date. They agree in 23 of the 30:

- accepted: the good chain, with and without a host, a purpose and lists of revoked certificates, and an unknown
  extension that is not critical;
- refused: expired, not valid yet, with an expired issuer, without the intermediate, from a root that is not
  trusted, from a root with the name of the trusted one and another key, with one letter changed, signed by a
  server, under an intermediate that allows none, from an issuer without `keyCertSign` or without
  `basicConstraints`, with an unknown critical extension, for another host, for another purpose, revoked, with a
  revoked issuer, with an old list and without a list.

In the other seven, each one has its reason:

| Case | `openssl verify` | `chain` | Why |
|---|---|---|---|
| `sha1` | accepts | refuses | `openssl` looks at the strength of keys and digests only with `-auth_level`; with 2 it refuses too |
| `short-key` | accepts | refuses | the same, for a key of 1024 bits |
| `common-name` | accepts | refuses | `openssl` looks at `CN` when `subjectAltName` has no name of a host. RFC 9525 does not |
| `unsaid-root` | accepts | refuses | the trusted root has `keyCertSign` and no `basicConstraints`. `openssl` takes that from a root, and from nobody else |
| `constrained` | accepts | refuses | `openssl` knows `nameConstraints`. `chain` does not, and the extension is critical |
| `other-letters` | accepts | refuses | the name of the issuer is in capitals. RFC 5280 asks to ignore that, and `chain` compares the bytes |
| `trusted-intermediate` | refuses | accepts | the reader trusts the kitchen and does not have the root. `openssl` wants a root that signs itself, unless it gets `-partial_chain` |

## Concepts

- **A certificate** says that a name and a public key go together, with the signature of who checked it.
- **A chain.** Who trusts the root can trust the key of the kitchen, because the root signed it, and then the key of
  the server. Each step needs a right signature and an issuer that was allowed to sign.
- **An RSA signature.** The issuer raises a block with the digest of the certificate to its private exponent, and
  anybody raises the signature $s$ to the public one: $`s^e \bmod n`$ has to be the same block. `chain` does it with
  the power of the [discrete mathematics](../../mathematics-for-computing/discrete-mathematics/README.md), the same
  one that opens the messages of the [small RSA keys](../rsa/README.md) of this area.
- **DER.** A certificate is made of elements inside elements, each one with a tag, a length and a content. There is
  one way to write each value, because the signature is over the bytes.
- **Refusing what is not known.** A verifier that skips what it does not understand accepts what the authority did
  not want.

The full explanation is in [certificates and trust](../notes/certificates.md).

## Tests

`tests/run-tests.sh` runs Ruff and then `unittest`, on an authority made for the occasion in a temporary folder:

- the reader of DER, with each form that it has to refuse, and the same elements as `openssl asn1parse` in every file;
- the fields, beside those of `openssl x509`, and 20,000 damaged certificates and lists: each one is read or refused
  with a place, and no other error comes out;
- the signatures of `openssl dgst`, and blocks that are almost right, signed with the key of the test server;
- the thirty cases, and the options of `openssl` that end three of the differences;
- every bit of a certificate: with any one of them changed, it is not accepted;
- 150 chains of two to five certificates, made from fixed seeds with mistakes in any place: `openssl` and `chain`
  accept the same ones, and what `openssl` finds wrong is among what `chain` does;
- authorities that signed each other in a circle, and forty with the same name: there is an answer, and it is no;
- the commands, the HTTPS server with clients that have to refuse it, the demo, the sessions of this file and of the
  concept note;
- that no key and no certificate is among the files of the work.

```sh
./run security/certificate-chain test
```

A failure shows the case, or the seed of the chain, with what both said.

## Limitations

- Only RSA signatures of the kind PKCS #1 v1.5 are checked. The subject may have any key, and an issuer may not:
  with ECDSA, Ed25519 or RSA-PSS it is refused.
- `nameConstraints`, the policies and the names in other alphabets of RFC 5280 are not implemented. The certificates
  that have them as critical are refused.
- A way with more than 10 certificates is refused, and the reason says so. `openssl verify` accepts the ones with 11 and
  12 of the tests.
- Names are compared byte by byte, and the host has to be in ASCII.
- The lists of revoked certificates have to be given: nothing is fetched from the network, and there is no OCSP.
  Lists with parts or with changes only are refused.
- The calculations take a time that depends on the numbers. That does not matter here, because everything in a
  verification is public.
- The certificate of the server ends in 2036, and after that date the clients of `https` refuse it. The other tests
  have a fixed date.
- The authority has no password on its keys, no check of who asks and no record of what it signed.

## Beyond the assignment

- Lists of revoked certificates, in the authority and in the verifier:
  `python -m chain verify build/pki/revoked.crt --root build/pki/root.crt --untrusted build/pki/kitchen.crt --list build/pki/kitchen.crl --list build/pki/root.crl`.
- A local HTTPS server with the test certificate, one client that reads its page and two that refuse it:
  `python -m chain https`.
- The reader of DER, instead of a library: `python -m chain der build/pki/party.crt`.
- The signature by hand: `python -m chain signature build/pki/party.crt build/pki/kitchen.crt`.
- The host, the purpose of the certificate, critical extensions, weak keys and digests, and the 150 random chains.

## References

- COOPER, D. et al. Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile.
  RFC 5280, 2008.
- MORIARTY, K. (ed.) et al. PKCS #1: RSA Cryptography Specifications Version 2.2. RFC 8017, 2016.
- SAINT-ANDRE, P.; SALZ, R. Service Identity in TLS. RFC 9525, 2023.
- NYSTROM, M.; KALISKI, B. PKCS #10: Certification Request Syntax Specification Version 1.7. RFC 2986, 2000.
- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed. Springer, 2010.
- OPENSSL. Documentation of version 3.5: `openssl-req`, `openssl-x509`, `openssl-ca`, `openssl-verify` and the
  format of the extensions.

Where and when each entry was checked is in the [security references](../../docs/references/security.md).
