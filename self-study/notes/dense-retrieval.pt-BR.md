[English](dense-retrieval.md) · **Português**

# Busca densa e respostas a partir de trechos

Uma busca por palavras acha os trechos que têm palavras em comum com a consulta. Uma busca densa dá um vetor a cada trecho, e acha
aqueles cujos vetores apontam para o mesmo lado, mesmo sem uma palavra em comum. Com qualquer uma das duas, um modelo de linguagem
pode responder a uma pergunta com o que foi achado, em vez de com o que lembra. Este texto explica as três peças, como juntar as
duas buscas, como buscar depressa e como medir o conjunto sem se enganar.

**Antes de ler:** [Modelos de recuperação e como medi-los](../../information-retrieval/notes/ranking-and-measuring.pt-BR.md), para
o BM25, o nDCG e os julgamentos; [Vetores de palavras](word-embeddings.pt-BR.md); [Atenção e
transformers](attention-and-transformers.pt-BR.md), para o modelo de linguagem.
**Neste repositório:** [busca densa e respostas](../nlp/dense-retrieval/README.pt-BR.md), cujos testes conferem cada número
calculado neste texto.

## O que as palavras não alcançam

No mural de Vila Marreca está este aviso:

```text
A oficina da Rua do Dedo Torto conserta furadeira e serrote toda terça.
```

Alguém com um alicate velho procura por *alicate enferrujado*. Não há palavra em comum, e o BM25 dá zero à oficina: é como se ela
não existisse. Reduzir as palavras ao radical e usar listas de sinônimos ajuda nos casos em que alguém pensou. Isso é o
**descasamento de vocabulário**, e ele cresce quando as perguntas e os trechos são escritos por pessoas diferentes, como um
cidadão e um tribunal.

## Um vetor para cada trecho

A ideia é pôr os trechos num espaço em que estar perto é falar da mesma coisa. A consulta vai para o mesmo espaço, e a resposta é
a vizinhança dela. A proximidade é o **cosseno**. Se todos os vetores são divididos antes pelo seu comprimento, ele é só o produto
escalar.

Para a consulta $`(0{,}6;\ 0{,}8)`$ e três trechos, todos de comprimento 1:

| Trecho | Vetor | Cosseno | Lugar |
|---|---|---|---|
| A | $(1; 0)$ | 0,60 | 3 |
| B | $(0; 1)$ | 0,80 | 2 |
| C | $`(0{,}8;\ 0{,}6)`$ | $0{,}48 + 0{,}48 = 0{,}96$ | 1 |

Aqui há dois jeitos de fazer os vetores.

### A média dos vetores das palavras

Pegue o [vetor de cada palavra](word-embeddings.pt-BR.md), e o trecho é a média deles. Não custa nada e não pede um treino
próprio. *Alicate*, *furadeira* e *serrote* são vizinhas, então a oficina é achada.

Há duas fraquezas. Toda palavra pesa igual, e as muitas que não dizem nada puxam todas as médias para o mesmo lugar; pesar cada
palavra pelo idf, o peso que as palavras raras têm no BM25, ajuda. E a ordem some: *o gato perdeu o rato* e *o rato perdeu o gato*
têm o mesmo vetor. Um trecho longo sobre muitas coisas fica no meio de todas elas.

### Um modelo treinado para isso

Um transformer sem a máscara causal lê o texto inteiro, e o vetor de uma das posições representa o todo. O modelo é treinado para
isso. Os exemplos são pares de uma pergunta $q$ e do trecho $p^{+}$ que a responde; com eles vão os trechos $p_1, \ldots, p_n$ de
outras perguntas, sendo $p^{+}$ um deles, e a perda pede que o certo tenha o maior cosseno:

$$
\ell = -\ln \frac{\exp(q \cdot p^{+} / \tau)}{\sum_{i} \exp(q \cdot p_i / \tau)}.
$$

