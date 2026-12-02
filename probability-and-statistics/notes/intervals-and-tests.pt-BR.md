[English](intervals-and-tests.md) · **Português**

# Intervalos de confiança e testes

Dez pastéis foram pesados, e é preciso dizer algo sobre todos eles. Um intervalo de confiança diz onde a média verdadeira
provavelmente está, e um teste diz se uma afirmação sobre ela se sustenta. Os dois são receitas que prometem acertar numa certa fração
dos casos. Este texto explica as promessas, e depois faz as contas: numa simulação a verdade é conhecida, e dá para contar.

**Antes de ler:** a distribuição normal, o erro padrão e o teorema central do limite, em
[Distribuições, o teorema central do limite e Monte Carlo](monte-carlo-simulation.pt-BR.md).
**Neste repositório:** [monte-carlo](../monte-carlo/README.pt-BR.md) calcula todos os números abaixo. Os intervalos com o outro
significado, o de uma probabilidade sobre o desconhecido, estão em
[Atualização bayesiana](../../self-study/notes/bayesian-updating.pt-BR.md).

## Um intervalo para uma média

### Como funciona

A média $\bar x$ de $n$ valores normais fica a até $`1{,}96\,\sigma/\sqrt n`$ da média verdadeira $\mu$ em 95 amostras de cada 100. Visto
do outro lado, $\mu$ fica a até essa distância de $\bar x$ em 95 amostras de cada 100:

```math
\bar x \pm z\, \frac{\sigma}{\sqrt n}, \qquad z = 1{,}960 .
```

Só que ninguém conhece $\sigma$. A amostra tem o seu próprio desvio padrão $s$, que é um palpite e também erra, e erra mais quanto menor
a amostra. A estatística

$$
T = \frac{\bar x - \mu}{s / \sqrt n}
$$

é então mais espalhada que uma normal. Ela segue a **t de Student** com $n - 1$ graus de liberdade, e o intervalo precisa de um fator
maior, $`\bar x \pm t\, s/\sqrt n`$:

| $n$ | 2 | 5 | 10 | 30 | 100 |
|---|---:|---:|---:|---:|---:|
| $t$ para 95% | 12,706 | 2,776 | 2,262 | 2,045 | 1,984 |
| fração das amostras em que $`\bar x \pm 1{,}96\, s/\sqrt n`$ contém $\mu$ | 69,97% | 87,84% | 91,84% | 94,03% | 94,72% |

A segunda linha é o que acontece com quem usa $s$ e mantém o 1,96.

### Exemplo resolvido

Dez pastéis de uma barraca que promete 120 gramas: 112, 118, 109, 121, 115, 117, 108, 124, 114 e 116. A média deles é 115,4 e
$s = 4{,}9933$, e então o erro padrão é $4{,}9933/\sqrt{10} = 1{,}5790$. Com 9 graus de liberdade $t = 2{,}262$, e o intervalo é

$$
115{,}4 \pm 2{,}262 \cdot 1{,}5790 = (111{,}83;\ 118{,}97).
$$

`python -m montecarlo sample` faz isso para quaisquer números.

### O que os 95% querem dizer

São a fração das **amostras** cujo intervalo contém a média verdadeira. Aqui trinta pessoas pesam oito pastéis cada uma, de uma barraca
cuja média verdadeira, a coluna do meio, é conhecida (`python -m montecarlo fan`, as primeiras linhas):

```text
                -------------|------------
          -------------------|--------------------
                -----------o-|--------
                     --------|--o-----------
               --------------|o---------------
                 ------------|-o--------------
```

A coluna fica, e os intervalos se movem. Um dos trinta erra. Para cada pessoa a média verdadeira está no intervalo ou não está, e "95%"
descreve a receita. Para dizer "a média verdadeira está aqui dentro com probabilidade de 95%" é preciso uma probabilidade para a média
verdadeira, e isso é um intervalo de credibilidade bayesiano.

### Quando os dados não são normais

A promessa exata da t precisa de dados normais. Para outros o teorema central do limite ajuda, no ritmo dele. Com dados exponenciais,
20.000 amostras de cada tamanho (`python -m montecarlo mean exponential`):

