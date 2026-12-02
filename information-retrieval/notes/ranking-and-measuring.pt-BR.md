[English](ranking-and-measuring.md) · **Português**

# Modelos de recuperação e como medi-los

Um índice diz onde estão as palavras. Um modelo de recuperação decide, a partir disso, quais documentos respondem
a uma consulta e em que ordem. Nenhum modelo está certo por construção: cada um é um palpite sobre o que as pessoas
querem dizer, e o único jeito de saber se um palpite é bom é perguntar às pessoas, anotar o que elas dizem e medir.
Este texto cobre três modelos e as medidas que os comparam.

**Antes de ler:** [Análise de texto e índice invertido](inverted-index.pt-BR.md), logaritmos, o produto escalar e o
comprimento de um vetor.
**Neste repositório:** os [modelos de recuperação](../retrieval-models/README.pt-BR.md), que rodam sobre o
[índice invertido para o português](../inverted-index/README.pt-BR.md). Um teste confere todos os exemplos
resolvidos abaixo.

Os exemplos usam quatro documentos de poucas palavras, sem stopwords e sem stemmer:

| Documento | Texto | Comprimento |
|---|---|---:|
| A | pastel pastel feira | 3 |
| B | pastel lago | 2 |
| C | lago capivara capivara capivara | 4 |
| D | feira chuva chuva | 3 |

São $N = 4$ documentos, com comprimento médio 3. "pastel", "feira" e "lago" estão em dois documentos cada, e
"capivara" e "chuva", em um.

## O modelo booleano

Uma consulta é uma expressão com AND, OR e NOT, e um documento a satisfaz ou não. Não há ordem: toda resposta é tão
boa quanto qualquer outra.

### Como funciona

Uma palavra dá a sua lista ordenada de documentos, e cada operador passa uma vez por duas listas ordenadas,
avançando o ponteiro que está atrás:

```text
interseção(a, b):
    enquanto as duas listas têm algo
        se os primeiros números são iguais, guarda o número e avança as duas
        senão, avança a lista com o número menor
```

Um NOT sozinho daria quase a coleção inteira. Dentro de um AND, ele não precisa disso: `a AND NOT b` é a lista de
`a` sem os números de `b`.

### Exemplo resolvido

| Expressão | Passos | Resposta |
|---|---|---|
| `pastel AND feira` | {A, B} ∩ {A, D} | A |
| `pastel OR feira` | {A, B} ∪ {A, D} | A, B, D |
| `pastel AND NOT feira` | {A, B} − {A, D} | B |
| `NOT pastel AND NOT feira` | tudo − {A, B} − {A, D} | C |

### Custo

Cada operador leva tempo proporcional à soma dos comprimentos das suas duas listas. Em uma cadeia de ANDs, as
listas mais curtas vão primeiro, porque cada resultado tem no máximo o tamanho da lista mais curta até ali.

### Onde falha

A expressão tem que estar certa. Uma palavra a mais e nada é encontrado; uma a menos e voltam milhares de documentos
sem nenhuma pista de por onde começar. Nas perguntas escritas como frases inteiras na JurisTCU, um AND de todas as
palavras não encontra nada para a maioria delas.

### No código

`Parser`, `intersect()`, `union()`, `difference()` e `evaluate()` em
[`boolean.py`](../retrieval-models/retrieval/boolean.py).

## TF-IDF e o espaço vetorial

Para ordenar, é preciso um número por documento. Duas ideias dão um:

- uma palavra que ocorre mais em um documento diz mais sobre ele: é a **frequência do termo**,
  $\mathrm{tf}_{t,d}$, com um logaritmo, porque a décima ocorrência diz menos que a primeira;
- uma palavra que está em poucos documentos diz mais sobre os que a têm: é a **frequência inversa de
  documentos**, $\mathrm{idf}_t = \ln(N / \mathrm{df}_t)$, que é zero para uma palavra de todos os documentos.

O produto das duas é o peso do termo no documento:

$$
w_{t,d} = (1 + \ln \mathrm{tf}_{t,d}) \cdot \ln \frac{N}{\mathrm{df}_t}
$$

e $w_{t,d} = 0$ quando o termo não está lá. Os pesos de um documento formam um vetor com uma coordenada por termo do
vocabulário, e os da consulta também. A pontuação é o **cosseno** do ângulo entre os dois vetores:

```math
\mathrm{score}(q, d) = \frac{\sum_t w_{t,q} \, w_{t,d}}{\sqrt{\sum_t w_{t,q}^2} \; \sqrt{\sum_t w_{t,d}^2}}
```

Dividir pelos comprimentos dos vetores é o que impede um documento longo de ganhar só por ter mais palavras.

### Exemplo resolvido

A consulta é "pastel feira". As duas palavras estão em dois documentos de quatro. Por isso o idf das duas é
$\ln 2 = 0{,}693$, e as duas pesam 0,693 na consulta, cujo vetor tem comprimento $0{,}693\sqrt{2} = 0{,}980$.

| Documento | Pesos | Comprimento do vetor | Cosseno |
|---|---|---:|---:|
| A | pastel $(1 + \ln 2) \cdot 0{,}693 = 1{,}174$, feira 0,693 | 1,363 | **0,968** |
| B | pastel 0,693, lago 0,693 | 0,980 | **0,500** |
| D | feira 0,693, chuva $(1 + \ln 2) \cdot \ln 4 = 2{,}347$ | 2,447 | **0,200** |

C não tem nenhuma das palavras e não recebe pontuação. B e D têm uma palavra da consulta cada, mas "chuva" faz o
vetor de D apontar para outro lado.

### Custo

Uma consulta soma os seus termos, uma lista de postagens depois da outra, e leva tempo proporcional à soma dos
comprimentos delas. Os comprimentos dos vetores dos documentos não dependem da consulta e são calculados uma vez,
com uma passada pelo índice.

### No código

`Statistics` e `TfIdf` em [`models.py`](../retrieval-models/retrieval/models.py).

## BM25

O BM25 vem de uma visão probabilística da relevância. Ele mantém as duas ideias e as torna ajustáveis:

```math
\mathrm{score}(q, d) = \sum_{t \in q} \ln\left(1 + \frac{N - \mathrm{df}_t + 0.5}{\mathrm{df}_t + 0.5}\right)
\cdot \frac{\mathrm{tf}_{t,d} \, (k_1 + 1)}{\mathrm{tf}_{t,d} + k_1 \left(1 - b + b \, \frac{|d|}{\overline{|d|}}\right)}
```

em que $|d|$ é o número de tokens indexados do documento e $\overline{|d|}$ é a média dele.

- O segundo fator começa em 0 e nunca chega a $k_1 + 1$: por mais vezes que uma palavra ocorra, ela vale uma
  quantidade limitada. $k_1$ diz com que lentidão o limite é alcançado. Com $k_1 = 0$, só a presença conta.
- $b$ diz quanto o comprimento importa. Com $b = 1$, um documento duas vezes mais longo precisa do dobro de
  ocorrências; com $b = 0$, o comprimento é ignorado.

### Exemplo resolvido

A mesma consulta, com os valores usuais $k_1 = 1{,}2$ e $b = 0{,}75$. O idf das duas palavras é
$\ln(1 + 2{,}5 / 2{,}5) = \ln 2 = 0{,}693$.

| Documento | $`k_1(1 - b + b\,\lvert d\rvert / 3)`$ | pastel | feira | Pontuação |
|---|---:|---:|---:|---:|
| A | 1,2 | $0{,}693 \cdot 4{,}4 / 3{,}2 = 0{,}953$ | $0{,}693 \cdot 2{,}2 / 2{,}2 = 0{,}693$ | **1,646** |
| B | 0,9 | $0{,}693 \cdot 2{,}2 / 1{,}9 = 0{,}803$ | 0 | **0,803** |
| D | 1,2 | 0 | $0{,}693 \cdot 2{,}2 / 2{,}2 = 0{,}693$ | **0,693** |

A ordem é a do TF-IDF, mas D não é punido por "chuva": o BM25 olha o comprimento de um documento, e não de que mais
ele fala. O segundo "pastel" de A vale 0,260, contra 0,693 do primeiro.

### No código

`Bm25` em [`models.py`](../retrieval-models/retrieval/models.py). No prompt de busca, `:why 1` mostra a parte de cada
palavra.

## Medir um conjunto

Alguém lê documentos e diz quais respondem a cada consulta. Com essa lista de documentos relevantes, dois números
descrevem uma resposta:

$$
\text{precisão} = \frac{\text{relevantes devolvidos}}{\text{devolvidos}}
\qquad
\text{revocação} = \frac{\text{relevantes devolvidos}}{\text{relevantes}}
$$

