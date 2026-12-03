[English](randomised-algorithms.md) · **Português**

# Algoritmos aleatorizados

Um algoritmo que joga dados abre mão de uma promessa e ganha outra. O quicksort deixa de prometer uma ordenação rápida para entradas
de sorte, e promete uma ordenação rápida, em média, para toda entrada. O teste de Miller-Rabin deixa de estar sempre certo, e erra
tão raramente quanto se queira. Um filtro de Bloom guarda alguns bits por chave, e diz sim a algumas chaves que nunca viu. A análise
diz de quanto cada um abre mão, e este texto a faz para quatro deles.

**Antes de ler:** esperança, variância e a [distribuição binomial](binomial-distribution.pt-BR.md); exponenciação modular, em
[RSA](../../security/notes/rsa.pt-BR.md).
**Neste repositório:** [randomised-algorithms](../randomised-algorithms/README.pt-BR.md) roda todos os experimentos abaixo. Os
primos viram chaves para [security/rsa](../../security/rsa/README.pt-BR.md).

## Dois tipos de algoritmo aleatorizado

- Um algoritmo **de Las Vegas** está sempre certo, e o tempo dele é aleatório. O quicksort com pivô sorteado é um.
- Um algoritmo **de Monte Carlo** tem o tempo limitado, e a resposta está errada com uma probabilidade que dá para calcular. O teste
  de Miller-Rabin e o filtro de Bloom são desse tipo, e os dois erram só para um lado.

Nos dois casos, a probabilidade é sobre os números aleatórios do algoritmo, e a entrada pode ser a pior que existe. A frase "o
quicksort é rápido em média" tem dois sentidos: em média sobre as entradas, para um pivô fixo, e em média sobre os dados que se
jogam, para cada entrada. Só o segundo protege de um inimigo que escolhe a entrada.

## Quicksort com pivô sorteado

### Como funciona

1. Escolha um dos $n$ itens, cada um com probabilidade $1/n$: o pivô.
2. Compare os outros $n - 1$ com ele, e ponha os menores antes e os maiores depois.
3. Ordene os dois lados do mesmo jeito.

### O número esperado de comparações

Chame os itens, em ordem, de $z_1 < z_2 < \dots < z_n$, onde quer que estejam na entrada. Dois deles, $z_i$ e $z_j$ com $i < j$, são
comparados no máximo uma vez, porque nessa hora um deles é o pivô, e o pivô nunca mais é visto. E são comparados? Enquanto nenhum
pivô saiu de $z_i, z_{i+1}, \dots, z_j$, esses itens ficam juntos. O primeiro pivô que sai deles decide: se for $z_i$ ou $z_j$, os
dois são comparados, e se for um do meio, eles vão para lados diferentes e nunca se encontram. Cada um dos $j - i + 1$ itens é o
primeiro com a mesma probabilidade, e então

$$
P(z_i \text{ e } z_j \text{ são comparados}) = \frac{2}{j - i + 1} .
$$

A esperança de uma soma é a soma das esperanças, mesmo quando as parcelas dependem umas das outras. Com $k = j - i + 1$, há
$n + 1 - k$ pares para cada $k$:

```math
\mathrm{E}\,C_n = \sum_{i < j} \frac{2}{j - i + 1} = \sum_{k=2}^{n} (n + 1 - k) \frac{2}{k} = 2(n + 1) H_n - 4n ,
\qquad H_n = 1 + \frac12 + \dots + \frac1n .
```

$H_n$ fica perto de $\ln n + 0{,}5772$, e então $`\mathrm{E}\,C_n \approx 2 n \ln n \approx 1{,}39\, n \log_2 n`$, e a ordem da
entrada não aparece na fórmula.

### Exemplo resolvido

Cinco itens: $`H_5 = 137/60`$, e a fórmula dá $12 \cdot 137/60 - 20 = 37/5 = 7{,}4$ comparações, entre um mínimo de 6 e um máximo de 10.
Os testes percorrem todas as maneiras de escolher os pivôs de até 6 itens, com frações, e acham exatamente essas médias, e as mesmas
probabilidades para cada uma das 24 ordens de 4 itens.

200 ordenações de entradas que já estavam em ordem, as piores que existem para o primeiro item como pivô:

| $n$ | média medida | esperado | intervalo de uma falha em um milhão |
|---:|---:|---:|:---|
| 10 | 24,48 | 24,437 | 23,029 a 26,045 |
| 100 | 642,26 | 647,85 | 626,41 a 672,11 |
| 1.000 | 10.950,9 | 10.985,9 | 10.754,3 a 11.245,2 |

Com o primeiro item como pivô, 1.000 itens em ordem levam 499.500 comparações, as $n(n - 1)/2$ do pior caso.

### A sorte

Só a média não diz com que frequência uma ordenação é lenta. O número de comparações tem variância

$$
\sigma_n^2 = 7n^2 - 4(n + 1)^2 H_n^{(2)} - 2(n + 1)H_n + 13n , \qquad H_n^{(2)} = \sum_{k=1}^{n} \frac{1}{k^2} .
$$

$H_n^{(2)}$ tende a $\pi^2/6$, e então $\sigma_n$ cresce como $`0{,}65\,n`$, e a média como $n \ln n$: quanto maior a entrada, mais
perto da média. A lei inteira sai de uma recorrência sobre a posição do primeiro pivô. Com 30 itens a média é 127,69, o desvio
padrão é 15,66, e o dobro da média ou mais acontece com probabilidade $9{,}46 \times 10^{-7}$. O pior caso precisa do menor ou do
maior item em toda escolha, o que tem probabilidade $2/n \cdot 2/(n-1) \cdots 2/2 = 2^{n-1}/n!$. Isso é $2{,}02 \times 10^{-24}$
para 30 itens.

20.000 ordenações de 30 itens, e a lei exata. As duas linhas são quase uma:

```mermaid
xychart-beta
    title "20,000 sorts of 30 items"
    x-axis "comparisons, from" ["96", "104", "112", "120", "128", "136", "144", "152", "160", "168", "176", "184", "192", "200"]
    y-axis "% of the sorts"
    line [0.98, 11.94, 22.12, 22.49, 16.06, 11.64, 6.86, 4.00, 1.96, 0.99, 0.50, 0.26, 0.10, 0.04]
    line [0.95, 11.57, 22.39, 21.96, 16.76, 11.32, 6.90, 3.93, 2.12, 1.09, 0.54, 0.25, 0.12, 0.05]
```

### No código

`randomised/quicksort.py`, `partition`. A comparação é uma função como a do `qsort` de C, e é ali que as comparações são contadas.
Itens iguais ao pivô vão para uma terceira parte, no meio, e então uma lista de $n$ itens iguais leva uma passada de $n - 1$
comparações.

## O teste de Miller-Rabin

### Como funciona

A divisão por tentativa acha um fator de $n$ em até $\sqrt n$ passos, e para um número de 600 algarismos não há esperança. Um teste
de primalidade pode dispensar o fator: ele só precisa de algo que seja verdade para todo primo, e falso para $n$.

O teorema de Fermat é a primeira ideia: se $n$ é primo e $a$ não é múltiplo dele, $a^{n-1} \equiv 1 \pmod n$. Mas há compostos para
os quais isso vale para todo $a$ sem fator em comum com $n$: os **números de Carmichael**, e o primeiro é
$561 = 3 \cdot 11 \cdot 17$.

A segunda ideia é sobre raízes quadradas. Módulo um primo, se $x^2 \equiv 1$, o primo divide $(x - 1)(x + 1)$, e então divide um dos
dois, e $x \equiv \pm 1$. Um número com outra raiz quadrada de 1 é composto. O teste procura uma no caminho até $a^{n-1}$:

```text
escreva n - 1 = 2^s d, com d ímpar
sorteie a de 2 a n - 2
x = a^d mod n
se x é 1 ou n - 1: n passa
repita s - 1 vezes:
    x = x^2 mod n
    se x é n - 1: n passa
n é composto, e a é a testemunha
```

Um primo sempre passa. O último termo dele, $a^{n-1}$, é 1, e então a sequência $a^d, a^{2d}, a^{4d}, \dots$ chega a 1, e o termo
antes do primeiro 1 é uma raiz quadrada de 1 diferente de 1, isto é, $n - 1$, a não ser que a sequência comece em 1.

### Exemplo resolvido

$561 - 1 = 2^4 \cdot 35$, e $a = 2$:

```mermaid
flowchart LR
    A["2^35 = 263"] -->|ao quadrado| B["166"] -->|ao quadrado| C["67"] -->|ao quadrado| D["1"]
```