| $n$ | 5 | 10 | 30 | 100 |
|---|---:|---:|---:|---:|
| fração dos intervalos t que contêm a média | 87,93% | 89,90% | 92,66% | 94,27% |

## Um intervalo para uma proporção

Em $n$ tentativas houve $x$ sucessos, e a fração é $\hat p = x/n$. A receita usual (**Wald**) a trata como uma média, com o desvio padrão
que o próprio $\hat p$ sugere:

```math
\hat p \pm z \sqrt{\frac{\hat p\,(1 - \hat p)}{n}} .
```

### Onde ela falha

Uma caneca em 50 quebra sozinha no caminho da fábrica. De 20 canecas, quantas quebraram? Nenhuma, numa fração $0{,}98^{20} = 0{,}668$ das
caixas. Então $\hat p = 0$, a raiz quadrada é 0, e a receita diz que a proporção verdadeira é exatamente 0, com margem de 0. Uma caneca
quebrada dá $(-0{,}046;\ 0{,}146)$, que contém a verdade e também algumas proporções negativas. Ao todo, o intervalo "de 95%" contém 0,02
em 33,18% das caixas:

```mermaid
xychart-beta
    title "Coverage of 95% intervals, 20 trials"
    x-axis "true proportion" ["0.01", "0.02", "0.05", "0.1", "0.15", "0.2", "0.3", "0.4", "0.5"]
    y-axis "coverage"
    line [0.983, 0.940, 0.925, 0.957, 0.978, 0.956, 0.975, 0.963, 0.959]
    line [0.182, 0.332, 0.639, 0.876, 0.819, 0.921, 0.947, 0.928, 0.959]
```

A linha de baixo é a de Wald. A outra é o intervalo de **Wilson**, que faz outra pergunta: quais proporções $p$ estão a no máximo $z$ dos
**seus próprios** erros padrão de $\hat p$? Isso é $|\hat p - p| \le z \sqrt{p(1 - p)/n}$, uma desigualdade do segundo grau, e a solução
dela é

```math
\frac{x + z^2/2}{n + z^2} \pm \frac{z}{n + z^2} \sqrt{\frac{x\,(n - x)}{n} + \frac{z^2}{4}} .
```

Sem nenhuma caneca quebrada ele vai de 0 a $z^2/(n + z^2) = 0{,}161$. O intervalo de **Clopper e Pearson** fica com todo $p$ que as caudas
exatas da binomial não rejeitam. Ele nunca cobre menos do que promete, e é mais largo.

### Uma amostra grande não a salva

O que importa é quantos sucessos são esperados, e não só $n$. A cobertura exata dos três, com a simulada sempre dentro do seu erro
(`python -m montecarlo proportion`):

| $n$ | $p$ | sucessos esperados | Wald | Wilson | Clopper-Pearson |
|---:|---:|---:|---:|---:|---:|
| 20 | 0,5 | 10 | 95,86% | 95,86% | 95,86% |
| 20 | 0,1 | 2 | 87,60% | 95,68% | 98,87% |
| 20 | 0,02 | 0,4 | 33,18% | 94,01% | 99,29% |
| 100 | 0,02 | 2 | 86,64% | 94,92% | 98,45% |
| 1000 | 0,002 | 2 | 86,39% | 94,75% | 98,35% |
| 1000 | 0,5 | 500 | 94,63% | 94,63% | 95,37% |

O número de sucessos é inteiro, e por isso nenhuma receita consegue cobrir exatamente 95% para todo $p$. Os dentes da serra estão no
gráfico de `python -m montecarlo plot`.

## O bootstrap

E se não houver fórmula nenhuma? Deixe a amostra fazer o papel da população. Sorteie dela uma nova amostra do mesmo tamanho, **com
repetição**, calcule a média, e faça isso mil vezes. O espalhamento dessas médias imita o espalhamento de $\bar x$.

- O intervalo de **percentis** são os 95% do meio delas.
- O **bootstrap t** calcula $`(\bar x^* - \bar x)/(s^*/\sqrt n)`$ para cada cópia, e usa os quantis desses números no lugar dos de Student.
  Quando os dados pendem para um lado, o intervalo também pende.

