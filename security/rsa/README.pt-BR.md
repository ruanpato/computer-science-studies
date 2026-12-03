[English](README.md) · **Português**

# Quebrar uma chave RSA pequena

Dada uma chave pública RSA $(n, e)$ e um texto cifrado $c$, o `rsa.c` acha a chave privada e imprime a
mensagem. Ele fatora $n$ para obter $\varphi(n)$, calcula o expoente privado $d$ como o inverso de $e$
módulo $\varphi(n)$ com o algoritmo de Euclides estendido, e calcula $c^d \bmod n$ por
eleva-e-multiplica. Mostra cada passo do RSA, e por que o módulo tem de ser grande: quando $n$ tem nove
dígitos, a chave privada fica a umas dez mil divisões de distância.

| | |
|---|---|
| Área | [Segurança](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), GCC, Make, Valgrind (Memcheck), clang-format |
| Roda em | `c-cpp` |

## O que pede

Alguém publicou uma chave pública RSA com um módulo pequeno o bastante para ser fatorado, e uma mensagem
cifrada com ela. O programa tem de recuperar a chave privada a partir da pública e ler a mensagem.

- ler o módulo $n$, o expoente público $e$ e o texto cifrado $c$, numa linha da entrada padrão;
- achar $\varphi(n)$ fatorando $n$;
- achar $d$, o inverso de $e$ módulo $\varphi(n)$;
- imprimir a mensagem $m = c^d \bmod n$.

O mesmo programa em JavaScript é o trabalho [rsa/javascript](javascript/README.pt-BR.md), e os dois são
conferidos com os mesmos casos.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run security/rsa test                                          # compila, confere o formato e roda as conferências
./run security/rsa run < security/rsa/tests/cases/textbook.in    # decifra um caso: imprime 65
echo "143 7 81" | ./run security/rsa run                         # n = 143, e = 7, c = 81: imprime 42
./run security/rsa shell                                         # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O PowerShell não tem `<`, então mande a
entrada pelo pipe:

```powershell
Get-Content security\rsa\tests\cases\textbook.in | .\run.ps1 security/rsa run    # imprime 65
"143 7 81" | .\run.ps1 security/rsa run                                          # imprime 42
```

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind` e `clang-format` para os testes | `make && build/rsa < tests/cases/textbook.in`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode (`xcode-select --install`) | `make && build/rsa < tests/cases/textbook.in` |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

```text
$ echo "3233 17 2790" | build/rsa
65
$ build/rsa < tests/cases/five-digit-primes.in
123456
$ echo "3233 2753 65" | build/rsa
2790
$ echo "3233 2 2790" | build/rsa
error: e = 2 has no inverse modulo phi(n) = 3120, so there is no private key
```

O terceiro comando dá o expoente privado $d = 2753$ no lugar de $e$: o programa então acha $17$ como inverso
e cifra 65, a mensagem da primeira linha, de volta em 2790. No último, $e = 2$ e $\varphi(3233) = 3120$ são
os dois pares, então não existe $d$; o programa diz isso e sai com 1, como faz quando a entrada não é de três
inteiros com $n > 1$, $e > 0$ e $c \ge 0$.

## Conceitos

- **Chaves RSA.** Dois primos $p$ e $q$ dão o módulo $n = pq$ e $\varphi(n) = (p - 1)(q - 1)$. O expoente
  público $e$ não tem fator em comum com $\varphi(n)$, e o expoente privado é $d = e^{-1} \bmod \varphi(n)$.
  Uma mensagem $m < n$ é cifrada como $c = m^e \bmod n$ e decifrada como $m = c^d \bmod n$.
- **A função totiente de Euler por divisões sucessivas.** A `calculate_phi` divide $n$ por $2, 3, \dots$ até
  $\sqrt{n}$ e aplica $\varphi(n) = n \prod_{p \mid n} (1 - 1/p)$, um fator primo por vez. Faz $O(\sqrt{n})$
  divisões: umas 10.000 no maior caso daqui, e muito mais do que se pode fazer um dia para os módulos de
  2048 bits usados hoje.
- **Algoritmo de Euclides estendido.** A `extended_gcd` acha $x$ e $y$ com $ex + \varphi(n) y = 1$, então
  $x \bmod \varphi(n)$ é $d$. Leva $O(\log \varphi(n))$ passos. Ela também deixa $\gcd(e, \varphi(n))$ em
  `d`; quando ele não é 1, $e$ não tem inverso e o programa para com um erro.
- **Eleva-e-multiplica.** A `fast_exp` lê os bits do expoente a partir do menor, eleva a base ao quadrado a
  cada bit e a multiplica no resultado quando o bit é 1: $O(\log d)$ multiplicações em vez de $d$.

```mermaid
flowchart LR
    I["n e c"] --> P["calculate_phi(n)<br/>divisões sucessivas"]
    P --> D["multiplicative_inverse(e, φ)<br/>Euclides estendido"]
    D --> M["fast_exp(c, d, n)<br/>eleva-e-multiplica"]
    M --> O["m"]
