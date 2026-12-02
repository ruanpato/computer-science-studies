[English](binomial-distribution.md) · **Português**

# Distribuição binomial

Conte os sucessos num número fixo de tentativas independentes, cada uma com a mesma probabilidade de dar
certo: caras em dez lançamentos de uma moeda, peças com defeito num lote de vinte, o número 6 em trinta
lançamentos de um dado. Essa contagem segue a distribuição binomial. Este texto monta a fórmula dela a partir
de uma árvore de tentativas, mostra como somá-la para "no máximo" e "no mínimo", deduz a média e a
variância, e a calcula com logaritmos quando os fatoriais crescem demais para um computador.

**Antes de ler:** o que é uma probabilidade, que as probabilidades de eventos disjuntos se somam e que a
probabilidade de eventos independentes acontecerem juntos é o produto das probabilidades deles.
**Neste repositório:** a [calculadora binomial em C e em Fortran](../binomial-distribution/cli/README.pt-BR.md)
e a [versão web](../binomial-distribution/web/README.pt-BR.md), que calcula com logaritmos.

## Tentativas de Bernoulli

Uma **tentativa de Bernoulli** é um experimento com dois resultados, chamados sucesso e fracasso, em que o
sucesso tem probabilidade $p$ e o fracasso tem probabilidade $q = 1 - p$. Uma sequência de tentativas de
Bernoulli pede mais duas coisas: as tentativas são independentes, e $p$ é o mesmo em todas.

Seja $X$ o número de sucessos em $n$ tentativas assim. $X$ pode ser qualquer número inteiro de $0$ a $n$, e
tem a **distribuição binomial** com parâmetros $n$ e $p$, escrita $X \sim \mathrm{B}(n, p)$.

### Como funciona

Tome $n = 3$ tentativas e peça $x = 2$ sucessos. Cada caminho da árvore abaixo é uma sequência de
resultados, e a probabilidade dele é o produto das probabilidades ao longo do caminho.

```mermaid
flowchart LR
    start((início)) -->|p| S
    start -->|q| F
    S -->|p| SS
    S -->|q| SF
    F -->|p| FS
    F -->|q| FF
    SS -->|p| SSS["SSS: p³"]
    SS -->|q| SSF["SSF: p²q"]
    SF -->|p| SFS["SFS: p²q"]
    SF -->|q| SFF["SFF: pq²"]
    FS -->|p| FSS["FSS: p²q"]
    FS -->|q| FSF["FSF: pq²"]
    FF -->|p| FFS["FFS: pq²"]
    FF -->|q| FFF["FFF: q³"]
```

Três caminhos têm exatamente dois sucessos: SSF, SFS e FSS. Cada um tem probabilidade $p^2 q$, porque a
ordem dos fatores não muda o produto, e os três são disjuntos, então as probabilidades se somam:
$`P(X = 2) = 3\,p^2 q`$.

Em geral, toda sequência com $x$ sucessos e $n - x$ fracassos tem probabilidade $p^x q^{n-x}$, e há tantas
sequências assim quantas são as maneiras de escolher quais $x$ das $n$ tentativas dão certo. Esse número é o
coeficiente binomial:

```math
\binom{n}{x} = \frac{n!}{x!\,(n - x)!}
```

então a **função de probabilidade** é

```math
P(X = x) = \binom{n}{x}\, p^x\, (1 - p)^{n - x}, \qquad x = 0, 1, \ldots, n.
```

As probabilidades somam 1, porque são os termos do binômio de Newton:
$\sum_{x=0}^{n} \binom{n}{x} p^x q^{n-x} = (p + q)^n = 1^n = 1$.

### Exemplo resolvido

O caso de teste `exactly-2-of-5` da calculadora pede $n = 5$, $x = 2$ e $p = 0.1$, então $q = 0.9$:

```math
\binom{5}{2} = \frac{5!}{2!\,3!} = \frac{120}{2 \cdot 6} = 10
```