2.000 amostras de 10 valores exponenciais, com 999 cópias de cada uma (`python -m montecarlo bootstrap exponential`):

| Intervalo | Cobertura | Largura média |
|---|---:|---:|
| t | 91,00% | 2,6363 |
| percentis | 87,20% | 2,1267 |
| bootstrap t | 94,60% | 3,6446 |

O bootstrap não é mágica. Uma amostra pequena sabe pouco da cauda que não viu, e o intervalo de percentis herda isso. A força dele está
em outro lugar: ele funciona do mesmo jeito para uma mediana ou para uma razão, onde ninguém lembra uma fórmula.

## Testar uma afirmação

A barraca afirma que $\mu_0 = 120$. Suponha que isso seja verdade. Quão estranha seria uma amostra como esta?

- O **teste z** conhece $\sigma$ e usa $z = (\bar x - \mu_0)/(\sigma/\sqrt n)$, uma normal padrão se a afirmação for verdadeira.
- O **teste t** usa $t = (\bar x - \mu_0)/(s/\sqrt n)$, uma t de Student com $n - 1$ graus de liberdade.

O **p-valor** é a probabilidade, se a afirmação for verdadeira, de uma estatística pelo menos tão longe de 0 quanto esta. A afirmação é
rejeitada no nível $\alpha$ quando o p-valor é no máximo $\alpha$. A alternativa também pode ter um lado só, como "eles pesam menos", e
então só aquela cauda conta.

### Exemplo resolvido

Para os dez pastéis, $t = (115{,}4 - 120)/1{,}5790 = -2{,}9132$, e o p-valor é $0{,}0172$. A 5% a afirmação é rejeitada. O intervalo já
tinha dito isso: 120 não está entre 111,83 e 118,97. Um teste de dois lados em $\alpha$ rejeita exatamente as afirmações que estão fora do
intervalo em $1 - \alpha$.

### Os dois erros

| | a afirmação é verdadeira | a afirmação é falsa |
|---|---|---|
| rejeitada | **erro do tipo I**, numa fração $\alpha$ das amostras | o **poder** |
| não rejeitada | acerto | **erro do tipo II** |

O erro do tipo I é escolhido. Se a afirmação é verdadeira, o p-valor é uniforme entre 0 e 1, e então fica abaixo de 0,05 em 5% das
amostras. 20.000 amostras dizem 4,96% para o teste t com $n = 10$, e 8,09% para o teste z com um $s$ emprestado, em que a fração exata é
8,16% (`python -m montecarlo errors`).

O poder depende da verdade. Se a média verdadeira está a $\delta$ desvios padrão da afirmação, a estatística z é uma normal com média
$\delta \sqrt n$, e

$$
\text{poder} = P(Z > z - \delta \sqrt n) + P(Z < -z - \delta \sqrt n) .
$$

Para o teste t o limite é multiplicado por $s/\sigma$, que é aleatório, e então o poder é a média daquela fórmula sobre a distribuição
dele. As linhas são $n = 30$, $10$ e $5$, de cima para baixo:

```mermaid
xychart-beta
    title "Power of the t test at 5%"
    x-axis "distance from the claim, in standard deviations" ["0", "0.1", "0.2", "0.3", "0.4", "0.5", "0.6", "0.7", "0.8", "0.9", "1", "1.1", "1.2", "1.3", "1.4", "1.5"]
    y-axis "share of rejections"
    line [0.050, 0.083, 0.185, 0.355, 0.563, 0.754, 0.888, 0.959, 0.988, 0.997, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000]
    line [0.050, 0.059, 0.088, 0.136, 0.205, 0.293, 0.396, 0.506, 0.616, 0.717, 0.803, 0.871, 0.920, 0.954, 0.975, 0.987]
    line [0.050, 0.054, 0.064, 0.082, 0.108, 0.141, 0.181, 0.228, 0.281, 0.339, 0.401, 0.466, 0.530, 0.594, 0.654, 0.711]
```