Eles puxam para lados opostos. Devolver tudo tem revocação 1 e precisão perto de 0; devolver um documento bom tem
precisão 1 e pouca revocação.

## Medir uma ordem

As pessoas leem a partir do topo, e por isso o lugar de cada documento relevante importa.

### Exemplo resolvido

Uma consulta tem cinco documentos julgados, com graus de 0 (irrelevante) a 3 (muito relevante). Um sistema responde
com cinco documentos, um dos quais ninguém julgou, e perde um dos melhores:

| Lugar | Documento | Grau | Relevantes até aqui | Precisão aqui |
|---:|---|---|---:|---:|
| 1 | d1 | 3 | 1 | 1/1 |
| 2 | d2 | 0 | 1 | 1/2 |
| 3 | d3 | 2 | 2 | 2/3 |
| 4 | d4 | não julgado | 2 | 2/4 |
| 5 | d5 | 1 | 3 | 3/5 |
| — | d9 | 3 | | |

Todo grau acima de 0 conta como relevante, e há quatro documentos relevantes. d4 conta como irrelevante.

- A **precisão em 5** é $3/5 = 0{,}6$, e a **revocação** é $3/4 = 0{,}75$.
- A **precisão média** pega a precisão no lugar de cada documento relevante, com 0 para os que foram perdidos, e
  divide por quantos eles são:

$$
\mathrm{AP} = \frac{1 + 2/3 + 3/5 + 0}{4} = 0{,}567
$$

  A média dela entre as consultas é o **MAP**. Ela cai quando um documento relevante desce, e cai mais quando isso
  acontece perto do topo.
- O **nDCG** também usa os graus. O ganho acumulado descontado divide cada grau pelo logaritmo do seu lugar, e o
  resultado é dividido pelo da melhor ordem possível, 3, 3, 2, 1, 0:

$$
\mathrm{DCG@5} = \frac{3}{\log_2 2} + \frac{0}{\log_2 3} + \frac{2}{\log_2 4} + \frac{0}{\log_2 5} + \frac{1}{\log_2 6} = 4{,}387
$$

$$
\mathrm{nDCG@5} = \frac{4{,}387}{3 + 3/\log_2 3 + 2/\log_2 4 + 1/\log_2 5} = \frac{4{,}387}{6{,}323} = 0{,}694
$$

- A **curva de precisão e revocação** junta as duas medidas. Em cada nível de revocação, ela tem a melhor precisão
  naquela revocação ou em uma maior: aqui, 1 até a revocação 0,25, depois 0,667 até 0,5, 0,6 até 0,75 e 0 daí em
  diante.

Há outras versões do nDCG, com $2^{\text{grau}} - 1$ no lugar do grau. Números de versões diferentes não podem ser
comparados.

### No código

[`metrics.py`](../retrieval-models/retrieval/metrics.py), com o mesmo exemplo nos testes, comparado com o scikit-learn
em ordens aleatórias.

## O que ninguém julgou

Ninguém lê 16.045 documentos para cada uma de 150 consultas. A JurisTCU tem 15 documentos julgados por consulta: os
dez que um reordenador neural pôs na frente entre os candidatos do BM25 e de um modelo semântico, e cinco sorteados
entre os mil primeiros do BM25. Os outros 16.030 são desconhecidos, e as medidas acima os chamam de irrelevantes.

Isso deixa os números baixos e desiguais. Entre os dez primeiros documentos do BM25, 4,5 em média foram julgados, e
quase todos esses são relevantes. Se os outros 5,5 são bons, ninguém sabe. Três coisas ajudam a ler números assim:

1. **Informar quanto foi julgado.** Um sistema com 45% dos dez primeiros julgados e outro com 36% estão sendo
   comparados, em parte, pelo quanto concordam com os sistemas que escolheram os documentos.
2. **Ignorar o que não foi julgado.** O *bpref* só pergunta com que frequência um documento julgado irrelevante vem
   antes de um relevante. Com $R$ relevantes e $I$ irrelevantes julgados,

```math
\mathrm{bpref} = \frac{1}{R} \sum_{r} \left( 1 - \frac{\min(\text{irrelevantes antes de } r,\; \min(R, I))}{\min(R, I)} \right)
```

   sobre os documentos relevantes $r$ que foram devolvidos.