$$
P(X = 2) = 10 \cdot 0.1^2 \cdot 0.9^3 = 10 \cdot 0.01 \cdot 0.729 = 0.0729
$$

e o programa imprime `P(x=2.000000) = 0.072900 = 7.29%`. A distribuição inteira para $n = 5$ e $p = 0.1$:

| $x$ | $\binom{5}{x}$ | $p^x q^{5-x}$ | $P(X = x)$ |
|---|---|---|---|
| 0 | 1 | $0.9^5 = 0.59049$ | 0.59049 |
| 1 | 5 | $0.1 \cdot 0.9^4 = 0.06561$ | 0.32805 |
| 2 | 10 | $0.1^2 \cdot 0.9^3 = 0.00729$ | 0.07290 |
| 3 | 10 | $0.1^3 \cdot 0.9^2 = 0.00081$ | 0.00810 |
| 4 | 5 | $0.1^4 \cdot 0.9 = 0.00009$ | 0.00045 |
| 5 | 1 | $0.1^5 = 0.00001$ | 0.00001 |

```mermaid
xychart-beta
    title "P(X = x) para n = 5 e p = 0.1"
    x-axis "x" [0, 1, 2, 3, 4, 5]
    y-axis "probabilidade" 0 --> 0.6
    bar [0.59049, 0.32805, 0.0729, 0.0081, 0.00045, 0.00001]
```

Com um $p$ pequeno, a massa fica à esquerda; com $p = 0.5$, é simétrica em torno de $n/2$; com um $p$ perto
de 1, fica à direita.

### No código

O `binomial_distribution.c` calcula a fórmula como está escrita, em `long double`:

```c
return (factorial((long long int)n) / (factorial((long long int)(n - x)) * factorial((long long int)x))) *
       powl(p, x) * powl(q, (n - x));
```

A divisão dos fatoriais é uma divisão de inteiros, que aqui é exata, porque um coeficiente binomial é sempre
um número inteiro. O `binomial_distribution.f90` calcula o mesmo em Fortran, com os fatoriais em inteiros de
64 bits e o resto em `real(16)`:

```fortran
binomial = real(factorial(whole_n)/(factorial(whole_n - whole_x)*factorial(whole_x)), qp)* &
           p**whole_x*q**(whole_n - whole_x)
```