Com dez pastéis, uma barraca que engana em meio desvio padrão é pega 29 vezes em 100. "O teste não rejeitou" então não mostra que ela é honesta.
A fórmula pode ser virada ao contrário para escolher $n$ antes de pesar qualquer coisa: para um poder de 80%, um teste z precisa de 197
valores para ver uma diferença de 0,2 desvio padrão, de 32 para 0,5, e de 8 para 1.

### Espiar

Alguém testa a cada dez pastéis e para no primeiro p-valor abaixo de 0,05. Cada teste sozinho erra 5% das vezes, e a chance de pelo menos
um deles errar cresce (`python -m montecarlo peek`):

| Olhadas | 1 | 2 | 5 | 10 |
|---|---:|---:|---:|---:|
| afirmações verdadeiras rejeitadas | 5,00% | 8,31% | 14,17% | 19,34% |

A promessa de 5% foi feita para uma olhada numa amostra de tamanho decidido antes. Esses números são exatos, da densidade das somas que
ainda não foram paradas, levada de uma olhada para a próxima. 20.000 execuções concordam com eles.

### No código

`montecarlo/testing.py`, `rejections`: muitas amostras de uma vez, uma linha para cada.

```python
data = one.sample((batch, size), rng)
t = np.abs(t_statistic(data, claim))
count["t"] += int((t > limits["t"]).sum())
```

## Custo

Uma simulação de uma fração $c$ com $m$ amostras tem erro padrão $\sqrt{c(1 - c)/m}$. Para 95% e 20.000 amostras isso é 0,15 ponto
percentual, o bastante para distinguir 95% de 94%. A cobertura exata de uma proporção é uma soma de $n + 1$ termos.

## Erros comuns

- **"A média verdadeira está neste intervalo com probabilidade de 95%."** Os 95% são uma propriedade da receita.
- **Usar 1,96 com o $s$ de uma amostra pequena.**
- **Informar $0 \pm 0$** porque nada aconteceu em 20 tentativas.
- **Ler um p-valor grande como uma confirmação.** Ele pode só dizer que a amostra era pequena.
- **Ler um p-valor pequeno como um efeito grande.** Com dados suficientes, meio grama é "significativo".
- **Olhar até funcionar.**
- **Escolher o lado da alternativa depois de ver os dados.** Isso corta o p-valor pela metade, e dobra o erro do tipo I.

## Confira o que aprendeu

1. Por que o intervalo de Wald também tem largura 0 para $x = n$, e o que o de Wilson diz ali?
2. Com $\sigma = 5$ conhecido, quais são o intervalo z e o teste z dos dez pastéis? Confira com
   `python -m montecarlo sample --sigma 5`.
3. De quantas amostras uma simulação precisa para um erro padrão de 0,05 ponto percentual em 95%? (190.000.)
4. O teste t de dados exponenciais com $n = 5$ rejeita 12% das afirmações verdadeiras. Qual lado da alternativa é o culpado? Pense em como
   $\bar x$ e $s$ se movem juntos quando o valor grande falta na amostra.

## Referências

- BUSSAB, W. O.; MORETTIN, P. A. Estatística básica. 5. ed. Saraiva, 2002. Estimação e testes para uma média e para uma proporção.
- BARBETTA, P. A.; REIS, M. M.; BORNIA, A. C. Estatística para cursos de engenharia e informática. 2. ed. Atlas, 2008. O mesmo, com
  exemplos de engenharia.
- STUDENT. The probable error of a mean. Biometrika, 6(1), 1, 1908. A distribuição t, a partir de amostras pequenas.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated significance tests on accumulating data. Journal of the Royal Statistical Society,
  Series A, 132(2), 235, 1969. O que olhadas repetidas fazem com o erro do tipo I.
- Os artigos de Wilson (1927), de Clopper e Pearson (1934), de Brown, Cai e DasGupta (2001) sobre os intervalos para uma proporção, e de
  Efron (1979) sobre o bootstrap estão nas [referências do estudo por conta própria](../../docs/references/self-study.md).

Onde e quando as outras entradas foram conferidas está nas
[referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md).
