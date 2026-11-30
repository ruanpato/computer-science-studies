**English** · [Português](README.pt-BR.md)

# Tutorial #

This is a homework about Digital Certificates.

## Summary ##

- [Tutorial](#tutorial)
  - [Summary](#summary)
  - [Quick start](#quick-start)
  - [Reference](#reference)

## Quick start ##

- Generate:

```bash
gpg --default-new-key-algo ed25519 --gen-key
```

- **Set your name;**
- **Set your Github commit email;**
- **Set an password to this key.**

```bash
gpg --list-secret-keys --keyid-format LONG
```

- **Copy content that are after / and previous date of sec**;

Ex:

```bash
sec   ed25519/0123456789ABCDEF 2021-05-22 [SC] [expires: 2021-08-10]
      FEDCBA9876543210FEDCBA980123456789ABCDEF
uid                 [ultimate] Hubot
```

- GPG key ID: "0123456789ABCDEF".

Type:

```bash
gpg --armor --export 0123456789ABCDEF
```

Will appear something like this:

```bash
-----BEGIN PGP PUBLIC KEY BLOCK-----

Public key osajkoiasjfioaskjfoaskfoaskfoaskfoaskfoasjfioashofjsdoiu423y58923u96621912_21391285912412897415u41
-----END PGP PUBLIC KEY BLOCK-----
```

Copy the content and [add to github](https://docs.github.com/en/authentication/managing-commit-signature-verification/adding-a-gpg-key-to-your-github-account).

After that add the GPG key on git using GPG key ID as the below example:

**Global scope:**

```bash
git config --global user.signingkey 0123456789ABCDEF
```

**Project scope:**

```bash
git config user.signingkey 0123456789ABCDEF
```

To sign commit use -S flag like:

```bash
git commit -S -m "commit signed"
```

To sign a tag use -s flag:

```bash
git tag -s v14.20
```

To verify the signature of a tag use -v flag:

```bash
git tag -v v14.20
```


## Reference ##

- [Github Docs](https://docs.github.com/en/authentication/managing-commit-signature-verification)