É o mesmo softmax da próxima palavra, com trechos no lugar de palavras. Com os cossenos 0,8 para o certo e 0,5 e 0,2 para outros
dois, e $\tau = 0{,}1$, o trecho certo tem a probabilidade $1/(1 + e^{-3} + e^{-6}) = 0{,}950$ e a perda é 0,051. Treinado em
pares suficientes, o modelo aprende quais diferenças de redação não importam.

A consulta e o trecho nunca se encontram dentro do modelo. É o que o torna rápido: os vetores dos trechos são calculados uma vez,
e uma consulta custa uma passada do modelo e um produto com cada trecho. É também o limite, porque um vetor só precisa guardar
tudo o que alguém pode perguntar de um trecho. Modelos que leem os dois juntos (*rerankers*) são melhores e muito mais lentos,
então só reordenam os primeiros resultados.

## Achar os vizinhos

**Exata.** Multiplique a consulta por todos os vetores e fique com os $k$ melhores. Para $N$ trechos de $d$ números são $N d$
multiplicações: 16 mil trechos de 384 números são 6 milhões, menos de dois milissegundos para um processador. A busca exata é a
escolha certa por mais tempo do que se imagina.

**Aproximada.** Para muitos milhões, abre-se mão de alguns vizinhos em troca de velocidade. O **arquivo invertido** agrupa os
trechos em volta de $g$ centros com o [k-means](clusters-components-and-mixtures.pt-BR.md), compara a consulta com os centros e
depois só com os trechos dos $m$ grupos mais próximos. Se os grupos tivessem o mesmo tamanho, as comparações seriam

$$
g + \frac{m}{g} N.
$$

Com $`N = 16\,000`$, $g = 128$ e $m = 8$ elas são $`128 + 1\,000 = 1\,128`$, 7% das exatas. O que se perde são os vizinhos do
outro lado de uma fronteira entre grupos. A medida é a **revocação** da busca em relação à exata: dos dez vizinhos verdadeiros,
quantos vieram. Não a confunda com a revocação dos trechos que respondem à consulta: uma busca aproximada pode perder vizinhos que
eram irrelevantes de qualquer jeito.

## Juntar as duas buscas

As duas erram em lugares diferentes. As palavras são exatas: o número de uma lei, um nome, uma expressão fixa. Os vetores são
tolerantes: outra redação, uma ideia próxima. As pontuações não têm unidade em comum, porque o BM25 não tem limite superior e os
cossenos de um modelo ficam numa faixa estreita. Tome quatro trechos:

| Trecho | BM25 | lugar | cosseno | lugar |
|---|---|---|---|---|
| A | 12 | 1 | 0,70 | 2 |
| B | 8 | 2 | 0,50 | 4 |
| C | 2 | 3 | 0,90 | 1 |
| D | 0 | 4 | 0,60 | 3 |

**Pelos lugares.** A fusão por posição recíproca (*reciprocal rank fusion*) dá $1/(60 + \text{lugar})$ por lista e soma. A recebe
$1/61 + 1/62 = 0{,}0325$, C recebe $1/63 + 1/61 = 0{,}0323$, B recebe $1/62 + 1/64 = 0{,}0318$ e D, $1/64 + 1/63 = 0{,}0315$. O 60
vem dos autores do método, e faz os primeiros lugares contarem pouco mais que os seguintes. Não há nada a escolher, e se perde a
informação de se um trecho ganhou de longe ou por um fio.

**Pelas pontuações.** Ponha cada lista numa escala em que a menor é 0 e a maior é 1, e tome $w$ de uma e $1 - w$ da outra. Com
$w = 0{,}5$:

| Trecho | BM25 na escala | cosseno na escala | metade de cada |
|---|---|---|---|
| A | 1 | 0,50 | 0,750 |
| B | 0,667 | 0 | 0,333 |
| C | 0,167 | 1 | 0,583 |
| D | 0 | 0,25 | 0,125 |

As distâncias ficam, e o $w$ precisa ser escolhido. Escolhê-lo nas mesmas consultas que depois são relatadas favorece o resultado.
Com poucas consultas, escolha numa metade e meça na outra, e depois ao contrário.

## Respostas a partir de trechos