O próximo quadrado seria $2^{560} = 1$, e o teste de Fermat fica satisfeito. Mas $67^2 \equiv 1$, e 67 não é 1 nem 560, então 561 é
composto. A raiz estranha dá até um fator: $\gcd(67 - 1, 561) = 33$.

Para $91 = 7 \cdot 13$, $90 = 2 \cdot 45$ e há um termo só. $2^{45} \equiv 57$, então 2 é uma testemunha. $9^{45} \equiv 1$ e
$10^{45} \equiv 90$, então 9 e 10 são **mentirosos fortes**: com eles, 91 passa.

### Quantos mentirosos existem

Seja $n$ ímpar e composto, com $r$ primos $p$ diferentes, e $n - 1 = 2^s d$. Pelo teorema chinês do resto, uma base é a escolha de
um resto para cada potência de primo em $n$, e uma equação módulo $n$ é a mesma equação módulo cada uma delas. Módulo $p^k$, os
restos sem o fator $p$ são as potências de um deles, e num grupo assim com $g$ elementos $x^m = 1$ tem $\gcd(m, g)$ soluções. Aqui
$g = p^{k-1}(p - 1)$. Como $p$ divide $n$, ele não divide $n - 1$, e só $p - 1$ importa:

- $a^d \equiv 1$ tem $\gcd(d, p - 1)$ soluções para cada primo;
- $a^{2^j d} \equiv -1$ tem $2^j \gcd(d, p - 1)$ soluções quando $2^{j+1}$ divide $p - 1$, e nenhuma nos outros casos.

Com $2^v$ a maior potência de dois que divide $p - 1$ para todos os primos de $n$, a segunda equação só tem soluções módulo todos os
primos para $j < v$. Somando, o número de mentirosos de 1 a $n - 1$ é

$$
S(n) = \left(1 + \sum_{j=0}^{v-1} 2^{jr}\right) \prod_{p \mid n} \gcd(d, p - 1)
     = \left(1 + \frac{2^{rv} - 1}{2^r - 1}\right) \prod_{p \mid n} \gcd(d, p - 1) .
$$

Esta é a fórmula de Monier. Rabin e ele provaram que ela nunca passa de um quarto das bases sem fator em comum com $n$, para
$n > 9$. As bases 1 e $n - 1$ sempre mentem, e o programa nunca as sorteia.

| $n$ | fatores | $S(n)$ | fração das $n - 1$ bases |
|---:|:---|---:|---:|
| 91 | $7 \cdot 13$ | 18 | 20,00% |
| 561 | $3 \cdot 11 \cdot 17$ | 10 | 1,79% |
| 2.047 | $23 \cdot 89$ | 242 | 11,83% |
| 88.831 | $211 \cdot 421$ | 22.050 | 24,82% |

O último tem primos $p$ e $2p - 1$, que é como um composto chega perto do quarto. O teste de Fermat tem 320 mentirosos para 561,
todas as bases sem fator em comum.

### O erro

Cada rodada sorteia uma base nova, e então um composto passa em $t$ rodadas com probabilidade no máximo $4^{-t}$, seja qual for $n$.
Para $t = 20$ isso é $9{,}1 \times 10^{-13}$.

Essa não é a probabilidade de que um número que passou seja composto. Esta outra depende de onde o número veio: se todos os
candidatos são compostos, todo aquele que passa é um erro. Para um candidato sorteado de um intervalo com $\pi$ primos e os
compostos $c$,

$$
P(\text{composto} \mid \text{passou em } t \text{ rodadas}) = \frac{\sum_c \ell_c^t}{\pi + \sum_c \ell_c^t} ,
$$

onde $\ell_c$ é a fração de mentirosos de $c$. Para os números ímpares de 32.768 a 46.340, os candidatos das chaves abaixo, ela é
0,264% depois de uma rodada, muito abaixo do quarto, porque a maioria dos compostos tem poucos mentirosos. Damgård, Landrock e
Pomerance provaram limites desse tipo para números grandes.

### Bases fixas

