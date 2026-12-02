# Security: references

The books on cryptography and auditing come from the bibliography of the course on security and auditing of
systems; the ones on algorithms and information theory, the papers and the RFC are on Huffman coding and the
substitution cipher. Each ISBN-13 was found in the records named under "Checked", for the edition given, and
its check digit was computed again. Where a record differs from the bibliography, the table says so. Each DOI
was looked up in the record of Crossref.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `paar2010` | PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed. Berlin, Heidelberg: Springer, 2010. DOI 10.1007/978-3-642-04101-3. | 978-3-642-04101-3 | 2026-11-30, [Springer Nature Link](https://link.springer.com/book/10.1007/978-3-642-04101-3) (edition number 1, © 2010, this eBook ISBN and DOI; chapter 6, Introduction to Public-Key Cryptography, and chapter 7, The RSA Cryptosystem) and [CiNii Books](https://ci.nii.ac.jp/ncid/BB00628325) (Springer, Berlin, c2010, print ISBN 978-3-642-04100-6, "foreword by Bart Preneel"). The bibliography gives the authors as Paar, Petzl and Preneel and the edition as the 2nd; the records give Paar and Pelzl, with a foreword by Preneel, and the 1st edition for 2010 | RSA keys, encryption and decryption: [RSA](../../security/notes/rsa.md) and the works [rsa](../../security/rsa/README.md) and [rsa/javascript](../../security/rsa/javascript/README.md) |
| `stallings2008` | STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall, 2008. | 978-85-7605-119-0 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788576051190) (edição 4, Pearson Prentice Hall, 2008, this ISBN, translated by Daniel Vieira); the record gives no city | RSA keys, encryption and decryption: [RSA](../../security/notes/rsa.md) and the works [rsa](../../security/rsa/README.md) and [rsa/javascript](../../security/rsa/javascript/README.md); classical ciphers: [The substitution cipher](../../security/notes/substitution-cipher.md) |
| `imoniana2008` | IMONIANA, J. O. Auditoria de sistemas de informação. 2. ed. São Paulo: Atlas, 2008. | 978-85-224-5002-2 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788522450022) (edição 2, Atlas, 2008, this ISBN); the record gives no city, and the bibliography gives São Paulo | auditing of information systems; no work of this area uses it yet |
| `cormen2012` | CORMEN, Thomas H.; LEISERSON, Charles E.; RIVEST, Ronald L.; STEIN, Clifford. Algoritmos: teoria e prática. 3. ed. Rio de Janeiro: Elsevier, 2012. | 978-85-352-3699-6 | 2026-12-02, the [library of the Instituto Federal do Amapá](https://biblioteca.ifap.edu.br/bib/2135) (3. ed., Rio de Janeiro, Elsevier, 2012, the four authors, this ISBN); [Google Books](https://books.google.com.br/books?vid=ISBN9788535236996) gives the same edition, year and ISBN with GEN LTC as publisher | Huffman codes as a greedy algorithm: [Huffman coding](../../security/notes/huffman-coding.md) and the work [Huffman coding and a substitution cipher](../../security/huffman-and-substitution/README.md) |
| `cover2006` | COVER, Thomas M.; THOMAS, Joy A. Elements of Information Theory. 2. ed. Wiley, 2006. | 978-0-471-24195-9 | 2026-12-02, [Google Books](https://books.google.com/books?vid=ISBN9780471241959) (edition 2, John Wiley & Sons, 2006, the two authors, this ISBN) and [CiNii Books](https://ci.nii.ac.jp/ncid/BA77851944) (2nd ed, J. Wiley, c2006, the same ISBN); the records give no city | the Kraft inequality, entropy and Huffman codes: [Huffman coding](../../security/notes/huffman-coding.md) |

## Papers

| Key | Reference | DOI | Checked | Used for |
|---|---|---|---|---|
| `huffman1952` | HUFFMAN, David A. A Method for the Construction of Minimum-Redundancy Codes. Proceedings of the IRE, 40(9), 1098–1101, 1952. | 10.1109/JRPROC.1952.273898 | 2026-12-02, the Crossref record (title, author, volume 40, issue 9, pages 1098–1101, September 1952); the record gives no middle initial, which comes from reference 1 of RFC 1951 | the algorithm: [Huffman coding](../../security/notes/huffman-coding.md) and the work [Huffman coding and a substitution cipher](../../security/huffman-and-substitution/README.md) |
| `schwartz1964` | SCHWARTZ, Eugene S.; KALLICK, Bruce. Generating a canonical prefix encoding. Communications of the ACM, 7(3), 166–169, 1964. | 10.1145/363958.363991 | 2026-12-02, the Crossref record (title, authors, volume 7, issue 3, pages 166–169, March 1964) | canonical codes: [Huffman coding](../../security/notes/huffman-coding.md) and the work [Huffman coding and a substitution cipher](../../security/huffman-and-substitution/README.md) |
| `shannon1948` | SHANNON, C. E. A Mathematical Theory of Communication. Bell System Technical Journal, 27(3), 379–423, 1948. | 10.1002/j.1538-7305.1948.tb01338.x | 2026-12-02, the Crossref record (title, author, volume 27, issue 3, pages 379–423, July 1948); this is the first of the two parts of the paper, and the second is DOI 10.1002/j.1538-7305.1948.tb00917.x | entropy: [Huffman coding](../../security/notes/huffman-coding.md) |
| `shannon1949` | SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949. | 10.1002/j.1538-7305.1949.tb00928.x | 2026-12-02, the Crossref record (title, author, volume 28, issue 4, pages 656–715, October 1949) | simple substitution as a secrecy system: [The substitution cipher](../../security/notes/substitution-cipher.md) and the work [Huffman coding and a substitution cipher](../../security/huffman-and-substitution/README.md); redundancy and the unicity distance: [Frequency analysis](../../security/notes/frequency-analysis.md) and the work [Breaking the substitution cipher](../../security/breaking-substitution/README.md) |
| `jakobsen1995` | JAKOBSEN, Thomas. A fast method for cryptanalysis of substitution ciphers. Cryptologia, 19(3), 265–274, 1995. | 10.1080/0161-119591883944 | 2026-12-02, the Crossref record (title, author, volume 19, issue 3, pages 265–274, July 1995) | the attack on the table of pairs by exchanges of two letters: [Frequency analysis](../../security/notes/frequency-analysis.md) and the work [Breaking the substitution cipher](../../security/breaking-substitution/README.md) |

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `git-docs` | GIT. Reference manual: git-commit, git-tag and git-config. | <https://git-scm.com/docs/git-commit>, <https://git-scm.com/docs/git-tag> and <https://git-scm.com/docs/git-config>, the pages of the latest Git release; the tutorial was run with Git 2.47.3 | 2026-11-30 | `git commit -S`, `git tag -s`, `git tag -v` and `user.signingkey` in the [GPG tutorial](../../security/free-theme-tutorial/tutorial/README.md) |
| `gnupg-manual` | THE GNUPG PROJECT. Using the GNU Privacy Guard: OpenPGP Key Management; Operational GPG Commands; GPG Configuration Options. | <https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html>, <https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html> and <https://www.gnupg.org/documentation/manuals/gnupg/GPG-Configuration-Options.html>; the tutorial was run with GnuPG 2.4.7 | 2026-11-30 | `--gen-key`, `--list-secret-keys`, `--keyid-format` and `--export` in the [GPG tutorial](../../security/free-theme-tutorial/tutorial/README.md) |
| `github-signing` | GITHUB. GitHub Docs: Managing commit signature verification. | <https://docs.github.com/en/authentication/managing-commit-signature-verification>, with the page [Adding a GPG key to your GitHub account](https://docs.github.com/en/authentication/managing-commit-signature-verification/adding-a-gpg-key-to-your-github-account); the pages show no version | 2026-11-30 | adding the public key to GitHub, in the [GPG tutorial](../../security/free-theme-tutorial/tutorial/README.md) |
| `rfc1951` | DEUTSCH, P. DEFLATE Compressed Data Format Specification version 1.3. RFC 1951, May 1996. | <https://www.rfc-editor.org/rfc/rfc1951.txt>, DOI 10.17487/RFC1951; no later RFC updates it or makes it obsolete | 2026-12-02 | Huffman codes stored by their lengths, section 3.2.2: [Huffman coding](../../security/notes/huffman-coding.md) and the work [Huffman coding and a substitution cipher](../../security/huffman-and-substitution/README.md) |

## Datasets

Datasets are listed in [`docs/datasets.md`](../datasets.md), with licence and checksum.

## Not verified yet

- HOGLUND, G.; MCGRAW, G. Como Quebrar Códigos: A Arte de Explorar (e Proteger) Software. 1. ed. Makron
  Books, 2005. [Google Books](https://books.google.com.br/books?vid=ISBN9788534615464) shows ISBN
  978-85-346-1546-4 and the publisher Makron, but no edition and no year.
- SCHMIDT, P.; ARIMA, C. H.; SANTOS, J. L. dos. Fundamentos de Auditoria de Sistemas. 1. ed. Atlas, 2006.
  [Google Books](https://books.google.com.br/books?vid=ISBN9788522442515) shows ISBN 978-85-224-4251-5,
  Atlas, 2006, as volume 9 of Coleção resumos de contabilidade, but only Paulo Schmidt as author and no
  edition.