```

A explicação completa, com um exemplo resolvido de cada passo, está em [RSA](../notes/rsa.pt-BR.md).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build`: a compilação com `gcc -std=gnu11 -Wall -Wextra -Wpedantic` não imprime aviso;
- `format`: o `rsa.c` segue o `.clang-format` do repositório;
- `memcheck`: no caso `textbook`, o Memcheck, o detector de erros de memória do Valgrind, não acha leitura
  nem escrita inválida nem vazamento;
- `undefined`: cada caso roda com uma compilação sob o UndefinedBehaviorSanitizer (`make build/rsa-ubsan`),
  e nenhum estoura um `int` nem divide por zero;
- uma conferência por arquivo de `tests/cases/`: a mensagem que o programa imprime, ou o erro, e o código
  de saída. Cada caso roda sob `timeout 60`, então um caso que não termina falha com código de saída 124.

| Caso | $n = p \cdot q$ | $e$ | $c$ | $d$ | Mensagem |
|---|---|---|---|---|---|
| `two-digit-primes` | $143 = 11 \cdot 13$ | 7 | 81 | 103 | 42 |
| `textbook` | $3233 = 61 \cdot 53$ | 17 | 2790 | 2753 | 65 |
| `three-digit-primes` | $11413 = 101 \cdot 113$ | 3533 | 5761 | 6597 | 9726 |
| `four-digit-primes` | $1022117 = 1009 \cdot 1013$ | 65537 | 517537 | 832193 | 2023 |
| `five-digit-primes` | $100160063 = 10007 \cdot 10009$ | 65537 | 57043641 | 35910881 | 123456 |
| `large-totient` | $`1\,433\,895\,289 = 37747 \cdot 37987`$ | 65537 | $`1\,067\,818\,341`$ | $`714\,229\,721`$ | 271828 |
| `largest-int-prime` | $`2^{31} - 1 = 2\,147\,483\,647`$, um primo | 65537 | $`240\,663\,796`$ | $`1\,431\,677\,609`$ | 31415926 |

No `large-totient`, $\varphi(n)$ passa de $2^{30}$, então $x + \varphi(n)$ não cabe mais num `int`; no
`largest-int-prime`, as divisões sucessivas vão até 46340, o maior $i$ com $i^2$ abaixo de $2^{31}$. Os
outros casos conferem a entrada:

| Caso | Entrada | O que o programa imprime |
|---|---|---|
| `extra-spaces` | o caso `textbook`, com dois espaços e duas tabulações entre os números | 65 |
| `empty` | nada | `error: the input must be three integers "n e c" with n > 1, e > 0 and c >= 0`, código de saída 1 |
| `zero-modulus` | `0 17 2790` | o mesmo erro |
| `no-inverse` | `3233 2 2790` | `error: e = 2 has no inverse modulo phi(n) = 3120, so there is no private key`, código de saída 1 |

O trabalho [rsa/javascript](javascript/README.pt-BR.md) roda o `rsa.js` nos mesmos casos e compara com os
mesmos arquivos esperados, então os dois programas decifram cada caso na mesma mensagem.

```sh
./run security/rsa test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.
O `sh tests/run-tests.sh --record` escreve de novo os arquivos esperados a partir do que o programa imprime
agora.

## Limitações

- $n$, $e$ e $c$ são lidos como `int` com o `scanf`, então têm de ficar abaixo de $2^{31}$; um valor maior
  estoura sem aviso, e o programa trabalha com outro número.
- O erro da entrada não diz qual dos três números está errado.
- É o RSA de livro, sem preenchimento, então a mesma mensagem sempre dá o mesmo texto cifrado; o RSA usado
  de verdade preenche a mensagem antes (OAEP, na cifração).
- Só decifra; não gera chaves. [Algoritmos aleatorizados](../../probability-and-statistics/randomised-algorithms/README.pt-BR.md)
  sorteia primos para chaves deste tamanho, e os testes de lá mandam 306 mensagens por este programa.

## Referências

- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed.
  Springer, 2010. Capítulo 6, Introduction to Public-Key Cryptography, e capítulo 7, The RSA Cryptosystem.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall,
  2008.

Onde e quando cada entrada foi conferida está nas [referências de segurança](../../docs/references/security.md).
