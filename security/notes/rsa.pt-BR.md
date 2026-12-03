[English](rsa.md) · **Português**

# RSA

O RSA é uma cifra de chave pública: qualquer um pode cifrar com a chave pública $(n, e)$, e só quem tem o
expoente privado $d$ consegue decifrar. Este texto explica como as chaves são feitas, como a cifração e a
decifração funcionam e por que uma desfaz a outra, e por que um módulo pequeno entrega a chave privada, que
é o que os programas desta área fazem.

**Antes de ler:** a divisão inteira e o resto dela, $a \bmod n$; números primos; o máximo divisor comum,
$\gcd(a, b)$.
**Neste repositório:** [quebrar uma chave RSA pequena](../rsa/README.pt-BR.md), em C, e
[o mesmo em JavaScript](../rsa/javascript/README.pt-BR.md). O [tutorial de GPG](../free-theme-tutorial/tutorial/README.pt-BR.md)
assina commits com uma chave Ed25519, que é criptografia de chave pública de outra família.

## Geração das chaves

Dois primos secretos formam um módulo público; dois expoentes, um público e um privado, desfazem um ao
outro módulo um número que só quem conhece os primos consegue calcular.

### Como funciona

1. Escolha dois primos distintos $p$ e $q$.
2. O módulo é $n = pq$.
3. Calcule a função totiente de Euler, $\varphi(n) = (p - 1)(q - 1)$.
4. Escolha o expoente público $e$, com $1 < e < \varphi(n)$ e $\gcd(e, \varphi(n)) = 1$.
5. Calcule o expoente privado $d = e^{-1} \bmod \varphi(n)$: o número em $[1, \varphi(n))$ com
   $e \cdot d \equiv 1 \pmod{\varphi(n)}$.

A chave pública é $(n, e)$. A chave privada é $d$; $p$, $q$ e $\varphi(n)$ também têm de ficar em
segredo, porque qualquer um deles dá $d$.

### Exemplo resolvido

Com $p = 11$ e $q = 13$:

- $n = 11 \cdot 13 = 143$;
- $\varphi(143) = 10 \cdot 12 = 120$;
- $e = 7$, porque $\gcd(7, 120) = 1$;
- $d = 103$, porque $7 \cdot 103 = 721 = 6 \cdot 120 + 1$.

Esta é a chave do caso `two-digit-primes` dos testes.

### A função totiente de Euler

$\varphi(n)$ conta os inteiros em $[1, n]$ que não têm fator em comum com $n$. Para qualquer $n$ com
fatores primos distintos $p_1, \dots, p_k$,

$$
\varphi(n) = n \prod_{i=1}^{k} \left(1 - \frac{1}{p_i}\right),
$$

e para $n = pq$ isso dá $(p - 1)(q - 1)$: dos $pq$ números, os $q$ múltiplos de $p$ e os $p$ múltiplos de
$q$ têm fator em comum com $n$, e o próprio $pq$ foi contado duas vezes.

A `calculate_phi` do [`rsa.c`](../rsa/rsa.c) aplica o produto um primo por vez. Ela testa
$i = 2, 3, \dots$ enquanto $i^2 \le n$; quando $i$ divide $n$, tira $i$ de $n$ e faz
`result -= result / i`, que é $\text{result} \cdot (1 - 1/i)$. O que sobra de $n$ acima de 1 no fim é um
último primo. Para $n = 143$:

| $i$ | divide? | $n$ depois | result |
|---|---|---|---|
| 2 a 10 | não | 143 | 143 |
| 11 | sim | 13 | $143 - 143/11 = 130$ |
| 12 | $12^2 > 13$: o laço para | 13 | 130 |
| último primo, 13 | | | $130 - 130/13 = 120$ |

### O algoritmo de Euclides estendido

O algoritmo de Euclides acha $\gcd(a, b)$ a partir de $\gcd(a, b) = \gcd(b, a \bmod b)$ e
$\gcd(a, 0) = a$. A versão estendida acha também inteiros $x$ e $y$ com

$$
a x + b y = \gcd(a, b).
$$

Com $a = e$ e $b = \varphi(n)$ o mdc é 1, então $e x \equiv 1 \pmod{\varphi(n)}$ e $`d = x \bmod
\varphi(n)`$.

```text
extended_gcd(a, b):
    se b = 0: devolve x = 1, y = 0                # a·1 + 0·0 = a
    x1, y1 = extended_gcd(b, a mod b)             # b·x1 + (a mod b)·y1 = g
    devolve x = y1, y = x1 − ⌊a / b⌋ · y1         # porque a mod b = a − ⌊a/b⌋·b
```

Para $e = 7$ e $\varphi(n) = 120$, as chamadas descem até $(1, 0)$ e as respostas voltam subindo:

| Chamada $(a, b)$ | $\lfloor a/b \rfloor$ | $x$ | $y$ | Conferência: $ax + by$ |
|---|---|---|---|---|
| $(1, 0)$ | | 1 | 0 | $1$ |
| $(7, 1)$ | 7 | 0 | $1 - 7 \cdot 0 = 1$ | $0 + 1 = 1$ |
| $(120, 7)$ | 17 | 1 | $0 - 17 \cdot 1 = -17$ | $120 - 119 = 1$ |
| $(7, 120)$ | 0 | $-17$ | $1 - 0 \cdot (-17) = 1$ | $-119 + 120 = 1$ |

Então $x = -17$, e $d = -17 \bmod 120 = 103$. Em C e em JavaScript, `-17 % 120` é $-17$, e é por isso que
a `multiplicative_inverse` devolve `(x % m + m) % m`.

### Custo

No algoritmo de Euclides, o maior número cai pelo menos à metade a cada dois passos, então ele leva
$O(\log \varphi(n))$ passos. As divisões sucessivas da `calculate_phi` levam até $\sqrt{n}$ passos; essa é
a parte que não escala, e a razão de o RSA ser seguro (veja
[quebrar uma chave pequena](#quebrar-uma-chave-pequena)).

## Cifração e decifração

Uma mensagem é um número $m$ com $0 \le m < n$. Cifrar e decifrar são a mesma operação, uma potência
modular, com os dois expoentes:

$$
c = m^e \bmod n, \qquad m = c^d \bmod n.
$$

```mermaid
sequenceDiagram
    participant A as Alice
    participant B as Bob
    B->>B: faz p, q, n, e, d; guarda d em segredo
    B->>A: chave pública (n, e) = (143, 7)
    A->>A: c = 42^7 mod 143 = 81
    A->>B: c = 81
    B->>B: m = 81^103 mod 143 = 42
```

### Por que a decifração desfaz a cifração

Como $e d \equiv 1 \pmod{\varphi(n)}$, existe um inteiro $k$ com $e d = 1 + k \varphi(n)$. O teorema de
Euler diz que $m^{\varphi(n)} \equiv 1 \pmod n$ quando $\gcd(m, n) = 1$, então

$$
c^d \equiv \left(m^e\right)^d = m^{1 + k \varphi(n)} = m \cdot \left(m^{\varphi(n)}\right)^k \equiv m \cdot 1^k = m \pmod n.
$$

O resultado vale também quando $m$ é múltiplo de $p$ ou de $q$, pelo mesmo argumento módulo $p$ e módulo
$q$ separadamente. E como $e$ e $d$ fazem o mesmo papel, cifrar com $d$ e decifrar com $e$ também funciona,
que é como as assinaturas RSA funcionam: veja [certificados e confiança](certificates.pt-BR.md).

### Eleva-e-multiplica

$81^{103}$ tem uns 200 dígitos, e um expoente de 2048 bits dá um número que nenhum computador conseguiria
escrever. O truque é reduzir módulo $n$ depois de cada multiplicação e usar os bits do expoente:
$`m^{d} = \prod_{i \,:\, d_i = 1} m^{2^i}`$, onde $d_i$ é o bit $i$ de $d$, e cada $m^{2^{i+1}}$ é o quadrado
de $m^{2^i}$.

```text
fast_exp(p, q, m):            # p^q mod m
    r = 1
    enquanto q > 0:
        se q é ímpar: r = r · p mod m
        p = p · p mod m
        q = q / 2, arredondado para baixo
    devolve r
```

Para $81^{103} \bmod 143$, com $103 = 1100111_2$, lido a partir do bit mais baixo:

| Bit $i$ | $d_i$ | $p = 81^{2^i} \bmod 143$ | $r$ depois do passo |
|---|---|---|---|
| 0 | 1 | 81 | 81 |
| 1 | 1 | $81^2 \bmod 143 = 126$ | $81 \cdot 126 \bmod 143 = 53$ |
| 2 | 1 | $126^2 \bmod 143 = 3$ | $53 \cdot 3 \bmod 143 = 16$ |
| 3 | 0 | 9 | 16 |
| 4 | 0 | 81 | 16 |
| 5 | 1 | 126 | $16 \cdot 126 \bmod 143 = 14$ |
| 6 | 1 | 3 | $14 \cdot 3 \bmod 143 = 42$ |

Sete quadrados e cinco multiplicações em vez de 102 multiplicações.

### Custo

Para um expoente de $b$ bits, o eleva-e-multiplica faz $b$ quadrados e no máximo $b$ multiplicações, todas
de números abaixo de $n$, então $O(b)$ multiplicações. Cada produto fica abaixo de $n^2$, com o dobro dos
bits de $n$: a `fast_exp` do `rsa.c` multiplica como `long long`, e a `fastExp` do `rsa.js`, como
`BigInt`.

### No código

```c
for (; q; q >>= 1) {
    if (q & 1)
        r = (r * p) % m;
    p = (p * p) % m;
}
```

## Quebrar uma chave pequena

Quem consegue fatorar $n$ obtém $p$ e $q$, depois $\varphi(n)$, depois $d$, exatamente como fez o dono da
chave. É só isso que os programas desta área fazem:

```mermaid
flowchart LR
    K["chave pública (n, e)"] --> F["fatorar n<br/>divisões sucessivas"]
    F --> PH["φ(n)"]
    PH --> D["d = e⁻¹ mod φ(n)<br/>Euclides estendido"]
    C["texto cifrado c"] --> M
    D --> M["m = c^d mod n<br/>eleva-e-multiplica"]
```

As divisões sucessivas precisam de até $\sqrt{n}$ divisões, então, para um módulo de $b$ bits, umas
$2^{b/2}$:

| $n$ | Bits | Divisões, mais ou menos |
|---|---|---|
| $143$ | 8 | 11 |
| $100160063 = 10007 \cdot 10009$ | 27 | $10^4$ |
| um módulo de 2048 bits | 2048 | $2^{1024} \approx 10^{308}$ |

Existem métodos de fatoração muito mais rápidos que as divisões sucessivas, mas não se conhece nenhum que
fatore um módulo de 2048 bits num computador clássico em tempo útil. O algoritmo de Shor fatoraria num
computador quântico grande, e é para isso que a criptografia pós-quântica se prepara.

## Erros comuns

- **Um $e$ sem inverso.** Se $\gcd(e, \varphi(n)) \ne 1$, não existe $d$, e o algoritmo de Euclides
  estendido ainda dá um $x$. Os programas conferem o mdc: com $n = 3233$, $e = 2$ e $c = 2790$ eles param
  com um erro em vez de imprimir um número.
- **Um resto negativo.** Em C e em JavaScript, o algoritmo de Euclides estendido pode dar um $x$ negativo,
  e o `%` mantém o sinal; some o módulo antes do último `%`.
- **Estouro.** $m^e$ tem de ser reduzido depois de cada produto, e o produto de dois números abaixo de $n$
  precisa do dobro dos bits de $n$. Até uma soma ou um teste pode estourar: `x % m + m` pode passar de
  $2^{31}$ quando $\varphi(n)$ passa de $2^{30}$, e `i * i <= n` passa quando $n$ chega perto de $2^{31}$,
  então o `rsa.c` soma como `long long` e testa `i <= n / i` (veja os
  [testes](../rsa/README.pt-BR.md#testes)).
- **Uma mensagem do tamanho de $n$.** A decifração dá $m \bmod n$, então uma mensagem $m \ge n$ volta como
  outro número.
- **RSA sem preenchimento.** O RSA de livro é determinístico, então a mesma mensagem sempre dá o mesmo
  texto cifrado, e uma mensagem adivinhada pode ser conferida cifrando-a. O RSA usado de verdade preenche a
  mensagem com bytes aleatórios antes, e vem de uma biblioteca, não de código próprio.

## Teste-se

1. Com $p = 5$, $q = 11$ e $e = 3$, quanto valem $n$, $\varphi(n)$ e $d$? Cifre $m = 9$ e confira com
   `echo "55 3 14" | ./run security/rsa run`. (Resposta: $n = 55$, $\varphi(n) = 40$, $d = 27$, $c = 14$,
   e o programa imprime 9.)
2. Por que $d$ é o inverso de $e$ módulo $\varphi(n)$ e não módulo $n$?
3. `echo "3233 2753 65" | ./run security/rsa run` imprime 2790, o texto cifrado de 65 com a chave pública
   $(3233, 17)$. Por que um programa que decifra também cifra?
4. Siga a `fast_exp` para $42^7 \bmod 143$, com $7 = 111_2$, e confira que ela dá 81.
5. Quantas divisões a `calculate_phi` faz no caso `five-digit-primes`, e quantas faria para um módulo de
   64 bits?

## Referências

- PAAR, C.; PELZL, J. Understanding Cryptography: A Textbook for Students and Practitioners. 1. ed.
  Springer, 2010. Capítulo 6, Introduction to Public-Key Cryptography, e capítulo 7, The RSA
  Cryptosystem: um livro-texto com tudo o que este texto cobre, escrito para engenheiros.
- STALLINGS, W. Criptografia e segurança de redes: princípios e práticas. 4. ed. Pearson Prentice Hall,
  2008. Um livro-texto de criptografia em português, com a criptografia de chave pública e o RSA.

Onde e quando cada entrada foi conferida está nas [referências de segurança](../../docs/references/security.md).
