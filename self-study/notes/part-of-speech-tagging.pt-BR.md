[English](part-of-speech-tagging.md) · **Português**

# Etiquetagem morfossintática

*O pato não nada nada.* O primeiro *nada* é um verbo, o segundo um pronome, e quem lê a frase sabe disso sem
pensar. A etiquetagem morfossintática (*part-of-speech tagging*) é dar a cada palavra a sua classe gramatical
naquela frase, e um modelo oculto de Markov é o jeito clássico de fazer isso: as palavras são vistas, as
classes estão ocultas. Este texto constrói esse modelo para o português, com atenção às duas coisas que
decidem se ele é bom: a suavização e as palavras nunca vistas.

**Antes de ler:** [modelos ocultos de Markov](hidden-markov-models.pt-BR.md), até o Viterbi, e a
[priori Beta](bayesian-updating.pt-BR.md#a-priori-beta-conjugada) como tentativas imaginadas.
**Neste repositório:** o [etiquetador morfossintático](../nlp/pos-tagging/README.pt-BR.md), sobre o
decodificador do trabalho [modelos ocultos de Markov](../bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md).

## A tarefa

Um **conjunto de etiquetas** é a lista das classes. O Universal Dependencies usa as mesmas 17 para todas as
línguas: substantivos (`NOUN`) e nomes próprios (`PROPN`), verbos (`VERB`) e auxiliares (`AUX`), adjetivos,
advérbios, determinantes, pronomes, preposições (`ADP`), dois tipos de conjunção, números, interjeições,
partículas, pontuação, símbolos, e `X` para o resto. Antes disso, as contrações são separadas em palavras
sintáticas, então *na lagoa* são três palavras: *em*/`ADP` *a*/`DET` *lagoa*/`NOUN`.

A maior parte das palavras tem uma classe só, mas as ambíguas são as comuns. No arquivo de treino do treebank
Bosque, 2.112 de 21.689 palavras distintas (em minúsculas) aparecem com mais de uma etiqueta, e essas palavras
são 64,5% do texto. Então é preciso responder a duas perguntas ao mesmo tempo: o que a **palavra** sugere, e o
que o **contexto** sugere?

### A linha de base

Dar a cada palavra a etiqueta que ela mais teve no treino, e a uma palavra nunca vista a etiqueta mais
frequente, `NOUN`. Isso ignora o contexto e já acerta 86,27% das palavras do arquivo de teste. Um etiquetador
vale o que acrescenta a isso.

## O modelo

Os estados são as etiquetas $t_1 \dots t_n$ e os símbolos as palavras $w_1 \dots w_n$. Uma frase começa depois
de um marcador e termina em outro, aonde a última etiqueta tem de poder chegar:

```math
P(w, t) = \prod_{i=1}^{n} P(t_i \mid t_{i-1})\, P(w_i \mid t_i) \;\cdot\; P(\text{fim} \mid t_n),
\qquad t_0 = \text{início}.
```

Aqui nada está oculto no treino: o corpus tem as etiquetas, então aprender é contar, e o Baum-Welch não é
preciso. As etiquetas só estão ocultas nas frases novas, em que o Viterbi acha a sequência de maior produto.

### Suavização com uma priori

Um par de etiquetas que nunca veio junto no treino tem contagem zero, e um zero apaga a frase inteira. O
remédio é o do modelo Beta-Binomial, com mais de dois resultados. Comece com uma distribuição a priori $p$ que
vale $s$ observações imaginadas, e some as contagens $n_k$, cujo total é $n$:

```math
\hat p_k = \frac{n_k + s\,p_k}{n + s}.
```

É a média de uma posteriori de Dirichlet. Com muitas contagens ela fica perto de $n_k / n$, e sem nenhuma ela
é a priori. A priori de cada contexto é a estimativa de um contexto mais curto: para uma transição, a parte de
cada etiqueta no texto todo. A mesma fórmula, com outra priori e outra força, estima tudo o que vem abaixo.

### Exemplo resolvido

Três frases de que aprender:

| | | | |
|---|---|---|---|
| o/`DET` | pato/`NOUN` | nada/`VERB` | |
| o/`DET` | gato/`NOUN` | diz/`VERB` | nada/`PRON` |
| a/`DET` | pata/`NOUN` | nada/`VERB` | |

O que *o gato diz nada* deve receber? A etiqueta mais frequente de *nada* é `VERB`, duas contra uma, então a
linha de base diz que é um verbo, e erra.

Um verbo foi seguido uma vez por um pronome e duas vezes pelo fim. As partes entre todos os 13 resultados, com
os três fins, são 3/13 para `VERB`, 1/13 para `PRON` e 3/13 para o fim. Com uma priori que vale $s = 1$:

$$
P(\text{PRON} \mid \text{VERB}) = \frac{1 + 1/13}{3 + 1} = \frac{14}{52}, \quad
P(\text{VERB} \mid \text{VERB}) = \frac{0 + 3/13}{3 + 1} = \frac{3}{52}, \quad
P(\text{fim} \mid \text{VERB}) = \frac{2 + 3/13}{4} = \frac{29}{52},
$$

e $P(\text{fim} \mid \text{PRON}) = (1 + 3/13)/2 = 8/13$. Para as palavras, usa-se a regra de Bayes, que vai
servir também para as desconhecidas: $`P(w \mid t) = P(t \mid w)\, P(w) / P(t)`$. O fator $P(w)$ é o mesmo para
todas as etiquetas da mesma palavra, então a pontuação de uma palavra é $P(t \mid w)/P(t)$. Para *nada*, ela é
$(2/3)/(3/10) = 20/9$ como verbo e $(1/3)/(1/10) = 10/3$ como pronome: mais raro, mas os pronomes são mais raros
ainda.

As duas candidatas só diferem no fim da frase, depois de *diz*/`VERB`:

$$
\underbrace{\tfrac{14}{52} \cdot \tfrac{10}{3} \cdot \tfrac{8}{13}}_{\text{PRON}} \approx 0{,}5523
\qquad
\underbrace{\tfrac{3}{52} \cdot \tfrac{20}{9} \cdot \tfrac{29}{52}}_{\text{VERB}} \approx 0{,}0715.
$$

O pronome ganha por 7,72 a 1. O forward e o backward dão a ele uma posteriori de 0,8854, depois que todas as
outras sequências ficam com a parte delas.

```mermaid
flowchart LR
    start(["início"]) --> det["DET<br/>o"] --> noun["NOUN<br/>gato"] --> verb["VERB<br/>diz"]
    verb -->|"14/52"| pron["PRON<br/>nada, 10/3"] -->|"8/13"| fim(["fim"])
    verb -->|"3/52"| verb2["VERB<br/>nada, 20/9"] -->|"29/52"| fim
```

### No código

`with_prior`, em `postag/smoothing.py`, é a fórmula acima, e `postag/tagger.py` a usa para os bigramas, com as
partes gerais como priori, e para os trigramas, com os bigramas como priori. `HmmTagger.scores` devolve
$P(t \mid w)/P(t)$ para cada palavra, e `hmm.viterbi` recebe os logaritmos.

## Palavras nunca vistas

Cerca de uma palavra em onze do arquivo de teste (9,0%) nunca apareceu no treino. A linha de base acerta 27,82%
delas. Mas uma palavra desconhecida não é um espaço em branco:

- **a terminação**: *-ção* é um substantivo, *-mente* um advérbio, *-ou* um verbo no passado;
- **a forma**: uma maiúscula no meio da frase diz nome próprio, e algarismos dizem número. Uma maiúscula na
  primeira palavra diz pouco.

### Como funciona

As palavras que virão se comportam como as **raras** do texto de treino, não como *de* e *que*. Então contam-se
só as palavras vistas no máximo 10 vezes, e estima-se $P(t \mid \text{forma})$ em passos do geral para o
particular, cada passo sendo a priori do seguinte:

```text
todas as raras  ->  raras com esta forma  ->  ... terminadas em o  ->  em ão  ->  em ção  ->  ... até 8 letras
```

Quando uma terminação nunca foi vista, a estimativa fica na última que foi. Se a priori diz `NOUN` com 0,4 e
vale 2 observações, e a terminação seguinte foi vista duas vezes, sempre em substantivos, a estimativa passa a
$(2 + 2 \cdot 0{,}4)/(2 + 2) = 0{,}7$.

Uma palavra conhecida usa a mesma estimativa como priori *dela*: as suas próprias contagens falam mais alto, e
a forma ajuda uma palavra vista uma ou duas vezes. Há um caminho só para os dois casos, e uma palavra
desconhecida é simplesmente uma palavra cujas contagens são zero.

### Exemplo resolvido

Uma frase com palavras que nenhum jornal imprimiu, etiquetada pelo modelo treinado no treebank:

```text
word         tag    meaning                     P(tag)
O            DET    determiner or article        1.000
marrecólogo  NOUN   noun                         0.963  new word
Anacleto     PROPN  proper noun                  0.877  new word
quaquejou    VERB   verb                         0.998  new word
calmamente   ADV    adverb                       1.000
```

### Quanto vale cada parte

Acurácia no arquivo de teste do Bosque, 27.604 palavras de 1.167 frases:

| Etiquetador | Todas as palavras | Conhecidas | Desconhecidas | Frases inteiras |
|---|---|---|---|---|
| etiqueta mais frequente | 86,27% | 92,08% | 27,82% | 11,91% |
| bigrama, desconhecidas como qualquer rara | 92,08% | 95,08% | 61,92% | 27,93% |
| bigrama, com a forma | 93,49% | 95,10% | 77,35% | 34,36% |
| bigrama, com o sufixo | 93,71% | 95,23% | 78,44% | 35,48% |
| bigrama, com os dois | 94,55% | 95,34% | 86,57% | 39,59% |
| trigrama, com os dois | 94,94% | 95,55% | 88,78% | 43,19% |

Só com o contexto e as etiquetas das palavras raras, mais da metade das desconhecidas já sai certa. A forma e o
sufixo ajudam em lugares diferentes, e juntos ajudam mais que qualquer um dos dois. Mesmo com 95% por palavra,
mais da metade das frases tem algum erro: os erros se somam ao longo da frase, e por isso a última coluna é tão
mais baixa.

## Duas etiquetas de contexto

Um modelo de trigramas olha as duas etiquetas anteriores, $P(t_i \mid t_{i-2}, t_{i-1})$. Não é preciso um
algoritmo novo: cada estado vira um **par** de etiquetas $(u, v)$, que só pode ir a pares $(v, t)$ que comecem
onde ele terminou.

```mermaid
flowchart LR
    a["(início, DET)"] --> b["(DET, NOUN)"] --> c["(NOUN, VERB)"] --> d["(VERB, PRON)"]
```

Com $K = 17$ etiquetas há $K^2 + K = 306$ estados, contando os pares com o início. O mesmo Viterbi roda na
tabela maior, em que quase todas as entradas são zero. Os trigramas são mais raros que os bigramas, então a
priori deles é a estimativa do bigrama: um par de etiquetas nunca visto recua sozinho para a última.

### Custo

O Viterbi com $N$ estados leva $O(N^2)$ por palavra: $17^2 = 289$ produtos para bigramas e $306^2 = 93.636$
para pares. Só $17 \cdot 306 = 5.202$ deles são possíveis, e um decodificador escrito só para trigramas usaria
apenas esses.

## Medir

- **Três partes.** Contar no arquivo de treino, escolher as forças e o maior sufixo no de desenvolvimento, e
  medir no de teste. Escolher no de teste mediria a escolha.
- **A acurácia, e as partes dela.** O número geral é dominado por pontuação, artigos e preposições. As palavras
  conhecidas e as desconhecidas têm de ser separadas.
- **A matriz de confusão.** As linhas são as etiquetas reais e as colunas as dadas. Aqui os maiores erros são
  entre `SCONJ` e `PRON`, 199 dos 1.397 erros do modelo de trigramas, e 169 deles são a palavra *que*. *Disse
  que vem* tem uma conjunção e *o bolo que vem* um pronome, e o que decide entre os dois é a estrutura da
  frase, além de duas etiquetas de contexto.
- **O limite do corpus.** No arquivo de treino *nada* aparece 57 vezes e nunca é verbo: os jornais não escrevem
  sobre patos. O modelo treinado nele etiqueta as duas palavras de *não nada nada* como pronomes, enquanto o
  treinado no texto de exemplo, em que os patos nadam, acerta.

## Erros comuns

- Usar $P(t \mid w)$ como se fosse $P(w \mid t)$: sem a divisão por $P(t)$, as etiquetas frequentes contam duas
  vezes, uma na palavra e outra na transição.
- Estimar os sufixos com todas as palavras: *-e* pareceria uma preposição, por causa de *de*.
- Tratar *O* no começo da frase como uma palavra diferente de *o*, ou qualquer maiúscula inicial como sinal de
  nome.
- Dar só a acurácia geral, ou compará-la entre conjuntos de etiquetas e corpora como se fosse o mesmo número.
- Pôr o fim da frase nas contagens e esquecê-lo na decodificação, ou o contrário.

## Confira o que aprendeu

1. No exemplo resolvido, que etiqueta *nada* receberia se a priori das transições tivesse uma força enorme?
   (Resposta: o contexto diria o mesmo depois de qualquer etiqueta, e as duas candidatas seriam
   $\frac{1}{13} \cdot \frac{10}{3}$ e $\frac{3}{13} \cdot \frac{20}{9}$, com o mesmo fim: o verbo.)
2. Por que a linha de base acerta 27,82% das desconhecidas, e não zero?
3. Rode `./run self-study/nlp/pos-tagging run tag "Eu canto o canto."` e procure as palavras que deixam o
   modelo em dúvida.
4. Rode `run compare --part dev` e `run compare --part test`. A ordem dos etiquetadores é a mesma? (Resposta:
   menos a forma sozinha e o sufixo sozinho, que trocam de lugar.)

## Referências

- BRANTS, T. TnT: a statistical part-of-speech tagger. Proceedings of the Sixth Conference on Applied Natural
  Language Processing, 224–231, 2000. Trigramas de etiquetas, sufixos das palavras raras pela regra de Bayes, e
  maiúsculas.
- DE MARNEFFE, M.-C. et al. Universal Dependencies. Computational Linguistics, 47(2), 255–308, 2021. As
  etiquetas e as palavras sintáticas.
- RADEMAKER, A. et al. Universal Dependencies for Portuguese. Depling 2017, 197–206. O treebank Bosque.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. Etiquetagem com
  modelos ocultos de Markov e o tratamento das palavras desconhecidas.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
  Etiquetadores de modelo de Markov e como medi-los.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