Para números pequenos não é preciso jogar dados. O menor composto que engana a base 2 é 2.047, o menor que engana 2 e 3 é 1.373.653,
e assim por diante. Todos os primos até 41, juntos, acertam abaixo de 3.317.044.064.679.887.385.961.981. Esses limites saíram de
buscas por computador, e cada linha de `PROVEN` em `randomised/miller_rabin.py` diz o artigo dela. Uma lista de bases fixas só está
provada até o seu limite. Acima dele alguém pode ter preparado um composto justamente para essas bases, e a resposta são as bases
sorteadas.

### Primos para o RSA

Entre os números perto de $x$, cerca de um em $\ln x$ é primo, e então um número ímpar em $\ln(x)/2$. A busca por um primo sorteia
números ímpares até um passar. O programa de [security/rsa](../../security/rsa/README.pt-BR.md) lê um módulo abaixo de $2^{31}$, e
então os primos são sorteados entre $2^{15}$ e 46.340, o maior número cujo quadrado fica abaixo de $2^{31}$. Os dois têm 16 bits e o
módulo tem 31. Os 6.786 números ímpares do intervalo têm 1.280 primos, um em 5,3.

### Custo

Uma rodada faz no máximo $2 \log_2 n$ multiplicações módulo $n$, e a divisão por tentativa faz $\sqrt n / 2$ divisões para um primo.
Cada linha é uma das duas, para os mesmos primos. A divisão por tentativa ganha até uns seis algarismos, e depois perde por mais um
fator de dez a cada dois algarismos:

```mermaid
xychart-beta
    title "Operations to be sure of a prime"
    x-axis "digits of the prime" ["4", "6", "8", "10", "12"]
    y-axis "log10 of the operations"
    line [1.61, 2.65, 3.62, 4.49, 5.60]
    line [2.47, 2.69, 2.84, 3.00, 3.05]
```

### No código

`randomised/miller_rabin.py`, `sequence`: os termos acima, até o teste saber a resposta.

```python
s, d = decompose(n)
terms = [pow(base, d, n)]
while terms[-1] not in (1, n - 1) and len(terms) < s:
    terms.append(terms[-1] * terms[-1] % n)
```

## O filtro de Bloom

### Como funciona

Um conjunto que responde "esta chave foi posta aqui?" com poucos bits por chave, seja qual for o tamanho das chaves. É um vetor de
$m$ bits, todos apagados, e $k$ funções de hash que mandam uma chave para $k$ posições. Para pôr uma chave, acenda os $k$ bits dela.
Para perguntar por uma chave, olhe os $k$ bits dela: se um está apagado, a chave com certeza nunca foi posta. Se todos estão acesos,
ela pode ter sido posta, ou outras chaves os acenderam: um **falso positivo**.

### Exemplo resolvido

32 bits e 3 posições por chave. `pastel` vai para 12, 27 e 10, `coxinha` para 12, 31 e 18, `pamonha` para 28, 9 e 22, e `brigadeiro`
para 3, 30 e 25. O bit 12 é de duas delas, e então 11 bits estão acesos:

```text
bits   ...#.....##.#.....#...#..#.##.##  (11 on, bit 0 first)
bytes  08 16 44 da
```

`quibe` vai para 3, 4 e 5. O bit 4 está apagado, então ele nunca foi posto. `pudim` vai para 27, 18 e 9: o primeiro está aceso por
causa de `pastel`, o segundo por causa de `coxinha` e o terceiro por causa de `pamonha`. O filtro diz que talvez, e está errado.

### A taxa de falsos positivos

Suponha que as posições são uniformes e independentes. Pôr $n$ chaves é fazer $kn$ arremessos em $m$ bits, e um bit escapa de todos
eles com probabilidade $(1 - 1/m)^{kn} \approx e^{-kn/m}$. A fórmula usual toma os $k$ bits de uma chave estranha como
independentes:

$$
f = \left(1 - \left(1 - \frac1m\right)^{kn}\right)^k \approx \left(1 - e^{-kn/m}\right)^k .
$$

Mais funções de hash pedem mais bits acesos, e também acendem mais bits. O melhor $k$ é o que deixa metade dos bits acesa. Escreva
$q = e^{-kn/m}$. Então $k = -(m/n) \ln q$ e $`\ln f \approx -(m/n) \ln q \, \ln(1 - q)`$, que não muda quando $q$ e $1 - q$ trocam
de lugar e é a menor em $q = 1/2$:

```math
k = \frac mn \ln 2 , \qquad f \approx 2^{-k} , \qquad \frac mn = \frac{\log_2 (1/f)}{\ln 2} \approx 1{,}44 \log_2 \frac1f .
```

