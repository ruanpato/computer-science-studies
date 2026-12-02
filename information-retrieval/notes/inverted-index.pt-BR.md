[English](inverted-index.md) · **Português**

# Análise de texto e índice invertido

Um buscador não lê os documentos quando a pergunta chega. Ele lê tudo uma vez, antes, e anota para cada
palavra os lugares em que ela ocorre. Essa tabela, das palavras para os lugares, é o índice invertido, e quem
decide o que conta como palavra é a análise do texto. Este texto acompanha as duas coisas, de uma frase em
português até os bytes de uma lista de postagens.

**Antes de ler:** listas ordenadas, busca binária, números binários e a ideia de tokens e stopwords (veja
[Pré-processamento de texto](../../machine-learning/notes/text-preprocessing.pt-BR.md), que trabalha com
inglês).
**Neste repositório:** o [índice invertido para o português](../inverted-index/README.pt-BR.md), de onde vêm
todos os exemplos abaixo. Os exemplos usam a gazeta inventada da pasta `samples/`, e um teste os confere.

## De um texto a termos

Um **token** é uma ocorrência de uma palavra em um texto. Um **termo** é o que o índice guarda para ela. Dois
tokens com o mesmo termo são a mesma palavra para a busca: quem pede um encontra o outro. A análise é a
função que leva de tokens a termos, e ela tem que ser a mesma para os documentos e para as consultas.

```mermaid
flowchart LR
    A[texto] --> B[normalização]
    B --> C[tokens, cada um em uma posição]
    C --> D{stopword<br/>ou clítico?}
    D -- sim --> E[posição mantida, sem termo]
    D -- não --> F[radical]
    F --> G[acentos removidos]
    G --> H[termo na sua posição]
```

### O que o português pede de um tokenizador

1. **Uma só forma para cada letra.** O Unicode escreve "ã" como um caractere ou como "a" seguido de um til
   combinante. A forma normal NFKC iguala os dois e transforma "1º" em "1o".
2. **Pronomes ligados a verbos.** Em "comprá-los", o verbo é "comprar", que perdeu o *r* antes do pronome
   *los*. Em "far-se-á", o pronome está dentro do verbo "fará". Cortar só nos hifens daria "comprá", "far" e
   "á", palavras que nenhum outro documento tem.
3. **Palavras compostas.** "guarda-chuva" vira dois tokens lado a lado, e assim é encontrado com e sem o
   hífen.
4. **Números.** "8.666/93" é a lei 8666 do ano 93: o ponto separa milhares, a vírgula separa decimais e a
   barra separa dois números.

### Exemplo resolvido

A frase "Licitá-los-ão na caixa d'água, conforme a Lei 1.042/2019." tem onze tokens:

| Posição | Escrito | Token | Termo |
|---:|---|---|---|
| 0 | Licitá-los-ão | licitarão | `licit` |
| 1 | los | los | clítico |
| 2 | na | na | stopword |
| 3 | caixa | caixa | `caix` |
| 4 | d' | de | stopword |
| 5 | água | água | `agu` |
| 6 | conforme | conforme | `conform` |
| 7 | a | a | stopword |
| 8 | Lei | lei | `lei` |
| 9 | 1.042 | 1042 | `1042` |
| 10 | 2019 | 2019 | `2019` |

Clíticos e stopwords não têm termo, mas mantêm a posição. As frases dependem disso, como se vê adiante.

### Acentos

Quem busca digita "licitacao" querendo dizer "licitação", e o índice remove os acentos dos seus termos. Isso
não basta quando há um stemmer: o RSLP conhece a terminação "-ação" e não conhece "-acao". Assim, "licitação"
daria `licit`, e "licitacao" daria outro termo. Por isso o índice guarda, para cada palavra sem acentos, a
forma acentuada que a coleção usa, quando essa forma é pelo menos dez vezes mais frequente. A palavra da
consulta é trocada por ela antes da análise. "esta" e "está" são ambas comuns, e aí nada é restaurado.