Um modelo de linguagem responde com os seus pesos, com fluência, saiba ou não. Ponha os trechos na frente dele e a tarefa muda: de
lembrar para ler. O método inteiro é um texto:

```text
[system]    Responda com poucas palavras, usando só o que está escrito nos trechos. Se a resposta não estiver neles, diga: não sei.
[user]      Trechos:
            [1] ...
            [2] ...
            [3] ...

            Pergunta: ...
[assistant]
```

e o modelo continua dali, token a token. Isso é a **geração apoiada em busca** (*retrieval-augmented generation*, RAG). Ela traz
três coisas: o conhecimento pode ser trocado sem treino, pode ser privado, e a resposta vem com os trechos que estavam na frente
do modelo, e uma pessoa pode conferir.

Essa última pede cuidado com as palavras. Os trechos mostrados são os que o modelo *recebeu*. Nada garante que a resposta esteja
neles, nem que tenha saído deles e não da memória.

### Onde dá errado

```mermaid
flowchart LR
    Q["pergunta"] --> S["busca"] --> P["trechos"] --> M["modelo de linguagem"] --> A["resposta"]
    S -. "o trecho não está<br/>entre os primeiros" .-> E1["nada para ler"]
    M -. "lê a linha errada,<br/>ou nem lê" .-> E2["uma resposta errada<br/>com o trecho certo"]
    M -. "a coleção<br/>não tem a resposta" .-> E3["uma resposta inventada<br/>no lugar de 'não sei'"]
```

Por isso um número só não basta. Para perguntas cuja resposta e cujo trecho são conhecidos, conte em separado:

- **achou:** um trecho certo estava entre os entregues?
- **certa:** a resposta tem o que foi pedido?
- **desistiu:** quantas vezes o modelo disse que não sabe, quando havia resposta?
- **recusou:** das perguntas que a coleção não responde, quantas ele recusou?

E sempre as mesmas perguntas **sem trechos**. Se o modelo as acerta assim, as perguntas mediam a memória dele. As perguntas deste
repositório são sobre uma cidade inventada por essa razão, e também sobre uma coleção de verdade.

Mais trechos aumentam a chance de o certo estar ali, e dão ao modelo mais onde se perder. Também custam: ler os trechos toma a
maior parte do tempo de uma resposta curta.

## Dentro de um modelo de linguagem de hoje

O modelo que responde aqui tem 494 milhões de parâmetros, e é o [transformer desta área](attention-and-transformers.pt-BR.md) com
quatro peças trocadas.

- **Posições rotativas.** Nada é somado aos vetores dos tokens. Cada par de números da consulta do lugar $p$ gira pelo ângulo
  $p\theta$, e o da chave do lugar $j$, por $j\theta$, então o produto delas só depende de $p - j$. Com $\theta = 45°$, uma
  consulta e uma chave iguais a $(1; 0)$ nos lugares 4 e 1 têm o produto $\cos 135° = -0{,}707$, e nos lugares 10 e 7, o mesmo.
  Cada par tem o seu $\theta$, do rápido ao lento.
- **RMSNorm.** O vetor é dividido pela raiz da média dos quadrados, e nenhuma média é subtraída. Para $(1; 2; 3; 6)$ essa raiz é
  $\sqrt{50/4} = 3{,}536$ e o resultado é $`(0{,}283;\ 0{,}566;\ 0{,}849;\ 1{,}697)`$.
- **SwiGLU.** A rede densa ganha uma terceira matriz. Uma faz os números, e outra faz a porta pela qual cada um deles é
  multiplicado: $`W_3\,(\mathrm{silu}(W_1 x) \odot W_2 x)`$, com $\mathrm{silu}(z) = z/(1 + e^{-z})$.
- **Consultas agrupadas.** As 14 cabeças dividem 2 conjuntos de chaves e valores. O cache fica sete vezes menor, e é ele que
  limita o tamanho de uma conversa.

## Medir com poucos julgamentos