Para 1% são 9,59 bits por chave, e então 1.000 nomes levam 1.199 bytes, por mais compridos que os nomes sejam.

### A taxa exata

Os bits do vetor não são independentes, porque os mesmos arremessos decidem todos eles. Seja $X$ o número de bits acesos. Uma chave
estranha passa com probabilidade $(X/m)^k$, e a taxa é

```math
\mathrm{E} \left(\frac Xm\right)^k = \sum_{x} \binom mx \frac{x! \, S(kn, x)}{m^{kn}} \left(\frac xm\right)^k ,
```

onde $S(kn, x)$, um número de Stirling do segundo tipo, conta as maneiras de repartir os $kn$ arremessos em $x$ grupos, um para cada
bit aceso. A fórmula usual é $`(\mathrm{E}\, X/m)^k`$, que é menor, porque $x^k$ é convexa. O menor caso mostra isso: 2 bits, uma
chave e 2 funções de hash. Os dois arremessos acertam o mesmo bit com probabilidade 1/2, então a taxa é
$\frac12 \cdot \frac14 + \frac12 \cdot 1 = \frac58$, e a fórmula diz $\left(\frac34\right)^2 = \frac{9}{16}$. Com milhares de bits a
diferença some: 8.000 bits para 1.000 chaves têm taxa 0,021594, e a fórmula dá 0,021583.

1.000 chaves e 50.000 estranhos, com o melhor $k$ para cada tamanho. Uma linha é a medida e a outra é a exata:

```mermaid
xychart-beta
    title "False positives with the best k"
    x-axis "bits per key" ["2", "4", "6", "8", "10", "12"]
    y-axis "% of the strangers"
    line [39.58, 14.86, 5.71, 2.30, 0.86, 0.36]
    line [39.35, 14.69, 5.61, 2.16, 0.82, 0.31]
```

### As funções de hash

A análise pede $k$ funções uniformes e independentes. O programa calcula um hash de 64 bits da chave e o corta em duas metades $a$ e
$b$, com $b$ tornado ímpar, e as posições são $(a + i b) \bmod m$ para $i = 0, \dots, k - 1$. Kirsch e Mitzenmacher provaram que,
com dois hashes em vez de $k$, a taxa tende ao mesmo valor quando o filtro cresce com $m/n$ fixo. Para filtros pequenos não é assim:
com 10 chaves e 80 bits a taxa fica cerca de 40% acima da ideal, e com 1.000 chaves e 8.000 bits não dá para medir diferença
nenhuma.

O hash é o FNV-1a, cujos últimos bytes mal chegam aos bits de cima, seguido de um passo de mistura. Sem esse passo, nomes que
terminam em algarismos diferentes caem em padrões: com 2 bits e 1 posição por chave, 23% dos estranhos passam onde a teoria diz
39,4%. Parece melhor, e é sinal de que a teoria não diz nada sobre esse filtro: com 12 bits, a taxa é o dobro da teoria.

### No código

`randomised/bloom.py` tem o filtro e as fórmulas, e `c-checks/bloom.c` acende os mesmos bits em C.

## Amostragem com reservatório

### Como funciona

Escolher $k$ itens de um fluxo, todo grupo de $k$ com a mesma probabilidade, lendo uma vez só e sem saber quantos itens há. **Algoritmo
R**:

1. Guarde os $k$ primeiros itens.
2. Para o item de número $t > k$, sorteie um número inteiro de 0 a $t - 1$. Se ele for menor que $k$, o item fica no lugar do que
   está nessa posição.

### Por que é justo

Por indução no número de itens. Depois de $k$ itens há um grupo só. Suponha que depois de $t - 1$ itens todo grupo de $k$ tem
probabilidade $1/\binom{t-1}{k}$, e que chega o item $t$, que entra com probabilidade $k/t$:

- Um grupo sem o item $t$ já tem de estar lá, e o novo tem de não entrar:

  $`\displaystyle \frac{1}{\binom{t-1}{k}} \cdot \frac{t - k}{t} = \frac{1}{\binom tk} .`$

- Um grupo com o item $t$ está lá quando os outros $k - 1$ estavam, com um dos $t - k$ itens restantes na posição que é trocada:

  $`\displaystyle (t - k) \cdot \frac{1}{\binom{t-1}{k}} \cdot \frac1t = \frac{1}{\binom tk} .`$