### No código

`normalize()` e `split_piece()` em [`text.py`](../inverted-index/ptindex/text.py), `Analyzer` em
[`analysis.py`](../inverted-index/ptindex/analysis.py) e `accented_forms()` em
[`index.py`](../inverted-index/ptindex/index.py).

## Radicais com o RSLP

O stemming corta as terminações de uma palavra para que as suas formas flexionadas e derivadas se encontrem:
"licitação", "licitações", "licitar" e "licitou" viram todas `licit`. O resultado não precisa ser uma
palavra. O RSLP (*Removedor de Sufixos da Língua Portuguesa*) é o removedor de sufixos que Orengo e Huyck
publicaram para o português. Ele é uma lista de regras, e cada regra tem quatro partes:

| Parte | Exemplo | Significado |
|---|---|---|
| sufixo | `ões` | a terminação que a palavra tem que ter |
| menor radical | `3` | quantas letras precisam sobrar antes dela |
| substituição | `ão` | o que entra no lugar, muitas vezes nada |
| exceções | `lápis`, `cais` | palavras, ou terminações, em que a regra não mexe |

### Como funciona

As regras estão agrupadas em sete passos. Um passo aplica a primeira regra que serve, ou nenhuma, e os três
últimos passos são alternativas: quando um deles muda a palavra, os outros não rodam.

```mermaid
flowchart TD
    P[plural] --> ADV[advérbio: -mente] --> F[feminino] --> AUG[aumentativo e diminutivo] --> N[terminações nominais]
    N -- mudou --> Z[remove os acentos]
    N -- nenhuma serve --> V[terminações verbais]
    V -- mudou --> Z
    V -- nenhuma serve --> O[vogal final]
    O --> Z
```

### Exemplo resolvido

Com as poucas regras do arquivo de amostra, "licitações" e "licitou" chegam por caminhos diferentes ao mesmo
radical:

| Passo | licitações | licitou |
|---|---|---|
| Plural | `-ões` → `ão`: licitação | nenhuma regra serve |
| Advérbio, feminino, aumentativo | nenhuma regra serve | nenhuma regra serve |
| Nominal | `-ação` → nada: licit | nenhuma regra serve |
| Verbal | não roda | `-ou` → nada: licit |
| Acentos | licit | licit |

### O que dá errado

Um stemmer comete dois tipos de erro, e os dois vêm de olhar só para as letras:

- **overstemming**: palavras diferentes se encontram. Com o conjunto completo de regras, "livro", "livre" e
  "livrar" viram todas `livr`, e "universo" e "universidade" viram `univers`;
- **understemming**: formas de uma mesma palavra ficam separadas. "ação" dá `acao`, e o plural "ações" dá
  `aco`, porque o radical antes de "ões" é curto demais para a regra do plural.

O overstemming traz documentos que ninguém queria, e o understemming perde alguns que eram procurados. Quanto
cada um custa, só se mede com consultas e julgamentos.

### No código

`Parser`, `Step.match()` e `Stemmer.trace()` em [`rslp.py`](../inverted-index/ptindex/rslp.py).
`python -m ptindex stem PALAVRA` mostra o caminho de qualquer palavra.

## O índice invertido

Numere os documentos a partir de 0. Para cada termo $t$, o índice tem uma **lista de postagens**: os
documentos que o contêm, em ordem, cada um com o número de ocorrências e as posições delas. O comprimento da
lista é a **frequência de documentos** $`\mathrm{df}_t`$, e o número de ocorrências no documento $`d`$ é a
**frequência do termo** $`\mathrm{tf}_{t,d}`$.

### Como funciona

```text
para cada documento, numerado d = 0, 1, 2, ...
    para cada termo t na posição p do documento
        junta p às posições de t em d
    para cada termo t encontrado em d
        acrescenta (d, tf, posições) à lista de t
```

