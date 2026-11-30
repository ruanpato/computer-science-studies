# Security: references

The books come from the bibliography of the course on security and auditing of systems. Each ISBN-13 was
found in the records named under "Checked", for the edition given, and its check digit was computed again.
Where a record differs from the bibliography, the table says so.

## Books

| Key | Reference | ISBN-13 | Checked | Used for |
|---|---|---|---|---|
| `paar2010` | PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed. Berlin, Heidelberg: Springer, 2010. DOI 10.1007/978-3-642-04101-3. | 978-3-642-04101-3 | 2026-11-30, [Springer Nature Link](https://link.springer.com/book/10.1007/978-3-642-04101-3) (edition number 1, © 2010, this eBook ISBN and DOI; chapter 6, Introduction to Public-Key Cryptography, and chapter 7, The RSA Cryptosystem) and [CiNii Books](https://ci.nii.ac.jp/ncid/BB00628325) (Springer, Berlin, c2010, print ISBN 978-3-642-04100-6, "foreword by Bart Preneel"). The bibliography gives the authors as Paar, Petzl and Preneel and the edition as the 2nd; the records give Paar and Pelzl, with a foreword by Preneel, and the 1st edition for 2010 | RSA keys, encryption and decryption: [RSA](../../security/notes/rsa.md) and the works [rsa](../../security/rsa/README.md) and [rsa/javascript](../../security/rsa/javascript/README.md) |
| `stallings2008` | STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall, 2008. | 978-85-7605-119-0 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788576051190) (edição 4, Pearson Prentice Hall, 2008, this ISBN, translated by Daniel Vieira); the record gives no city | RSA keys, encryption and decryption: [RSA](../../security/notes/rsa.md) and the works [rsa](../../security/rsa/README.md) and [rsa/javascript](../../security/rsa/javascript/README.md) |
| `imoniana2008` | IMONIANA, J. O. Auditoria de sistemas de informação. 2. ed. São Paulo: Atlas, 2008. | 978-85-224-5002-2 | 2026-11-30, [Google Books](https://books.google.com.br/books?vid=ISBN9788522450022) (edição 2, Atlas, 2008, this ISBN); the record gives no city, and the bibliography gives São Paulo | auditing of information systems; no work of this area uses it yet |

## Papers

None yet.

## Standards, manuals and documentation

| Key | Reference | URL and version | Checked | Used for |
|---|---|---|---|---|
| `git-docs` | GIT. Reference manual: git-commit, git-tag and git-config. | <https://git-scm.com/docs/git-commit>, <https://git-scm.com/docs/git-tag> and <https://git-scm.com/docs/git-config>, the pages of the latest Git release; the tutorial was run with Git 2.47.3 | 2026-11-30 | `git commit -S`, `git tag -s`, `git tag -v` and `user.signingkey` in the [GPG tutorial](../../security/free-theme-tutorial/tutorial/README.md) |
| `gnupg-manual` | THE GNUPG PROJECT. Using the GNU Privacy Guard: OpenPGP Key Management; Operational GPG Commands; GPG Configuration Options. | <https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html>, <https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html> and <https://www.gnupg.org/documentation/manuals/gnupg/GPG-Configuration-Options.html>; the tutorial was run with GnuPG 2.4.7 | 2026-11-30 | `--gen-key`, `--list-secret-keys`, `--keyid-format` and `--export` in the [GPG tutorial](../../security/free-theme-tutorial/tutorial/README.md) |
| `github-signing` | GITHUB. GitHub Docs: Managing commit signature verification. | <https://docs.github.com/en/authentication/managing-commit-signature-verification>, with the page [Adding a GPG key to your GitHub account](https://docs.github.com/en/authentication/managing-commit-signature-verification/adding-a-gpg-key-to-your-github-account); the pages show no version | 2026-11-30 | adding the public key to GitHub, in the [GPG tutorial](../../security/free-theme-tutorial/tutorial/README.md) |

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
