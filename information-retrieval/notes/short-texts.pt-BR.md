[English](short-texts.md) · **Português**

# Busca em textos curtos

Uma manchete tem umas sete palavras que importam, e diz cada uma delas uma vez. Os modelos que ordenam documentos longos
ainda rodam sobre ela, mas parte do que eles medem já não está lá. Este texto mostra o que sobra do BM25 quando toda
palavra aparece uma vez, como ler uma precisão em k quando a consulta tem só algumas respostas boas, como buscar uma
palavra que ainda está sendo digitada, e como perceber que duas manchetes dão a mesma notícia.

**Antes de ler:** [Modelos de recuperação e como medi-los](ranking-and-measuring.pt-BR.md), para o BM25 e a precisão em
k, e [Análise de texto e índice invertido](inverted-index.pt-BR.md), para os termos e as listas de postagens.
**Neste repositório:** a [busca em manchetes de notícias](../headline-search/README.pt-BR.md), sobre o
[índice invertido](../inverted-index/README.pt-BR.md) e os [modelos de recuperação](../retrieval-models/README.pt-BR.md)
desta área. Um teste confere todos os exemplos resolvidos abaixo.

Os exemplos usam quatro manchetes, sem stopwords e sem stemmer:

| Manchete | Texto | Tamanho |
|---|---|---:|
| A | pato bravo | 2 |
| B | pato atravessa avenida movimentada | 4 |
| C | lago recebe patos | 3 |
| D | chuva enche lago | 3 |

São $N = 4$ manchetes, com tamanho médio 3.

## Quando toda palavra aparece uma vez

O BM25 multiplica o peso de uma palavra, o seu idf, por um fator que depende de quantas vezes a palavra aparece no
documento e de quão longo ele é. Com uma ocorrência, o fator é

```math
f(|d|) = \frac{k_1 + 1}{1 + k_1 \left(1 - b + b \, \frac{|d|}{\overline{|d|}}\right)}
```

Daí saem duas coisas.

- Com $b = 0$, o fator é 1 para todo $k_1$. A pontuação de uma manchete é a soma dos idf das palavras que ela tem, e nada
  mais.
- Com $b > 0$, o fator passa de 1 numa manchete mais curta do que a média e fica abaixo de 1 numa mais longa. O $k_1$ foi
  feito para dizer com que rapidez as repetições param de contar. Aqui não há repetições, e tudo o que ele faz é dizer
  quanto o tamanho conta: de nada, com $k_1 = 0$, até um fator que se aproxima de
  $`1 / (1 - b + b\,\lvert d\rvert / \overline{\lvert d\rvert})`$ quando ele cresce.

O TF-IDF perde a mesma parte: $1 + \ln 1 = 1$, e um peso é só o idf da palavra.

### Exemplo resolvido

A consulta é "pato", que está em A e em B, e por isso o idf dela é $\ln(1 + 2{,}5 / 2{,}5) = 0{,}693$. Com $k_1 = 1{,}2$:

| Manchete | Tamanho | Fator, $b = 0{,}75$ | Pontuação, $b = 0{,}75$ | Pontuação, $b = 0$ |
|---|---:|---:|---:|---:|
| A | 2 | $2{,}2 / 1{,}9 = 1{,}158$ | **0,803** | **0,693** |
| B | 4 | $2{,}2 / 2{,}5 = 0{,}880$ | **0,610** | **0,693** |

Com o tamanho, A ganha porque diz menos. Sem ele, A e B empatam, e o programa tem que pôr uma das duas na frente por uma
razão que não tem nada a ver com a consulta.

### Uma manchete curta é melhor?

O desconto pelo tamanho foi feito para documentos longos, por duas razões: um documento longo repete palavras só por ser
longo, e pode tratar de muitas coisas. A primeira razão some quando nada se repete. A segunda é fraca: uma manchete de
nove palavras trata de uma notícia, como uma de cinco, e conta mais sobre ela.