Os documentos são lidos em ordem. Assim, cada lista já nasce ordenada, e não há passo de ordenação.

### Exemplo resolvido

Na gazeta, "capivara" e "capivaras" têm o termo `capivar`, que ocorre em três documentos:

| Documento | Número | tf | Posições |
|---|---:|---:|---|
| B-01 | 0 | 3 | 1, 117, 132 |
| B-09 | 8 | 2 | 5, 118 |
| B-11 | 10 | 2 | 11, 131 |

As posições acima de 100 estão no segundo campo do documento: o primeiro token de um campo vem 100 posições
depois do último do campo anterior, para que nenhuma frase passe de um para o outro.

### Custo

Construir leva tempo proporcional ao número de tokens $N$. Uma consulta de uma palavra lê uma lista e leva
tempo proporcional a $`\mathrm{df}_t`$, e não a $N$: essa é a razão de ser do índice. Ele tem uma postagem por
par de termo e documento e uma posição por token indexado.

### No código

`IndexBuilder.add()` e `Index.positional()` em [`index.py`](../inverted-index/ptindex/index.py).

## Frases

Os documentos com a frase "restos a pagar" são encontrados com duas interseções: uma de documentos e uma de
posições.

### Como funciona

1. Analisa-se a frase. "a" é stopword, e sobram `rest` à distância 0 e `pag` à distância 2.
2. Faz-se a interseção das listas de documentos, começando pela mais curta, porque o resultado nunca é maior
   que ela.
3. Em cada documento que sobrou, as posições de cada termo recuam a distância dele e passam pela interseção.
   O que fica são as posições em que a frase começa.

### Exemplo resolvido

A lista de `rest` só tem o documento B-06, com as posições 1 e 125. A lista de `pag` tem cinco documentos,
entre eles o B-06, com as posições 3, 10 e 129.

| Termo | Distância | Posições em B-06 | Recuadas |
|---|---:|---|---|
| `rest` | 0 | 1, 125 | **1**, 125 |
| `pag` | 2 | 3, 10, 129 | **1**, 8, 127 |

A frase começa na posição 1: "Os **restos** a **pagar** do baile". Na 125, o texto diz "Os restos do pudim, a
pagar", com as duas palavras longe demais, e isso não é uma resposta. Se a análise jogasse fora a stopword
junto com a posição dela, "restos pagar" também serviria, e qualquer texto com "restos" e "pagar" separados
por stopwords também.

### Custo

Com as listas na memória, o passo 2 leva tempo proporcional à soma dos comprimentos das listas, e o passo 3,
ao número de posições nos documentos que sobraram.

### No código

`phrase()` em [`query.py`](../inverted-index/ptindex/query.py). Ao lado dela, `linear_scan()` responde à
mesma pergunta lendo tudo, e os testes comparam as duas em consultas aleatórias.

## Compressão

Listas ordenadas guardam números grandes que estão perto uns dos outros. Guardar as **lacunas**, isto é, as
diferenças entre vizinhos, deixa os números pequenos, e números pequenos ocupam poucos bits quando o código
não tem largura fixa.

### Exemplo resolvido

Os números dos documentos de `capivar` são 0, 8 e 10. A primeira lacuna é o número mais 1, para que nenhuma
seja zero: 1, 8, 2. Ao lado de cada lacuna vem o tf, e a lista a codificar é **1 3 8 2 2 2**.

- **Largura fixa**: seis números de 32 bits, 24 bytes.
- **Byte variável**: sete bits do número em cada byte, com o bit alto ligado no último byte do número. Todo
  número até 127 ocupa um byte: `81 83 88 82 82 82`, 6 bytes. Um número maior, como 824, que é 110 0111000 em
  binário, ocupa dois: `06 b8`.
- **Gama de Elias**: a forma binária do número, com tantos zeros na frente quantos são os bits depois do
  primeiro. Ocupa $2\lfloor \log_2 n \rfloor + 1$ bits. Assim, 1 é `1`, 3 é `011`, 8 é `0001000` e 2 é `010`:

```text
 1   3     8       2   2   2     sobra
 1  011 0001000   010 010 010    0000     =  b1 09 20, 3 bytes
```

### Escolha do código

O gama é curto para números pequenos e longo para os grandes: 1 ocupa 1 bit e 1000 ocupa 19, contra 8 e 16 no
byte variável. As lacunas entre documentos são pequenas nos termos comuns, que são donos da maior parte das
postagens. As posições em um documento longo ficam mais distantes. No índice da coleção JurisTCU, o gama ganha
nas postagens (3,4 MB contra 7,7 MB) e perde nas posições (13,9 MB contra 12,4 MB). O byte variável também é
mais simples de decodificar, porque trabalha com bytes inteiros, e é o que o índice usa por padrão.

### No código

[`codes.py`](../inverted-index/ptindex/codes.py). `python -m ptindex stats` mede os três códigos em qualquer
índice.

## Com que frequência as palavras ocorrem

Ordene as palavras de uma coleção pela frequência. A **lei de Zipf** diz que a frequência da palavra na
posição $r$ fica perto de

$$
f(r) = \frac{C}{r^{s}}, \qquad \log f(r) = \log C - s \log r,
$$

com $s$ perto de 1: uma reta em eixos logarítmicos. Poucas palavras estão em toda parte, e a maioria é rara.
Na JurisTCU, a palavra mais comum é 5,7% dos 11,9 milhões de tokens, e metade dos 44.303 termos do índice está
em um único documento. Daí saem duas decisões. Vale a pena remover stopwords, porque uma lista curta de
palavras é dona de uma grande parte do texto: ali, as stopwords e os clíticos são 38% dos tokens. E uma lista
de postagens tem que ser barata quando tem um elemento só, porque a maioria não tem muitos mais.

## Erros comuns

- Analisar consultas e documentos de formas diferentes. Uma consulta sem stemming contra um índice de
  radicais quase não encontra nada, e nenhum erro aparece.
- Remover os acentos antes do stemming: as regras do RSLP são escritas com acentos e deixam de servir.
- Remover as stopwords junto com as posições delas, o que faz frases casarem com textos que não as têm.
- Codificar uma lacuna zero em gama, que não tem código para ela.
- Testar um índice só com palavras que estão nele. Palavras e frases sem resposta passam por outros caminhos.

## Confira se entendeu

1. Por que a busca por "restos a pagar" também encontra "restos não pagar"? Quais das palavras dela são
   indexadas?
2. Como fica 300 em byte variável e em gama? Qual dos dois é mais curto?
3. Que passo do RSLP muda "pastéis", e com que regra? Experimente
   `python -m ptindex stem --sample pastéis`.
4. Dois termos têm listas de 10 e de 10.000 documentos. No máximo quantos documentos têm os dois, e qual lista
   convém ler primeiro?
5. O que mudaria no índice se o primeiro token do segundo campo viesse logo depois do último do primeiro?

## Referências

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New
  York: Cambridge University Press, 2008. Capítulos 1 e 2 para o índice, a análise e as consultas
  posicionais, e capítulo 5 para a lei de Zipf e os dois códigos.
- ORENGO, V. M.; HUYCK, C. A stemming algorithm for the Portuguese language. In: Proceedings Eighth Symposium
  on String Processing and Information Retrieval, 186–193. IEEE, 2001. O artigo do RSLP.
- ELIAS, P. Universal codeword sets and representations of the integers. IEEE Transactions on Information
  Theory, 21(2), 194–203, 1975. O código gama.
- ZOBEL, Justin; MOFFAT, Alistair. Inverted files for text search engines. ACM Computing Surveys, 38(2),
  artigo 6, 2006. Um levantamento de como índices são construídos, comprimidos e consultados.

O ISBN, os DOIs e o que foi conferido estão nas
[referências da área](../../docs/references/information-retrieval.md).