3. **Comparar só na mesma coleção, com os mesmos julgamentos**, e nunca entre coleções.

Na JurisTCU, o BM25 tem nDCG@10 de 0,543 e o TF-IDF, de 0,449, mas o bpref deles é 0,891 e 0,885. Eles ordenam os
documentos julgados quase igualmente bem. O que os separa é quantos documentos julgados trazem para o topo.

## A diferença é real?

Outro conjunto de consultas daria outros números. Um **teste de aleatorização** pergunta com que facilidade o acaso,
sozinho, daria uma diferença tão grande quanto a encontrada. Se os dois sistemas fossem iguais, trocar os valores deles
em qualquer consulta não mudaria nada de importante. Então: troca-se ao acaso, muitas vezes, e conta-se com que
frequência a diferença das médias é pelo menos tão grande quanto a real. Essa fração é o valor p.

### Exemplo resolvido

Dois sistemas são medidos em três consultas, e o primeiro é melhor por 1 em todas. Há $2^3 = 8$ maneiras de trocar, e a
diferença é tão extrema em duas delas: nenhuma troca e todas as trocas. O valor p é $2/8 = 0{,}25$. Três consultas não
bastam para dizer nada, por mais claras que pareçam.

## A escolha dos parâmetros

O melhor $k_1$ e o melhor $b$ de uma malha foram escolhidos nas consultas que os medem, e o valor deles é otimista. Um
número honesto vem de escolher em metade das consultas e medir na outra metade, e depois ao contrário. Nos enunciados
da JurisTCU, o melhor par da malha tem 0,569, os valores usuais têm 0,543, e os pares escolhidos em uma metade dão
0,558 na outra. Com os excertos também, o mesmo procedimento dá 0,419, que é menos que os 0,433 dos valores usuais: ali,
escolher em 75 consultas fez mal.

## Erros comuns

- Comparar as pontuações de duas consultas ou de dois modelos. A pontuação só ordena os documentos de uma consulta.
- Calcular a revocação de uma consulta sem documentos relevantes: é uma divisão por zero, e a consulta tem que ser
  posta de lado.
- Tomar não julgado por irrelevante sem dizer isso.
- Ajustar parâmetros nas consultas que depois são relatadas.
- Tirar a média de uma métrica entre as consultas e esquecer que um sistema pode ganhar na média e perder na maioria
  delas.

## Confira se entendeu

1. Por que C não recebe pontuação para "pastel feira" no TF-IDF, e o que isso diz sobre palavras de mesmo significado?
2. Qual é a pontuação de A no BM25 com $k_1 = 0$? A resposta depende de $b$?
3. Na ordem do exemplo, troque d2 e d3. O que muda entre a precisão em 5, a AP e o nDCG@5?
4. Um sistema devolve os mesmos dez documentos para toda consulta. Qual das suas medidas pode ser alta, e quando?
5. Rode `python -m retrieval search` e compare `:why 1` com bm25 e com tf-idf na mesma consulta.

## Referências

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008. Capítulo 1 para as consultas booleanas, 6 para o TF-IDF e o espaço vetorial, 8
  para as medidas e 11 para os modelos probabilísticos.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Partes 1 e 2. Information Processing & Management, 36(6), 779–808 e 809–840, 2000.
  De onde vem o BM25.
- SPARCK JONES, Karen. A statistical interpretation of term specificity and its application in retrieval. Journal of
  Documentation, 28(1), 11–21, 1972. A frequência inversa de documentos.
- SALTON, G.; WONG, A.; YANG, C. S. A vector space model for automatic indexing. Communications of the ACM, 18(11),
  613–620, 1975. O modelo de espaço vetorial.
- JÄRVELIN, Kalervo; KEKÄLÄINEN, Jaana. Cumulated gain-based evaluation of IR techniques. ACM Transactions on
  Information Systems, 20(4), 422–446, 2002. DCG e nDCG.
- BUCKLEY, Chris; VOORHEES, Ellen M. Retrieval evaluation with incomplete information. In: SIGIR '04, 25–32. ACM, 2004.
  O bpref.
- SMUCKER, Mark D.; ALLAN, James; CARTERETTE, Ben. A comparison of statistical significance tests for information
  retrieval evaluation. In: CIKM '07, 623–632. ACM, 2007. O teste de aleatorização.

O ISBN, os DOIs e o que foi conferido estão nas
[referências da área](../../docs/references/information-retrieval.md).