Os dois passos usam $\binom tk = \frac{t}{t - k} \binom{t-1}{k}$. Cada item fica então na amostra com probabilidade $k/n$, o
primeiro e o último por igual. Isso é mais do que a mesma chance para cada item: escolher $k$ vizinhos ao acaso também dá a mesma
chance a todos quando o fluxo é um círculo, e não é um grupo aleatório.

### Exemplo resolvido

$k = 2$ e os itens A, B, C, D. Depois de B a amostra é {A, B}. C entra com probabilidade 2/3, no lugar de A ou de B, e então {A, B},
{B, C} e {A, C} têm 1/3 cada. D entra com probabilidade 2/4. {A, B} fica com probabilidade $\frac13 \cdot \frac12 = \frac16$, e {A,
D} vem de {A, B} ou de {A, C}, com $2 \cdot \frac13 \cdot \frac14 = \frac16$. São seis grupos, e cada um tem 1/6. Os testes contam
todos os resultados assim para até 8 itens.

### Custo

O R sorteia um número aleatório para cada item depois dos $k$ primeiros, e quase todos dizem não. O item $t$ entra com probabilidade
$k/t$, e então o número esperado de trocas é

```math
\sum_{t=k+1}^{n} \frac kt = k\,(H_n - H_k) \approx k \ln \frac nk ,
```

60,5 para 5 de 1.000.000 de itens. O **algoritmo L**, de Li, só sorteia para esses. Dê a cada item um número uniforme entre 0 e 1 e
guarde os $k$ itens com os menores números, que são uma amostra justa. Basta saber $w$, o maior número do reservatório. O próximo
item entra com probabilidade $w$, e então a quantidade de itens a pular é geométrica, e um número uniforme $u$ a dá:
$\lfloor \ln u / \ln(1 - w) \rfloor$. O novo $w$ é o maior de $k$ números uniformes abaixo do antigo, que é $w u^{1/k}$. Para 5 de
1.000.000 de itens, o R sorteou 999.995 números, e o L 173. Os dois ainda leem o fluxo inteiro.

### No código

`randomised/reservoir.py`. Os números $w$ ficam minúsculos num fluxo comprido, e então o programa guarda $\ln w$ e não $w$.

## Como testar um programa que joga dados

Um teste que compara uma frequência medida com uma probabilidade precisa aceitar alguma distância. Uma distância chutada é pequena
demais, e um programa certo falha de vez em quando, ou grande demais, e um programa errado passa. A distância pode ser calculada:

1. Escolha com que frequência um programa certo pode falhar. Aqui é uma vez em um milhão para cada checagem.
2. Ache o intervalo do qual o valor medido sai com essa probabilidade. Uma contagem de sucessos em $N$ execuções independentes é
   binomial, e as duas caudas dela são somadas, valor por valor, até usar metade do milionésimo de cada lado.
3. Com muitas contagens numa checagem, como os 20 lugares de uma fila, a probabilidade de que alguma saia do seu intervalo é no
   máximo a soma. Então cada uma recebe um vinte avos.

O número médio de comparações de 200 ordenações não é binomial, e a lei exata dele demora demais para 1.000 itens. O limite de
Chernoff dá um intervalo um pouco mais largo: para todo $t > 0$,

```math
P(\bar C - \mathrm{E}\,C \ge x) \le e^{-N \left(t x - \ln \mathrm{E}\, e^{t (C - \mathrm{E}\,C)}\right)} ,
```

e a mesma recorrência que dá a média dá $`\mathrm{E}\, e^{tC}`$. Os falsos positivos de um filtro também não são binomiais: todas as
perguntas vão ao mesmo filtro, com o mesmo $X$, e então a contagem delas é uma mistura de binomiais.

A outra metade do teste é um programa errado. Um reservatório que sorteia de um lugar a menos, um pivô do primeiro décimo da entrada
e um filtro sem o passo de mistura são todos rejeitados pelas mesmas checagens.

## Erros comuns

- **Dizer que o quicksort é lento para uma entrada em ordem.** É, para um pivô fixo. Com um pivô sorteado nenhuma entrada é pior que
  outra.