Ninguém lê 16 mil trechos para 150 consultas. Os juízes de uma coleção leem um **conjunto** (*pool*): os primeiros resultados de
algumas buscas. Uma busca nova traz trechos que ninguém julgou, e as medidas usuais os contam como irrelevantes. Se o conjunto foi
feito com buscas de um tipo, as de outro tipo são punidas por aquilo que fazem de melhor.

Duas verificações ajudam. A parcela julgada dos dez primeiros diz quanto do resultado é conhecido. E a bpref só olha para a ordem
dos julgados. Quando um sistema tem um nDCG menor e uma parcela julgada menor, parte da distância pode ser silêncio, e a frase
honesta dá os dois números.

Com as mesmas consultas, compare uma a uma. A diferença de duas médias diz pouco quando uma busca ganha em 57 consultas e perde em
88. Um teste de aleatorização pergunta com que frequência o acaso sozinho, trocando ao acaso os dois resultados de cada consulta,
    dá uma diferença tão grande.

## Erros comuns

- **Julgar a busca só pelas respostas.** Um modelo com boa memória esconde uma busca ruim, e um modelo fraco esconde uma boa.
- **Comparar com uma busca por palavras fraca.** Sem radicais e sem bons parâmetros, o BM25 perde de qualquer coisa.
- **Vetores de dois modelos.** A consulta e os trechos precisam passar pelo mesmo modelo, com o mesmo tratamento.
- **Esquecer de dividir pelo comprimento.** Sem isso o produto escalar prefere os vetores longos.
- **Trechos mais longos do que o modelo lê.** O que passa do limite é cortado, em silêncio.
- **Escolher o peso nas consultas de teste.**
- **Confiar na resposta porque as fontes estão listadas.**

## Confira o que entendeu

1. Na tabela dos cossenos, que trecho ganha para a consulta $(1; 0)$? E se C fosse $`(1{,}6;\ 1{,}2)`$, sem dividir pelo
   comprimento?
2. Com $`N = 1\,000\,000`$ e $m = 1$, que número de grupos $g$ dá menos comparações?
3. No exemplo dos quatro trechos, para quais pesos $w$ C vem antes de A?
4. A busca acha o trecho em todas as 13 perguntas e 9 respostas estão certas. O que mais é preciso olhar antes de culpar o modelo?
5. Rode `./run self-study/nlp/dense-retrieval run search --collection village --by terms "alicate enferrujado"`, e depois com
   `--by idf`. E `"processo 1987"`?

## Referências

- KARPUKHIN, V. et al. Dense Passage Retrieval for Open-Domain Question Answering. EMNLP, 6769–6781, 2020. Um vetor para a
  pergunta, um para o trecho, e a perda com os trechos das outras perguntas.
- REIMERS, N.; GUREVYCH, I. Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. EMNLP-IJCNLP, 3980–3990, 2019. Por que
  os dois não deveriam precisar se encontrar dentro do modelo.
- THAKUR, N. et al. BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models. arXiv, 2021. O BM25
  ao lado das buscas densas em muitas coleções.
- CORMACK, G. V.; CLARKE, C. L. A.; BUETTCHER, S. Reciprocal rank fusion outperforms Condorcet and individual rank learning
  methods. SIGIR, 758–759, 2009.
- JÉGOU, H.; DOUZE, M.; SCHMID, C. Product Quantization for Nearest Neighbor Search. IEEE Transactions on Pattern Analysis and
  Machine Intelligence, 33(1), 117–128, 2011. O arquivo invertido de vetores.
- LEWIS, P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. arXiv, 2020.
- SU, J. et al. RoFormer: Enhanced transformer with Rotary Position Embedding. Neurocomputing, 568, 127063, 2024; ZHANG, B.;
  SENNRICH, R. Root Mean Square Layer Normalization. arXiv, 2019; SHAZEER, N. GLU Variants Improve Transformer. arXiv, 2020;
  AINSLIE, J. et al. GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints. EMNLP, 4895–4901, 2023.
  As quatro peças.
- BUCKLEY, C.; VOORHEES, E. M. Retrieval evaluation with incomplete information. SIGIR, 25–32, 2004. A bpref. Está nas
  [referências de recuperação de informação](../../docs/references/information-retrieval.md).

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
