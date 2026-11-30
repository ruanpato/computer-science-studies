[English](README.md) · **Português**

# Tutorial #

Este é um trabalho sobre certificados digitais.

## Sumário ##

- [Tutorial](#tutorial)
  - [Sumário](#sumário)
  - [Início rápido](#início-rápido)
  - [Referência](#referência)

## Início rápido ##

- Gere a chave:

```bash
gpg --default-new-key-algo ed25519 --gen-key
```

- **Informe o seu nome;**
- **Informe o e-mail que você usa nos commits do GitHub;**
- **Defina uma senha para esta chave.**

```bash
gpg --list-secret-keys --keyid-format LONG
```

- **Copie o que vem depois da / e antes da data, na linha sec**;

Ex.:

```bash
sec   ed25519/0123456789ABCDEF 2021-05-22 [SC] [expires: 2021-08-10]
      FEDCBA9876543210FEDCBA980123456789ABCDEF
uid                 [ultimate] Hubot
```

- ID da chave GPG: "0123456789ABCDEF".

Digite:

```bash
gpg --armor --export 0123456789ABCDEF
```

Vai aparecer algo assim:

```bash
-----BEGIN PGP PUBLIC KEY BLOCK-----

Public key osajkoiasjfioaskjfoaskfoaskfoaskfoaskfoasjfioashofjsdoiu423y58923u96621912_21391285912412897415u41
-----END PGP PUBLIC KEY BLOCK-----
```

Copie o conteúdo e [adicione ao GitHub](https://docs.github.com/pt/authentication/managing-commit-signature-verification/adding-a-gpg-key-to-your-github-account).

Depois, configure a chave GPG no Git com o ID dela, como no exemplo abaixo:

**Para todos os repositórios:**

```bash
git config --global user.signingkey 0123456789ABCDEF
```

**Só para o projeto atual:**

```bash
git config user.signingkey 0123456789ABCDEF
```

Para assinar um commit, use a opção -S:

```bash
git commit -S -m "commit signed"
```

Para assinar uma tag, use a opção -s:

```bash
git tag -s v14.20
```

Para verificar a assinatura de uma tag, use a opção -v:

```bash
git tag -v v14.20
```


## Referência ##

- [GitHub Docs](https://docs.github.com/pt/authentication/managing-commit-signature-verification)