A versão web calcula os mesmos termos a partir dos logaritmos deles, como explica a seção
[n grande: logaritmos](#n-grande-logaritmos).

## Probabilidades acumuladas

"No máximo $x$ sucessos" e "no mínimo $x$ sucessos" são uniões de eventos disjuntos, então as
probabilidades deles são somas da função de probabilidade:

$$
P(X \le x) = \sum_{k=0}^{x} P(X = k), \qquad P(X \ge x) = \sum_{k=x}^{n} P(X = k).
$$

As desigualdades estritas deixam de fora o termo do próprio $x$, e cada uma é o complemento de outra:

$$
P(X < x) = P(X \le x) - P(X = x) = 1 - P(X \ge x), \qquad
P(X > x) = P(X \ge x) - P(X = x) = 1 - P(X \le x).
$$

### Exemplo resolvido

O caso de teste `at-least-3-of-5` pede $P(X \ge 3)$ com $n = 5$ e $p = 0.55$, então $q = 0.45$:

$$
\begin{aligned}
P(X = 3) &= 10 \cdot 0.55^3 \cdot 0.45^2 = 10 \cdot 0.166375 \cdot 0.2025 \approx 0.336909 \\
P(X = 4) &= 5 \cdot 0.55^4 \cdot 0.45 = 5 \cdot 0.09150625 \cdot 0.45 \approx 0.205889 \\
P(X = 5) &= 0.55^5 \approx 0.050328 \\
P(X \ge 3) &\approx 0.593127
\end{aligned}
$$

e o programa imprime `P(x>=3.000000) = 0.593127 = 59.31%`. Com a tabela acima, o caso
`at-most-2-of-5-without-final-newline` dá $P(X \le 2) = 0.59049 + 0.32805 + 0.0729 = 0.99144$, e
`at-least-2-of-5` dá $P(X \ge 2) = 1 - 0.59049 - 0.32805 = 0.08146$.

O caso `every-condition-13-of-20` ($n = 20$, $x = 13$, $p = 0.42$) imprime as cinco, e as relações acima
podem ser conferidas na saída dele:

| Linha impressa | Conferência |
|---|---|
| `P(x=13.000000) = 0.021660` | |
| `P(x<=13.000000) = 0.989273` | |
| `P(x<13.000000) = 0.967614` | $0.989273 - 0.021660 = 0.967613$, a mesma até o arredondamento do último dígito |
| `P(x>=13.000000) = 0.032386` | $1 - 0.967614 = 0.032386$ |
| `P(x>13.000000) = 0.010727` | $1 - 0.989273 = 0.010727$ |

### No código

A condição `1` soma a função de probabilidade de 0 até $x$, a condição `2` de $x$ até $n$, e a condição `-1`
roda os dois laços e deixa o termo de $x$ fora das somas estritas. Cada soma custa $x + 1$ ou $n - x + 1$
usos da fórmula, e cada uso calcula três fatoriais por recursão, então uma soma leva $O(n^2)$
multiplicações; com $n \le 20$, são algumas centenas.

## Média e variância

Escreva $X$ como uma soma de indicadores: $I_k = 1$ quando a tentativa $k$ dá certo e $0$ quando falha,
então $X = I_1 + I_2 + \cdots + I_n$. Cada indicador tem média $E[I_k] = 1 \cdot p + 0 \cdot q = p$ e, como
$I_k^2 = I_k$, variância $`\mathrm{Var}(I_k) = E[I_k^2] - E[I_k]^2 = p - p^2 = p\,q`$. A média de uma soma é a
soma das médias, e a variância de uma soma de variáveis independentes é a soma das variâncias, então

```math
E[X] = n\,p, \qquad \mathrm{Var}(X) = n\,p\,(1 - p), \qquad \sigma = \sqrt{n\,p\,(1 - p)}.
```

### Exemplo resolvido

Para $n = 5$ e $p = 0.1$, $E[X] = 0.5$ e $\mathrm{Var}(X) = 5 \cdot 0.1 \cdot 0.9 = 0.45$. A tabela acima
concorda: $`\sum x\,P(X = x) = 0.32805 + 2 \cdot 0.0729 + 3 \cdot 0.0081 + 4 \cdot 0.00045 + 5 \cdot 0.00001 = 0.5`$.

Para o caso `every-condition-13-of-20`, $E[X] = 20 \cdot 0.42 = 8.4$ e
$\sigma = \sqrt{20 \cdot 0.42 \cdot 0.58} = \sqrt{4.872} \approx 2.21$. Treze sucessos ficam cerca de dois
desvios-padrão acima da média, e é por isso que $P(X \ge 13)$ é só uns 3%.

### No código

Os programas em C e Fortran não imprimem a média nem a variância; as fórmulas acima dão as duas a partir de
$n$ e $p$. A versão web mostra as duas, com $\sigma$, embaixo da tabela de probabilidades, e os testes dela
conferem que $`\sum k\,P(X = k)`$ e $\sum k^2 P(X = k) - (np)^2$ dão $np$ e $np(1-p)$ para $n$ até 1000.

## n grande: logaritmos

Os fatoriais crescem mais depressa do que qualquer tipo de número: $20!$ é o último que cabe num inteiro de
64 bits, e $171! \approx 1.24 \times 10^{309}$ já passa do maior double, cerca de $1.8 \times 10^{308}$. Uma
probabilidade nunca é tão grande, já que é no máximo 1; o problema está só nos valores do caminho, $n!$
grande demais e $p^x$ pequeno demais. Os logaritmos deles são números moderados, e transformam os produtos
em somas:

$$
\ln P(X = k) = \ln n! - \ln k! - \ln (n - k)! + k \ln p + (n - k) \ln (1 - p),
\qquad \ln m! = \sum_{i=1}^{m} \ln i.
$$

### Como funciona

```mermaid
flowchart LR
    T["tabela de ln m!<br/>para m = 0..n:<br/>n somas"] --> L["ln P(X = k)<br/>para cada k:<br/>cinco termos"]
    P["ln p e ln(1 - p)"] --> L
    L --> E["P(X = k) = exp(ln P(X = k))"]
    E --> S["as cinco probabilidades:<br/>somas dos termos<br/>que cada uma conta"]
```

A tabela de $\ln m!$ é montada uma vez, então a distribuição inteira custa $O(n)$, contra o $O(n^2)$ de
calcular os fatoriais de novo para cada termo. $p = 0$ e $p = 1$ são tratados à parte, porque
$\ln 0 = -\infty$: a probabilidade toda fica em $k = 0$ ou em $k = n$. Um termo cujo logaritmo fica abaixo de
cerca de $-745$ sai da exponencial como 0, porque o valor dele fica abaixo do menor double.

### Exemplo resolvido

Uma moeda honesta lançada $n = 1000$ vezes, e $P(X = 500)$. $1000! \approx 4.02 \times 10^{2567}$ não cabe em
nenhum tipo de número, mas o logaritmo dele cabe:

$$
\begin{aligned}
\ln 1000! &\approx 5912.128178 \\
\ln 500! &\approx 2611.330458 \\
\ln \tbinom{1000}{500} &\approx 5912.128178 - 2 \cdot 2611.330458 = 689.467262 \\
1000 \ln 0.5 &\approx -693.147181 \\
\ln P(X = 500) &\approx 689.467262 - 693.147181 = -3.679919 \\
P(X = 500) &\approx e^{-3.679919} \approx 0.025225
\end{aligned}
$$

A aritmética exata dá $0.0252250181783608\ldots$, e a versão web dá $0.025225018178380\ldots$: as duas diferem
no décimo terceiro algarismo significativo. Esse é o preço dos logaritmos. $\ln 1000!$ é cerca de 5912, e um
double guarda cerca de 16 algarismos significativos, então a soma carrega um erro absoluto de cerca de
$10^{-12}$, que a exponencial transforma num erro relativo do mesmo tamanho. Para $n \le 20$ cada termo da
versão web fica dentro de $10^{-12}$ relativo do seu valor exato, e para $n = 1000$ dentro de $10^{-10}$.

### Conferindo com aritmética exata

Com $p$ escrito como decimal, como $0.42 = 42/100$, cada termo é uma fração de números inteiros,
$\binom{n}{k} \cdot 42^k \cdot 58^{n-k} / 100^n$, que inteiros de qualquer tamanho calculam sem nenhum
arredondamento. O Python os tem em `math.comb` e `Fraction`, e o JavaScript em `BigInt`. Os casos comuns da
calculadora, `binomial-distribution/tests/cases.tsv`, guardam o double mais próximo de cada valor exato, e o
`tests/compare.py` cobra cada versão por ele: dentro de metade da sexta casa decimal, $5 \times 10^{-7}$, para
os programas em C e Fortran, que imprimem seis casas, e dentro de $10^{-12}$ relativo para a versão web.

### No código

O `web/src/binomial.ts` monta a tabela e tira a exponencial de cada soma; o `Math.log1p(-p)` calcula
$\ln(1 - p)$ sem perder os dígitos de um $p$ pequeno:

```ts
const logFactorial = logFactorials(n);
const logSuccess = Math.log(p);
const logFailure = Math.log1p(-p);
return Array.from({ length: n + 1 }, (_, k) =>
  Math.exp(
    logFactorial[n] - logFactorial[k] - logFactorial[n - k] +
      k * logSuccess + (n - k) * logFailure,
  ),
);
```

## Erros comuns

- **Esquecer o coeficiente.** $p^x q^{n-x}$ é a probabilidade de uma sequência em particular; a
  probabilidade de $x$ sucessos em qualquer ordem precisa do $\binom{n}{x}$ na frente.
- **Confundir $\le$ e $<$.** "No mínimo 3" inclui o 3: é $P(X \ge 3)$, e o complemento dele é
  $P(X \le 2)$, não $P(X \le 3)$.
- **Trocar os expoentes.** O expoente de $p$ é o número de sucessos $x$, e o expoente de $q$ é o número de
  fracassos $n - x$; para $x > n$ a fórmula não faz sentido, e a calculadora recusa.
- **Estourar os fatoriais.** $20! \approx 2.43 \times 10^{18}$ cabe num `long long` de 64 bits, cujo maior
  valor é cerca de $9.22 \times 10^{18}$, mas $21! \approx 5.11 \times 10^{19}$ não cabe. Por isso os programas
  em C e Fortran param em $n = 20$. Calcular $\binom{n}{x}$ como um produto de $x$ frações, ou somar
  logaritmos, como a versão web faz, vai muito mais longe.
- **Subtrair de 1 para uma cauda pequena.** Para $n = 1000$ e $p = 0.5$, $`P(X \ge 600) \approx 1.364232 \times
  10^{-10}`$. Calculada como $1 - P(X < 600)$, com $P(X < 600) \approx 0.99999999986$, a subtração guarda só os
  últimos dígitos de um double e dá $1.3611 \times 10^{-10}$, 0,2% fora. Somar os termos de 600 a 1000, como a
  calculadora faz, dá $1.364232078037 \times 10^{-10}$, dentro de $3 \times 10^{-12}$ relativo do valor exato.
- **Ler um 0 arredondado como impossível.** Os programas em C e Fortran imprimem seis casas decimais, então
  uma probabilidade abaixo de $5 \times 10^{-7}$ aparece como `0.000000` mesmo sem ser zero. A versão web
  escreve esses valores com expoente, como em `9.537e-27`.

## Teste-se

1. Por que as probabilidades das três sequências SSF, SFS e FSS se somam em vez de se multiplicar?
2. Para $n = 5$ e $p = 0.1$, quanto é $P(X < 2)$? Confira com a condição `-1` da calculadora:
   `printf '5\n2\n0.1\n-1\n' | ./run probability-and-statistics/binomial-distribution/cli run`.
3. Uma moeda honesta é lançada 10 vezes. Quais são a média e o desvio-padrão do número de caras, e quanto é
   $P(X = 5)$? Compare a sua resposta com a calculadora.
4. Com $p = 1$, toda tentativa dá certo. O que a fórmula dá para $x = n$ e para $x < n$, e o que o caso de
   teste `all-successes` imprime?
5. Por que o programa em C não consegue calcular $P(X = 500)$ para $n = 1000$, se a resposta, cerca de 0,025,
   é um número comum? Confira a resposta na página web com o exemplo "Uncle Pimpão's lucky coin" e $x = 500$.

## Referências

- MAGALHÃES, M. N.; LIMA, A. C. P. Noções de probabilidade e estatística. 7. ed. Edusp, 2011. Um primeiro
  curso em português; leia para o modelo binomial, a média e a variância dele.
- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002. Um primeiro curso em português;
  leia para o modelo binomial.
- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed.
  Atlas, 2008. Um primeiro curso em português para engenharia e computação; leia para a distribuição
  binomial.
- FELLER, W. An introduction to probability theory and its applications. 3. ed. Wiley, 1968. v. 1. Um texto
  clássico de probabilidade discreta; leia para as tentativas de Bernoulli e a distribuição binomial,
  depois de um dos livros acima.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md).