- **Ler $4^{-t}$ como a probabilidade de que o número seja composto.** É a probabilidade de que um composto passe.
- **Usar só o teste de Fermat.** Um número de Carmichael passa com toda base sem fator em comum.
- **Usar bases fixas acima do limite delas**, ou um gerador com semente conhecida para um número que outra pessoa escolheu.
- **Tirar uma chave de um filtro de Bloom** apagando os bits dela. Eles podem ser de outras chaves, e o filtro começa a esquecer.
- **Pôr mais chaves do que o filtro foi feito para ter.** Nada falha, e a taxa cresce em silêncio.
- **Guardar cada item de um fluxo com probabilidade $k/n$.** O tamanho da amostra fica aleatório, e é preciso saber $n$.
- **Aumentar a tolerância de um teste até ele passar.**

## Confira o que aprendeu

1. Por que a probabilidade de $z_1$ e $z_n$ serem comparados é $2/n$, e por que é 1 para vizinhos?
2. Quantas comparações se esperam para 100 itens? Confira com `python -m randomised sort --sizes 100`. (647,85.)
3. Ache a sequência de 341 para $a = 2$. 2 é um mentiroso para o teste de Fermat, e para este? (340 = 4 · 85, e $2^{85} \equiv 32$,
   $32^2 \equiv 1$: só para o de Fermat.)
4. De quantos bits por chave uma taxa de 0,1% precisa, e de quantas funções de hash? (14,4 e 10.)
5. No filtro de 32 bits, para qual de `pudim`, `quibe` e `sushi` a resposta ainda estaria certa depois de pôr uma chave nas posições
   4 e 5? Experimente `python -m randomised bits`. (Só `sushi`.)
6. Por que a amostra do algoritmo R mantém o primeiro item na primeira posição, se ele ficar? O que deixaria a ordem aleatória
   também?

## Referências

- MOTWANI, R.; RAGHAVAN, P. Randomized algorithms. Cambridge University Press, 1995. Algoritmos de Las Vegas e de Monte Carlo, e o
  quicksort no primeiro capítulo.
- MITZENMACHER, M.; UPFAL, E. Probability and computing: randomized algorithms and probabilistic analysis. Cambridge University
  Press, 2005. Limites de Chernoff, a análise do quicksort e filtros de Bloom.
- HOARE, C. A. R. Quicksort. The Computer Journal, 5(1), 10-16, 1962. O algoritmo, pelo autor dele.
- MCDIARMID, C. J. H.; HAYWARD, R. B. Large deviations for quicksort. Journal of Algorithms, 21(3), 476-507, 1996. Como uma
  ordenação lenta é improvável.
- MILLER, G. L. Riemann's hypothesis and tests for primality. Journal of Computer and System Sciences, 13(3), 300-317, 1976. O
  teste, com bases fixas que bastam se a hipótese de Riemann estendida valer.
- RABIN, M. O. Probabilistic algorithm for testing primality. Journal of Number Theory, 12(1), 128-138, 1980. As bases sorteadas e o
  quarto.
- MONIER, L. Evaluation and comparison of two efficient probabilistic primality testing algorithms. Theoretical Computer Science,
  12(1), 97-108, 1980. O número de mentirosos.
- DAMGÅRD, I.; LANDROCK, P.; POMERANCE, C. Average case error estimates for the strong probable prime test. Mathematics of
  Computation, 61(203), 177-194, 1993. O erro para um candidato sorteado.
- BLOOM, B. H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, 13(7), 422-426, 1970. O
  filtro.
- BOSE, P. et al. On the false-positive rate of Bloom filters. Information Processing Letters, 108(4), 210-213, 2008. A taxa exata.
- KIRSCH, A.; MITZENMACHER, M. Less hashing, same performance: building a better Bloom filter. Random Structures & Algorithms,
  33(2), 187-218, 2008. Duas funções de hash no lugar de $k$.
- VITTER, J. S. Random sampling with a reservoir. ACM Transactions on Mathematical Software, 11(1), 37-57, 1985. O algoritmo R, e
  outros mais rápidos.
- LI, K.-H. Reservoir-sampling algorithms of time complexity O(n(1 + log(N/n))). ACM Transactions on Mathematical Software, 20(4),
  481-493, 1994. O algoritmo L.

Onde e quando cada entrada foi conferida está nas
[referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md), com os artigos sobre as bases
fixas e o documento do hash FNV.