Então dá para esperar que menos desconto seja melhor, e a medida da [busca em
manchetes](../headline-search/README.pt-BR.md#o-que-sobra-do-bm25) concorda, com cuidado. Nas 18 consultas dela, o
nDCG@10 é 0,859 com $b = 0$ e 0,828 com $b = 0{,}75$. Mas, com $b = 0$, 91% dos dez primeiros resultados estão empatados
com outro, e a coleção está na ordem dos dias. Pôr os empates na ordem inversa dá 0,847, e ao acaso, 0,857 em média. Uma
diferença entre duas configurações tem que ser maior do que aquilo que os empates fazem sozinhos, e a ordem dos empates
tem que ser dita.

### No código

`weight()` e `ties()` em [`measure.py`](../headline-search/headline_search/measure.py); o comando `parameters` imprime as
tabelas.

## Poucas respostas boas

A precisão em $k$ é a parte dos $k$ primeiros lugares com um documento relevante. Quando uma consulta tem $R$ documentos
relevantes e $R < k$, alguns lugares estão errados em qualquer ordem, e o maior valor possível é

$$
\frac{\min(R, k)}{k}
$$

### Exemplo resolvido

Uma consulta tem duas manchetes relevantes, e a ordem as põe nos lugares 1 e 3:

| $k$ | Relevantes nos $k$ primeiros | P@k | Maior possível | Achadas, das que cabem |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1,000 | 1,000 | 1,000 |
| 3 | 2 | 0,667 | 0,667 | 1,000 |
| 5 | 2 | 0,400 | 0,400 | 1,000 |
| 10 | 2 | 0,200 | 0,200 | 1,000 |

A P@10 é 0,2, e nenhum sistema faz melhor. Uma média de P@10 sobre consultas com poucos documentos relevantes diz mais
sobre as consultas do que sobre o sistema. Há três saídas:

1. escolher um $k$ pequeno, perto do número de documentos relevantes;
2. imprimir o maior valor possível ao lado de cada precisão;
3. dividir uma pelo outro, o que dá a última coluna: os documentos relevantes achados, sobre o máximo que cabe em $k$
   lugares. A média disso sobre as consultas dá o mesmo peso a cada uma.

As medidas que olham a ordem inteira, AP e nDCG, dividem pela melhor ordem de cada consulta e não têm esse problema.

### No código

`Precision` e `measure()` em [`measure.py`](../headline-search/headline_search/measure.py).

## Uma palavra que não terminou

Uma busca que responde a cada tecla tem uma última palavra que ainda pode crescer. "pat" não é uma palavra da coleção.
Ela está no lugar de todas as palavras que começam assim.

### Como funciona

1. Guarde todas as palavras da coleção em ordem alfabética, sem acentos.
2. Ache o lugar das letras digitadas com uma busca binária. As palavras que começam com elas são as que vêm dali em
   diante, lado a lado.
3. Trate os termos dessas palavras como **um** termo: a frequência de documentos dele é o número de documentos com pelo
   menos um deles, e a frequência em um documento é a soma das deles.

### Exemplo resolvido

"pat" está no lugar de "pato", em A e B, e de "patos", em C. Somadas como duas palavras de uma consulta, elas dariam

| Palavra | Manchetes | idf |
|---|---:|---:|
| pato | 2 | $\ln(1 + 2{,}5 / 2{,}5) = 0{,}693$ |
| patos | 1 | $\ln(1 + 3{,}5 / 1{,}5) = 1{,}204$ |
| "pat..." como um termo | 3 | $\ln(1 + 1{,}5 / 3{,}5) = 0{,}357$ |

e C ganharia por ter a forma mais rara, que ninguém pediu. Como um termo, as três manchetes têm o mesmo idf, e as próximas
letras digitadas decidem. Um complemento raro não é melhor do que um comum.

### Custo

A busca binária faz $O(\log V)$ comparações em um vocabulário de $V$ palavras, e o resto é ler as listas de postagens dos
complementos. As primeiras letras são as caras, porque têm mais complementos. É por isso que a busca começa na segunda
letra.

### No código

`Engine.starting_with()`, `Engine.groups()` e `Engine.group_scores()` em
[`engine.py`](../headline-search/headline_search/engine.py).

## A mesma notícia duas vezes

Dois sites contam a mesma história, e uma lista de resultados a repete. O **índice de Jaccard** de dois conjuntos de
termos é

$$
J(A, B) = \frac{|A \cap B|}{|A \cup B|}
$$

1 quando os dois têm os mesmos termos, em qualquer ordem, e 0 quando não têm nenhum em comum. Duas manchetes com um índice
a partir de um limiar são tomadas como a mesma notícia.

Documentos longos são comparados por sequências de várias palavras, os *shingles*, porque dois documentos longos têm
muitas palavras soltas em comum por acaso. Numa manchete, uma sequência de quatro palavras é mais da metade dela, e mudar
uma palavra quebra todas, então aqui os conjuntos têm termos soltos.

### Exemplo resolvido

| Par | Em comum | Ao todo | Índice |
|---|---:|---:|---:|
| {greve, pasteleiros, começa, vila} e {greve, pasteleiros, começa, óleo} | 3 | 5 | 0,6 |
| {greve, pasteleiros, começa} e {greve, pasteleiros, acaba} | 2 | 4 | 0,5 |

O segundo par é o começo e o fim de uma greve. Uma palavra muda, é justamente a que importa, e o índice não tem como saber
disso. Com um limiar de 0,5, as duas ficam juntas, e com 0,6 o limiar já perde pares que dizem o mesmo com outras
palavras. Não há limiar que separe os dois casos, porque o índice conta palavras, e não o que elas dizem.

### De pares a grupos

Ser parecido não passa adiante: se X parece Y e Y parece Z, X e Z podem ter pouco em comum. Juntar tudo o que uma corrente
liga termina em grupos compridos de notícias diferentes. Em uma lista de resultados há uma saída simples: descer a lista e
pôr cada resultado embaixo do primeiro acima dele que seja parecido, comparando só com os que não foram postos embaixo de
outro.

### Custo

Comparar todos os pares de $n$ documentos faz $n(n-1)/2$ comparações. O índice poupa a maioria: cada lista de postagens
diz os pares que têm aquele termo em comum, e somar 1 para cada um dá o tamanho de todas as interseções que não são
vazias. Para coleções grandes de documentos longos há resumos de tamanho fixo, como o min-wise hashing, que estimam o
índice sem ler os conjuntos.

### No código

`jaccard()`, `pairs()` e `fold()` em [`similar.py`](../headline-search/headline_search/similar.py).

## Erros comuns

- Ajustar o $k_1$ em textos sem repetição e explicar o resultado com repetições. Ele só muda o que o tamanho faz.
- Ler uma P@10 baixa como um sistema ruim quando as consultas têm três documentos relevantes.
- Esquecer os empates. Com textos curtos e poucas palavras na consulta, a maioria das pontuações é igual, e a ordem do
  arquivo decide o que as pessoas veem.
- Dar a cada complemento de uma palavra inacabada o seu próprio idf, de modo que erros de digitação e formas raras ganhem.
- Tomar dois textos com quase as mesmas palavras como a mesma notícia. "Sobe" e "cai" estão a uma palavra de distância.

## Confira se entendeu

1. Por que as pontuações de A e B são iguais com $b = 0$, e qual das duas vem primeiro no programa?
2. Qual é o fator de B com $k_1 = 0$? E com um $k_1$ muito grande e $b = 0{,}75$?
3. Uma consulta tem 7 documentos relevantes, e um sistema acha todos nos 10 primeiros lugares. Qual é a P@10 dele, e que
   parte do possível ele achou?
4. Quais manchetes "pat" acha, e quais "pato" seguido de um espaço? O que um stemmer mudaria?
5. Rode `python -m headline_search similar --sample --threshold 0.4`. Quais dos pares novos são a mesma notícia?

## Referências

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008. Capítulo 8 para a precisão em k e 11 para os modelos probabilísticos.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Parts 1 and 2. Information Processing & Management, 36(6), 779–808 e 809–840, 2000.
  De onde vêm o $k_1$ e o $b$.
- BRODER, A. Z. On the resemblance and containment of documents. In: Proceedings. Compression and Complexity of
  SEQUENCES 1997, 21–29. IEEE Computer Society. Os shingles, o índice de dois conjuntos deles e a estimativa dele.

O ISBN, o DOI e o que foi conferido estão nas
[referências da área](../../docs/references/information-retrieval.md).
