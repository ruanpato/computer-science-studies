[English](README.md) · **Português**

# Quebrar uma chave RSA pequena, em JavaScript

O `rsa.js` é o programa de [rsa](../README.pt-BR.md) escrito em JavaScript, como um ES module rodado com
Node.js. Dada uma chave pública RSA $(n, e)$ e um texto cifrado $c$, ele fatora $n$ para obter
$\varphi(n)$, calcula o expoente privado $d$ como o inverso de $e$ módulo $\varphi(n)$ com o algoritmo de
Euclides estendido, e imprime a mensagem $c^d \bmod n$. Mostra os mesmos passos da versão em C, e o que
muda quando os números são números do JavaScript.

| | |
|---|---|
| Área | [Segurança](../../README.pt-BR.md) |
| Linguagem e ferramentas | JavaScript (ES module), Node.js, prettier, eslint |
| Roda em | `node` |

## O que pede

O mesmo que [rsa](../README.pt-BR.md#o-que-pede): recuperar a chave privada a partir de uma chave pública
cujo módulo é pequeno o bastante para ser fatorado, e ler a mensagem.

- ler $n$, $e$ e $c$ da primeira linha do arquivo dado como argumento;
- achar $\varphi(n)$ fatorando $n$;
- achar $d$, o inverso de $e$ módulo $\varphi(n)$;
- imprimir a mensagem $m = c^d \bmod n$.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run security/rsa/javascript test                               # confere o formato e o lint, e roda as conferências
./run security/rsa/javascript run ../tests/cases/textbook.in     # decifra um caso: imprime 65
./run security/rsa/javascript shell                              # abre um shell na imagem node
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O caminho do arquivo é relativo a
`security/rsa/javascript`, a pasta do trabalho.

### Nativamente

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Node.js; `prettier` e `eslint` no path para os testes (`npm install --global prettier eslint`) | `node rsa.js ../tests/cases/textbook.in`, e `sh tests/run-tests.sh` |
| macOS | Node.js, do nodejs.org ou do Homebrew | `node rsa.js ../tests/cases/textbook.in` |
| Windows | Node.js, do nodejs.org | `node rsa.js ../tests/cases/textbook.in` |

O `node rsa.js` foi conferido dentro do contêiner, com o Node.js 26.13, e no Windows, com o Node.js 24.20;
o `sh tests/run-tests.sh` foi conferido só dentro do contêiner, com o prettier 3.10 e o eslint 10.15. Nada
foi conferido no macOS.

### Exemplo

```text
$ node rsa.js ../tests/cases/textbook.in
65
$ node rsa.js ../tests/cases/five-digit-primes.in
123456
$ node rsa.js
usage: node rsa.js <file>, where the first line of the file is "n e c"
```

## Conceitos

Os passos são os de [rsa](../README.pt-BR.md#conceitos): a função totiente de Euler por divisões sucessivas
na `calculatePhi`, o algoritmo de Euclides estendido na `extendedGCD` e na `multiplicativeInverse`, e o
eleva-e-multiplica na `fastExp`. O que é próprio do JavaScript:

- **Números.** Um número do JavaScript é um ponto flutuante de 64 bits, exato para inteiros até $2^{53}$.
  Os produtos da `fastExp` chegam a $n^2$, então ela multiplica como `BigInt` e converte o resto de volta
  em número.
- **Operadores de bits.** `q & 1` e `q >> 1` convertem o operando num inteiro de 32 bits com sinal, então o
  expoente que a `fastExp` lê bit a bit tem de ficar abaixo de $2^{31}$.

```mermaid
flowchart LR
    F["arquivo: n e c"] --> P["calculatePhi(n)"]
    P --> D["multiplicativeInverse(e, φ)"]
    D --> M["fastExp(c, d, n)<br/>produtos em BigInt"]
    M --> O["m"]
```

A explicação completa, com um exemplo resolvido de cada passo, está em [RSA](../../notes/rsa.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda estas conferências:

- `format`: `rsa.js`, `eslint.config.js` e `package.json` seguem o prettier, com a indentação do
  `.editorconfig` do repositório;
- `lint`: `rsa.js` e `eslint.config.js` passam nas regras do `eslint.config.js`: `no-undef`,
  `no-unused-vars`, `no-redeclare`, `no-shadow`, `no-var`, `prefer-const` e `eqeqeq`;
- `no-file`: sem argumento, o programa imprime como chamá-lo e sai com 2;
- uma conferência por arquivo de `../tests/cases/`, comparada com `../tests/expected/`, os arquivos com
  que o `rsa.c` é conferido: os dois programas dão a mesma mensagem para o mesmo caso. Os cinco casos estão
  listados em [rsa](../README.pt-BR.md#testes).

```sh
./run security/rsa/javascript test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.
O `sh tests/run-tests.sh --record` escreve de novo o `tests/expected/`; os arquivos dos casos são do
trabalho em C e não são escritos.

## Limitações

- O expoente que a `fastExp` recebe, $d$, tem de ficar abaixo de $2^{31}$, por causa de `q & 1` e
  `q >> 1`. Com $n = 9\,999\,999\,967$, $e = 65537$ e $c = 12345$, $d = 5\,251\,079\,525$, e o programa imprime
  $4\,969\,342\,194$ em vez de $3\,206\,150\,494$.
- A `calculatePhi` e a `extendedGCD` trabalham com números, que só são exatos até $2^{53}$.
- Os números têm de estar separados por exatamente um espaço: com dois espaços entre eles o programa
  imprime 1.
- Um arquivo que não pode ser lido para o programa com o stack trace do Node.js; um arquivo vazio imprime 1.
- Nada confere se $e$ tem inverso módulo $\varphi(n)$: com $n = 3233$, $e = 2$ e $c = 2790$ ele imprime
  2790, que não é mensagem nenhuma.
- É o RSA de livro, sem preenchimento, e só decifra, como a versão em C.

## Referências

- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed.
  Springer, 2010. Capítulo 7, The RSA Cryptosystem.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall,
  2008.

Onde e quando cada entrada foi conferida está nas [referências de segurança](../../../docs/references/security.md).
