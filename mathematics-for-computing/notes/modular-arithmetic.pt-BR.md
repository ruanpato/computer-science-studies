[English](modular-arithmetic.md) · **Português**

# Aritmética modular, até um RSA pequeno

Guarde só o resto por $n$, e os inteiros viram um círculo com $n$ lugares. Somas e produtos continuam funcionando ali, potências são
baratas por maior que seja o expoente, e alguns produtos podem ser desfeitos. Esses três fatos fazem o RSA, e este texto vai da
divisão de dois números até uma mensagem que volta.

**Antes de ler:** divisão com resto, números primos e
[demonstrações por indução](counting-and-recurrences.pt-BR.md#demonstrações-por-indução).
**Neste repositório:** [discrete-mathematics](../discrete-mathematics/README.pt-BR.md) tem todas as funções abaixo e imprime todos
os números. O texto [RSA](../../security/notes/rsa.pt-BR.md) conta como os programas de
[security/rsa](../../security/rsa/README.pt-BR.md) quebram uma chave pequena, com a forma recursiva do algoritmo de Euclides. Os
primos vêm do [teste de Miller-Rabin](../../probability-and-statistics/notes/randomised-algorithms.pt-BR.md).

$a \equiv b \pmod n$ diz que $n$ divide $a - b$, então $a$ e $b$ têm o mesmo resto por $n$. O resto em si é $a \bmod n$, de 0 a
$n - 1$. Se $a \equiv b$ e $c \equiv d$, então $a + c \equiv b + d$ e $ac \equiv bd$, porque $ac - bd = a(c - d) + d(a - b)$. Então
não faz diferença tirar o resto depois de cada operação ou só no fim.

## O algoritmo de Euclides

### Como funciona

Com $a = qb + r$, o que divide $b$ e $r$ divide $a$, e o que divide $a$ e $b$ divide $r = a - qb$. Os pares $(a, b)$ e $(b, r)$ têm
os mesmos divisores comuns, então

$$
\gcd(a, b) = \gcd(b, a \bmod b), \qquad \gcd(a, 0) = a ,
$$

em que $\gcd$ é o máximo divisor comum (mdc). O segundo número desce a cada passo e nunca passa de zero, então o algoritmo termina.

### A combinação

O máximo divisor comum também é uma soma $xa + yb$, com $x$ e $y$ inteiros, talvez negativos. Escreva uma linha para cada número,
com o $x$ e o $y$ que o fazem. As duas primeiras linhas são $a = 1a + 0b$ e $b = 0a + 1b$. Cada linha nova é a de duas acima menos
$q$ vezes a de cima, nas três colunas. Se duas linhas são igualdades verdadeiras, a diferença delas também é, então por indução
todas são.

### Exemplo resolvido

$\gcd(240, 46)$, como `gcd 240 46` imprime. O quociente de uma linha divide o valor de cima por este:

| Valor | Quociente | $x$ | $y$ | Conferência |
|---:|---:|---:|---:|---|
| 240 | | 1 | 0 | |
| 46 | 5 | 0 | 1 | |
| 10 | 4 | 1 | −5 | $240 - 5 \cdot 46$ |
| 6 | 1 | −4 | 21 | $46 - 4 \cdot 10$ |
| 4 | 1 | 5 | −26 | $10 - 6$ |
| 2 | 2 | −9 | 47 | $-9 \cdot 240 + 47 \cdot 46 = -2160 + 2162$ |
| 0 | | 23 | −120 | $4 - 2 \cdot 2$ |

O último valor acima de zero é o mdc, 2. A linha do zero tem $46/2$ e $240/2$, a menos dos sinais.

### Custo

Que tamanho mínimo podem ter $a > b$, quando o algoritmo leva $k$ divisões? Pelo menos $F_{k+2}$ e $F_{k+1}$, dois vizinhos da
sequência de Fibonacci. Por indução em $k$:

- uma divisão precisa de $b \ge 1 = F_2$ e $a \ge 2 = F_3$;
- suponha que vale para $k$, e que $(a, b)$ leva $k + 1$. Depois da primeira divisão, $(b, r)$ leva $k$, com $b > r$, então
  $b \ge F_{k+2}$ e $r \ge F_{k+1}$. O quociente é pelo menos 1, e $a \ge b + r \ge F_{k+3}$. ∎

Como $F_k$ cresce como $1{,}618^k / \sqrt 5$, o número de divisões é no máximo cerca de 4,8 por dígito decimal de $b$. Um número de
600 dígitos leva no máximo umas 2.900.

### No código

```python
rows = [Row(a, 1, 0), Row(b, 0, 1)]
while rows[-1].value:
    before, last = rows[-2:]
    q = before.value // last.value
    rows[-1] = last._replace(quotient=q)
    rows.append(Row(before.value - q * last.value, before.x - q * last.x, before.y - q * last.y))
```

É `extended_rows` de [modular.py](../discrete-mathematics/discrete/modular.py). Para a resposta bastam as duas últimas linhas, e as
outras estão ali para serem mostradas.

## Inversos

Um **inverso** de $a$ módulo $n$ é um $x$ com $ax \equiv 1$. Ele desfaz o produto: $(ma)x \equiv m$.

Ele existe exatamente quando $\gcd(a, n) = 1$:

- se o mdc é 1, a combinação $xa + yn = 1$ diz que $xa \equiv 1$;
- se $g > 1$ divide $a$ e $n$, ele divide todo $ax - kn$, e nenhum desses é 1.

Só há um de 0 a $n - 1$: se $ax \equiv ay \equiv 1$, então $x \equiv x(ay) = (ax)y \equiv y$.

**Exemplo resolvido.** `inverse 17 3120` acha $-367 \cdot 17 + 2 \cdot 3120 = 1$. Então o inverso é $-367 + 3120 = 2753$, e
$17 \cdot 2753 = 46{.}801 = 15 \cdot 3120 + 1$. Os testes comparam a função com todos os $x$, para cada módulo até 120.

## Potências

Para calcular $a^e \bmod n$, leia os bits de $e$ a partir do mais alto. Comece com 1. Para cada bit, eleve o resultado ao quadrado,
e multiplique por $a$ quando o bit é 1. O quadrado dobra o expoente que foi lido até ali e o produto soma 1 a ele, que é o que
escrever mais um bit faz com um número binário.

**Exemplo resolvido.** $65^{17} \bmod 3233$, com $17 = 10001_2$ (`power 65 17 3233`):

| Bit | O expoente até ali | Valor | Como |
|---:|---:|---:|---|
| 1 | 1 | 65 | |
| 0 | 2 | 992 | $65^2 = 4{.}225$ |
| 0 | 4 | 1.232 | $992^2$ |
| 0 | 8 | 1.547 | $1232^2$ |
| 1 | 17 | 2.790 | $1547^2 \cdot 65$ |

**Custo.** O primeiro bit só copia $a$. Cada um dos outros precisa de um quadrado, e cada outro 1 de um produto: para $b$ bits com
$w$ uns, $b + w - 2$ produtos, nunca mais que $2(b - 1)$. Aqui são 5, e não 16. O
[texto sobre RSA](../../security/notes/rsa.pt-BR.md) faz o mesmo a partir do bit mais baixo, com uma variável a mais.

## O teorema chinês do resto

**Enunciado.** Se $\gcd(m, n) = 1$, então para todo $r$ de 0 a $m - 1$ e todo $s$ de 0 a $n - 1$ existe exatamente um $x$ de 0 a
$mn - 1$ com $x \equiv r \pmod m$ e $x \equiv s \pmod n$.

**Demonstração.** Os números $x = r + mt$ são os que satisfazem o primeiro. O segundo pede $mt \equiv s - r \pmod n$, e $m$ tem
inverso módulo $n$, então $`t = (s - r)\,m^{-1} \bmod n`$ serve, e $x$ é no máximo $(m - 1) + m(n - 1) = mn - 1$. Se dois números
servem, $m$ e $n$ dividem a diferença deles. Sem fator em comum, $mn$ também divide, e dois números diferentes de 0 a $mn - 1$ estão
mais perto que isso. ∎

**Exemplo resolvido.** O resto por 61 é 4, e por 53 é 12. Do segundo, $x = 12 + 53t$, e $53t \equiv 4 - 12 \pmod{61}$. O inverso de
53 módulo 61 é 38, porque $53 \cdot 38 = 2{.}014 = 33 \cdot 61 + 1$. Então $t = -8 \cdot 38 \bmod 61 = 1$, e $x = 65$.

`remainder` junta qualquer quantidade de restos, um por vez. O teorema diz que um número abaixo de $mn$ e o par dos restos dele são
a mesma informação, e o resto deste texto usa isso duas vezes: para uma demonstração, e para ganhar velocidade.

## RSA com números pequenos

### A chave

| Passo | Função | Aqui |
|---|---|---|
| dois primos ímpares diferentes | `random_prime` do teste de Miller-Rabin | $p = 61$, $q = 53$ |
| o módulo | | $n = pq = 3{.}233$ |
| o totiente dele | | $\varphi = (p - 1)(q - 1) = 3{.}120$ |
| o expoente público, sem fator em comum com $\varphi$ | `gcd` | $e = 17$ |
| o expoente privado, o inverso de $e$ módulo $\varphi$ | `inverse` | $d = 2{.}753$ |

Todo mundo pode saber $n$ e $e$. A mensagem é um número $m$ de 0 a $n - 1$. Qualquer um cifra com $c = m^e \bmod n$, e o dono de $d$
decifra com $c^d \bmod n$. Com $m = 65$: $65^{17} \equiv 2{.}790$, e $2790^{2753} \equiv 65 \pmod{3233}$. É o caso `textbook` dos
testes de [security/rsa](../../security/rsa/README.pt-BR.md), e o programa de lá dá a mesma mensagem.

### Por que a mensagem volta

**Pequeno teorema de Fermat.** Se $p$ é primo e não divide $a$, então $a^{p-1} \equiv 1 \pmod p$.

**Demonstração.** Multiplique cada um de $1, 2, \dots, p - 1$ por $a$. Nenhum produto é 0 módulo $p$, e não há dois iguais, porque
$a$ tem inverso. Então são os mesmos números em outra ordem, e os produtos deles são iguais: $`a^{p-1}\,(p - 1)! \equiv (p - 1)!`$.
Cada fator de $(p - 1)!$ tem inverso, e o que sobra é $a^{p-1} \equiv 1$. ∎

**Teorema.** Se $ed \equiv 1 \pmod{(p-1)(q-1)}$, então $m^{ed} \equiv m \pmod{pq}$ para *todo* $m$.

**Demonstração.** Escreva $ed = 1 + k(p - 1)(q - 1)$, e olhe módulo $p$. Se $p$ divide $m$, os dois lados são 0. Se não divide,

$$
m^{ed} = m \cdot \left(m^{p-1}\right)^{k(q-1)} \equiv m \cdot 1 = m \pmod p .
$$

Módulo $q$ é igual. Então $m^{ed}$ e $m$ têm os mesmos dois restos, e pelo teorema chinês do resto são o mesmo módulo $pq$. ∎

Os dois primos têm de ser diferentes: módulo $p^2$ a última linha falha, e a raiz quadrada de $n$ entrega $p$. A demo manda e traz
de volta todas as 3.233 mensagens desta chave, e os testes fazem isso para cada par de primos de 3 a 23. Os múltiplos de $p$ e de
$q$ estão entre elas.

### Metade do tamanho, um quarto do trabalho

O dono da chave sabe $p$ e $q$, e pode calcular os dois restos de $m$ separados:

```mermaid
flowchart LR
    C["c = 2790"] --> P["c mod 61 = 45"]
    C --> Q["c mod 53 = 34"]
    P --> MP["45^53 mod 61 = 4"]
    Q --> MQ["34^49 mod 53 = 12"]
    MP --> H["h = (4 − 12) · 38 mod 61 = 1"]
    MQ --> H
    H --> M["m = 12 + 1 · 53 = 65"]
    MQ --> M
```

Pelo teorema de Fermat, os expoentes só importam módulo $p - 1$ e $q - 1$: $2753 \bmod 60 = 53$ e $2753 \bmod 52 = 49$. O último
passo é o teorema chinês do resto, como no exemplo acima, com $q^{-1} \bmod p = 38$ calculado uma vez e guardado com a chave:

```math
m_p = c^{\,d \bmod (p-1)} \bmod p, \quad m_q = c^{\,d \bmod (q-1)} \bmod q, \quad h = (m_p - m_q)\, q^{-1} \bmod p, \quad m = m_q + hq .
```

**Custo.** Com primos de $b$ bits, o caminho direto faz cerca de $2b$ quadrados de números com $2b$ bits. As metades fazem duas
vezes $b$ quadrados de números com $b$ bits: a mesma quantidade de produtos, cada um com metade dos dígitos dos dois lados. Quando o
produto de dois números custa o quadrado do tamanho deles, como no papel, é um quarto do trabalho. Para esta chave são 15 produtos
dos dois jeitos, e $15 \cdot 12^2 = 2{.}160$ contra $15 \cdot 6^2 = 540$. O trabalho conta produtos e não mede o tempo deles.

## O que falta

Este RSA ensina, e não protege nada. O que um de verdade tem, e este não:

- **Tamanho.** A divisão por tentativa acha $3{.}233 = 53 \cdot 61$ na hora, e dali `broken` faz a chave privada como o dono fez. Um
  módulo em uso tem 2.048 bits ou mais, e os primos aqui param em 24.
- **Preenchimento.** A mesma mensagem dá sempre o mesmo texto cifrado. Quem adivinha a mensagem cifra o palpite com a chave pública
  e compara. O preenchimento mistura bytes aleatórios à mensagem antes da potência.
- **Proteção contra produtos.** $(m_1 m_2)^e = m_1^e m_2^e$. Com a chave acima, 6 cifra para 824 e 7 para 2.369. O produto
  $824 \cdot 2369 \bmod 3233 = 2{.}557$ decifra para 42, que ninguém cifrou. O preenchimento tem uma estrutura que um produto
  destrói, e a decifração a confere.
- **Uma mensagem que não seja pequena demais.** Com $e = 3$ e $m^3 < n$, o resto não faz nada, e a raiz cúbica de $c$ é a mensagem.
  `make_key` usa o menor $e$ que serve, que muitas vezes é 3.
- **Primos longe um do outro.** Se $p$ e $q$ são próximos, $n$ é um quadrado menos um quadrado pequeno:
  $100{.}160{.}063 = 10{.}008^2 - 1^2 = 10{.}007 \cdot 10{.}009$, achado na primeira tentativa.
- **Números aleatórios que ninguém adivinhe.** Com uma semente, `rsa --random` usa o gerador do Python, que é para simulações. Sem
  ela, pede ao sistema operacional.
- **Um tempo que não conte nada.** A potência faz um produto a mais por 1 em $d$, então o tempo, ou a energia, de uma decifração diz
  algo sobre a chave.
- **Uma conferência do resultado.** Se uma das metades dá errado, por uma falha da máquina, a mensagem errada entrega a chave. Com
  $m_p = 5$ no lugar de 4, as metades dão $m' = 2{.}079$. Ela ainda está certa módulo $q$ e errada módulo $p$, então
  $\gcd((m')^{17} - 2790, 3233) = 53$ é o primo secreto $q$.

A RFC 8017 define os preenchimentos e a forma das chaves. Para qualquer coisa que importe, use uma biblioteca que outras pessoas
examinaram.

## Erros comuns

- **Um resto negativo.** A combinação muitas vezes tem um $x$ negativo, como $-367$ acima. Em Python `%` dá um número de 0 a
  $n - 1$, e em C ele mantém o sinal.
- **Um inverso que não existe.** Sem conferir que o mdc é 1, o algoritmo ainda termina com algum $x$, e $ax$ é o mdc.
- **Dividir módulo $n$.** De $6 \cdot 3 \equiv 6 \cdot 8 \pmod{15}$ não se conclui que $3 \equiv 8$. Só o que tem inverso pode ser
  cortado dos dois lados.
- **O expoente módulo $n$.** Expoentes dão a volta módulo $\varphi(n)$, ou módulo $p - 1$ para um primo, e não módulo $n$.
- **A ordem das metades.** $q^{-1} \bmod p$ vai com $m = m_q + hq$. Com $p$ e $q$ trocados em só um dos lugares, a mensagem sai
  errada.

## Teste seu entendimento

1. Qual é o mdc de 89 e 55, com quantas divisões, e por que esses dois são os piores do seu tamanho? (1, com 9 divisões. São
   $F_{11}$ e $F_{10}$.)
2. Que números têm inverso módulo 12? (1, 5, 7 e 11, e cada um é o próprio inverso.)
3. Que número abaixo de 120 tem os restos 2, 3 e 7 por 3, 5 e 8? (23.)
4. Monte a chave de $p = 5$, $q = 11$ com o menor $e$, e mande $m = 9$. Tente `rsa --p 5 --q 11 --message 9`. ($e = 3$, $d = 27$ e
   $c = 14$.)
5. Quantos produtos o expoente $65{.}537 = 2^{16} + 1$ leva, e quantos leva um de 17 bits no pior caso? (16 + 1 = 17, e 32.)
6. Dois amigos seus usam chaves com um primo em comum, $n_1 = pq_1$ e $n_2 = pq_2$. O que uma raposa faz com as duas chaves
   públicas? (Calcula $\gcd(n_1, n_2) = p$.)

## Referências

- ROSEN, K. H. Matemática discreta e suas aplicações. 6. ed. McGraw-Hill, 2009. Divisibilidade, Euclides, congruências, o teorema
  chinês do resto e RSA.
- LIPSCHUTZ, S.; LIPSON, M. Matemática discreta. 2. ed. Bookman, 2004. Propriedades dos inteiros e congruências, com problemas
  resolvidos.
- GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. Matemática concreta: fundamentos para a ciência da computação. 2. ed. LTC, 1995. Teoria
  dos números, com a mesma notação de restos.
- RIVEST, R. L.; SHAMIR, A.; ADLEMAN, L. A method for obtaining digital signatures and public-key cryptosystems. Communications of
  the ACM, 21(2), 120-126, 1978. O RSA, por seus autores.
- GARNER, H. L. The residue number system. IRE Transactions on Electronic Computers, EC-8(2), 140-147, 1959. Aritmética com os
  restos, e o caminho de volta ao número.
- QUISQUATER, J.-J.; COUVREUR, C. Fast decipherment algorithm for RSA public-key cryptosystem. Electronics Letters, 18(21), 905-907, 1982.
  A decifração em metades.
- BONEH, D.; DEMILLO, R. A.; LIPTON, R. J. On the importance of checking cryptographic protocols for faults. Advances in Cryptology,
  EUROCRYPT '97, 37-51, 1997. O que uma metade errada entrega.
- RFC 8017. PKCS #1: RSA cryptography specifications version 2.2. 2016. Os preenchimentos e os números de uma chave privada.

Onde e quando cada item foi conferido está nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
