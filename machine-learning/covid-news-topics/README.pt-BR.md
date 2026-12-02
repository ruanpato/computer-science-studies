[English](README.md) · **Português**

# Tópicos da coleção de notícias sobre COVID-19

Do que tratam 5.142 artigos de notícias da CBC sobre COVID-19, segundo um modelo de tópicos: os bigramas são unidos, a
matriz documento-palavra é montada, a alocação latente de Dirichlet é ajustada por um amostrador de Gibbs escrito aqui,
o número de tópicos é escolhido pela coerência das suas palavras, e os dez maiores tópicos recebem um rótulo escrito à
mão. Depois os mesmos tópicos são procurados de outros jeitos, acompanhados semana a semana e desenhados num mapa.

| | |
|---|---|
| Área | [Aprendizado de máquina](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo; NumPy, SciPy; numba, que compila o amostrador; scikit-learn para a NMF e a LDA da comparação; NLTK como referência nos testes; ruff; unittest |
| Roda em | `python` |

O amostrador é escrito aqui, e não vem do gensim, porque a imagem `python` tem tudo de que ele precisa e um amostrador de
Gibbs dá os mesmos bytes a partir da mesma semente com qualquer número de threads.

## O que pede

Os tópicos da coleção que o [trabalho de pré-processamento](../covid-news-preprocessing/README.pt-BR.md) transformou em
lemas.

- formar bigramas a partir dos lemas;
- montar o dicionário e a matriz documento-palavra;
- extrair tópicos com a alocação latente de Dirichlet, escolhendo o número deles com uma medida de coerência;
- mostrar as 10 palavras de maior peso de cada tópico;
- dar cada documento ao seu tópico dominante e ordenar os tópicos pelo número de documentos;
- rotular os 10 maiores tópicos e dizer como cada rótulo foi escolhido;
- tornar a execução reproduzível a partir de uma semente fixa, e conferi-la numa coleção pequena com dois tópicos óbvios.

## Como rodar

### A coleção

A coleção é a do trabalho de pré-processamento, com a sua licença, CC BY-NC-SA 4.0, e o seu checksum em
[datasets](../../docs/datasets.md); os textos pertencem à CBC. Ela não está no repositório. Baixe-a e processe-a uma vez,
a partir da raiz:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet
./run machine-learning/covid-news-preprocessing run process     # grava data/cbc-covid-news-processed/
```

Os tópicos leem o título e o texto de cada artigo dessa pasta. A descrição não é lida, porque em 1.877 artigos ela é o
começo do texto, e essas palavras contariam duas vezes. Os modelos vão para `data/cbc-covid-news-topics/`, que o Git
também ignora. Esta pasta tem só palavras, contagens, números e rótulos, e nenhum texto de artigo.

Sem a coleção, `--sample` usa o **Valley Courier**, 60 artigos inventados sobre uma fonte termal cheia de capivaras e um
campeonato de rolar queijo morro abaixo, feitos por [synthetic.py](newstopics/synthetic.py). Os testes e a demonstração
não precisam de mais nada; os testes que ajustam os tópicos da coleção da CBC rodam quando ela foi processada.

### Em contêiner

A partir da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run machine-learning/covid-news-topics test                    # ruff e todos os testes
./run machine-learning/covid-news-topics demo                    # oito cenas, sem entrada
./run machine-learning/covid-news-topics run phrases             # os bigramas
./run machine-learning/covid-news-topics run dictionary          # o dicionário e a matriz
./run machine-learning/covid-news-topics run choose --jobs 8     # o número de tópicos: 36 modelos, 11 minutos
./run machine-learning/covid-news-topics run fit                 # 60 tópicos, um minuto e meio
./run machine-learning/covid-news-topics run topics --all        # todos os tópicos, as palavras e o tamanho
./run machine-learning/covid-news-topics run topic 4             # um tópico em detalhe
./run machine-learning/covid-news-topics run document 525        # os tópicos de um artigo, pelo id
./run machine-learning/covid-news-topics run weeks               # os tópicos no tempo
./run machine-learning/covid-news-topics run compare             # outra semente, LDA variacional e NMF
./run machine-learning/covid-news-topics run map                 # o mapa interativo, um arquivo HTML
./run machine-learning/covid-news-topics shell                   # um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--sample`, e `--no-color` (ou a
variável `NO_COLOR`) antes do nome dele. `topics`, `topic`, `document`, `weeks`, `compare` e `map` leem o modelo que o
`fit` gravou. `python -m newstopics --help` lista tudo.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy scipy numba scikit-learn nltk`; ruff para as checagens de formato e lint | `python3 -m newstopics fit`, `python3 -m newstopics demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou `uv` | `uv run --no-project --with numpy,scipy,numba,scikit-learn,nltk python -m newstopics fit` e o mesmo com `-m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14, NumPy 2.5.5, SciPy 1.18.1, numba 0.68.1,
scikit-learn 1.9.1, NLTK 3.10.4). Nada rodou nativamente: a máquina Windows deste trabalho tem Python só pelo `uv`, sem
essas bibliotecas.

### Exemplo

Documentos sorteados de dez tópicos conhecidos, as linhas e as colunas de um quadrado de 25 palavras, e os tópicos que o
amostrador acha neles (a primeira cena do `demo`; cada célula é uma palavra, mais escura onde pesa mais):

```text
one document in each square, three of the 400:
|**::######|   |::..::....|   |####..##::|
|::##::  ::|   |::    ..  |   |  ..  ::  |
|####  ::**|   |::..    ..|   |  ::  ::  |
|::**    ..|   |......**##|   |..::..##..|
|  ::    ::|   |****....::|   |  ..  ::..|

the ten topics the sampler found, each cell a word:
|##########|   |          |   |          |   |          |   |          |
|          |   |##########|   |          |   |          |   |      ....|
|          |   |          |   |######**##|   |          |   |          |
|          |   |          |   |          |   |##########|   |          |
|          |   |          |   |          |   |          |   |########**|

|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
|##        |   |  ##      |   |    ##    |   |      **  |   |        **|
|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
|##        |   |  ##      |   |    ##    |   |      ##  |   |        ##|
```

## Dos lemas à matriz

| Passo | Resultado |
|---|---|
| documentos | 5.142 artigos, 2.019.570 lemas nos seus títulos e textos |
| bigramas | 1.227 pares que ocorrem pelo menos 20 vezes com uma PMI normalizada de pelo menos 0,5, como *public_health*, *long-term_care*, *nova_scotia* e *cruise_ship*; unidos, eles deixam 1.903.580 tokens |
| raras demais | 35.704 palavras em menos de 10 documentos |
| comuns demais | 19 palavras em mais da metade dos documentos: *say*, *covid-19*, *people*, *health*, *time*, *work*, *need*, *pandemic*, *come*, *week*, *day*, *case*, *coronavirus*, *new*, *include*, *know*, *canada*, *home*, *help* |
| dicionário | 8.561 palavras |
| matriz | 5.142 × 8.561, com 965.004 células que não são zero (2,2%) e 1.554.434 tokens |

## Quantos tópicos

A medida é a **coerência NPMI**: quanto mais do que no acaso duas das dez palavras de um tópico dividem uma janela de 10
tokens nos artigos, de −1 a 1. Ela foi escolhida entre as outras por três motivos: cada par está numa escala fixa e pode
ser calculado à mão, ela é medida na própria coleção, e há uma comparação publicada dela com o julgamento de pessoas (Lau,
Newman e Baldwin, 2014). A UMass, que conta documentos inteiros, aparece ao lado.

Cada número de tópicos foi ajustado com as sementes 102, 103 e 104:

| Tópicos | NPMI | dp entre sementes | UMass | Menor tópico | Maior tópico |
|---:|---:|---:|---:|---:|---:|
| 10 | 0,0662 | 0,0084 | −1,055 | 275 | 890 |
| 15 | 0,0754 | 0,0046 | −1,143 | 200 | 746 |
| 20 | 0,0868 | 0,0048 | −1,191 | 103 | 558 |
| 25 | 0,0875 | 0,0072 | −1,205 | 70 | 519 |
| 30 | 0,0932 | 0,0089 | −1,240 | 55 | 427 |
| 40 | 0,0942 | 0,0018 | −1,298 | 42 | 334 |
| 50 | 0,1004 | 0,0034 | −1,322 | 30 | 272 |
| **60** | 0,1060 | 0,0037 | −1,304 | 22 | 237 |
| 80 | 0,1083 | 0,0061 | −1,369 | 2 | 202 |
| 100 | 0,1059 | 0,0043 | −1,391 | 5 | 152 |
| 130 | 0,1084 | 0,0006 | −1,386 | 0 | 114 |
| 160 | 0,0992 | 0,0033 | −1,437 | 0 | 138 |

A curva sobe até 60 tópicos, é plana de 60 a 130 e cai em 160. A maior média está em 130, 0,0001 acima da de 80, e o erro
padrão de uma média é 0,0031, então a coerência não distingue esses modelos. A regra do programa é o menor número de
tópicos a até um erro padrão da maior média, que é **60**. A regra e os números acima de 60 entraram depois que uma
primeira busca, de 10 a 60, terminou com o melhor valor na ponta. A UMass diz outra coisa: é maior em 10 tópicos, porque
prefere poucos tópicos feitos de palavras frequentes.

## Os tópicos

60 tópicos, semente 102, α = 5/60, β = 0,01, 600 varreduras com 400 de aquecimento, e a média dos 10 estados guardados
depois delas. Cada documento vai para o tópico que tem a maior proporção dele. Os dez tópicos com mais documentos:

| Tópico | Rótulo | Documentos | NPMI | As 10 palavras de maior peso |
|---:|---|---:|---:|---|
| 1 | Casos confirmados e os seus contatos | 230 | 0,073 | travel, symptom, virus, confirm, test, public_health, contact, return, test_positive, patient |
| 2 | O dia a dia nas palavras das pessoas | 195 | 0,113 | just, like, think, really, thing, want, make, good, lot, try |
| 3 | O surto na China | 127 | 0,110 | china, chinese, wuhan, outbreak, virus, city, report, sars, spread, travel |
| 4 | Escolas e universidades | 125 | 0,196 | school, student, university, teacher, class, learn, education, parent, online, close |
| 5 | Locais de trabalho e sindicatos | 125 | 0,073 | worker, employee, union, staff, company, safety, statement, member, president, measure |
| 6 | Ordens de emergência e a sua fiscalização | 124 | 0,065 | order, public_health, close, measure, emergency, state_emergency, social_distance, rule, public, business |
| 7 | Ruas, parques e transporte das cidades | 123 | 0,109 | city, park, close, transit, bus, mayor, driver, public, street, service |
| 8 | A pandemia pelo mundo | 118 | 0,051 | country, italy, lockdown, government, report, world, read_happen, infection, monday, death |
| 9 | Lojas, restaurantes e mercados | 117 | 0,179 | store, customer, shop, restaurant, food, business, order, grocery_store, delivery, sell |
| 10 | Comunidades indígenas e do norte | 115 | 0,126 | community, nation, territory, nwt, chief, yukon, northern, indigenous, nunavut, north |

Esses dez têm 1.399 documentos e os outros cinquenta 3.743, que somam os 5.142 da coleção. `run topics --all` mostra o
resto: equipamento de proteção, casas de longa permanência, eventos cancelados, o preço do petróleo, prisões e tribunais,
navios de cruzeiro (o mais coerente, 0,355), a pesquisa de vacinas, eleições, esporte e um tópico para cada uma de várias
províncias. Um dos sessenta, com 48 documentos, é feito de pedaços de HTML que estavam no texto coletado (*href*, *mdash*,
*br*).

### Como os rótulos foram escolhidos

Os rótulos estão em [labels.toml](labels.toml), em inglês, escritos à mão, e o programa nunca faz um. Para cada um dos
dez tópicos, três coisas foram lidas juntas:

1. as dez palavras de maior peso;
2. as 20 palavras mais relevantes, com a relevância de Sievert e Shirley em 0,6, que faz subir as palavras frequentes no
   tópico e não em toda parte (`run topic N`);
3. os títulos dos dez artigos com a maior proporção do tópico, lidos na máquina com o comando `show` do trabalho de
   pré-processamento.

O rótulo é o nome mais curto que cobre as três. Ele diz do que tratam os artigos. Quando as palavras e os documentos não
concordaram, os documentos decidiram: o tópico 2 não tem assunto nas palavras, que são as da fala, e os seus artigos são
relatos em primeira pessoa e dicas sobre os dias em casa. O arquivo dá o motivo de cada rótulo numa frase. Cada rótulo
está preso às suas dez palavras, então um modelo com outros tópicos mostra "no label" em vez de um rótulo errado.

### No tempo

A proporção média de alguns tópicos nos artigos de uma semana (`run weeks` dá todas as semanas):

| Semana de | Artigos | Casos e contatos | China | Escolas | Ordens de emergência | Dia a dia |
|---|---:|---:|---:|---:|---:|---:|
| 2020-01-20 | 59 | 10,0% | 28,7% | 0,1% | 0,5% | 2,6% |
| 2020-02-17 | 61 | 7,1% | 11,1% | 0,9% | 0,5% | 5,1% |
| 2020-03-09 | 381 | 9,0% | 0,7% | 3,6% | 1,9% | 3,7% |
| 2020-03-16 | 526 | 5,0% | 0,6% | 2,2% | 6,5% | 5,1% |
| 2020-04-27 | 688 | 1,2% | 0,4% | 2,0% | 2,3% | 6,5% |

O surto na China é mais de um quarto das notícias do fim de janeiro e quase nada em março. As escolas têm o seu máximo na
semana de 9 de março, e as ordens de emergência na seguinte.

## Os mesmos tópicos de outros jeitos

`run compare` ajusta 60 tópicos de três outros jeitos e casa cada tópico do modelo com um deles:

| Ajustado por | NPMI | Menor | Maior | Palavras em comum, de 10 | Documentos no tópico casado | Índice de Rand ajustado |
|---|---:|---:|---:|---:|---:|---:|
| LDA por amostragem de Gibbs (o modelo) | 0,1019 | 29 | 230 | 10,0 | 100,0% | 1,000 |
| o mesmo, semente 103 | 0,1072 | 22 | 168 | 5,8 | 51,8% | 0,389 |
| LDA por Bayes variacional, scikit-learn | 0,0628 | 8 | 294 | 5,0 | 46,1% | 0,308 |
| NMF da matriz TF-IDF, scikit-learn | 0,1566 | 11 | 232 | 4,5 | 40,9% | 0,253 |

- **Outra semente é outra leitura.** Só metade dos artigos fica no tópico casado quando a semente muda. Os assuntos
  voltam, e as fronteiras entre eles mudam de lugar. Os rótulos acima são de uma execução.
- **A NMF é a mais coerente por esta medida.** O TF-IDF a leva a palavras específicas que vêm juntas, como os nomes dos
  lugares de uma região.
- **O amostrador fica à frente da LDA variacional** com os mesmos α e β. Nas barras, em que a verdade é conhecida, os
  dois acham os dez tópicos.

## Conceitos

- **Bigramas por PMI normalizada**: um par vira um token quando aparece junto muito mais do que no acaso; uma passada
  para contar e uma para unir, $O(N)$ para $N$ tokens.
- **Alocação latente de Dirichlet**: cada documento é uma mistura de tópicos, e cada tópico uma distribuição sobre
  palavras.
- **Amostragem de Gibbs colapsada**: o tópico de cada token é sorteado de novo dados todos os outros,
  $P(k) \propto (n_{dk} + \alpha)(n_{kw} + \beta)/(n_k + V\beta)$; uma varredura custa $O(NK)$ para $K$ tópicos.
- **Coerência**: a NPMI média dos pares das dez palavras de um tópico, sobre janelas deslizantes.
- **NMF**: a matriz como produto de duas sem números negativos.
- **Relevância e o mapa de tópicos**: as palavras que distinguem um tópico, e tópicos com palavras parecidas lado a lado.

A explicação completa, com exemplos resolvidos, está em [Modelos de tópicos](../notes/topic-models.pt-BR.md).

## Testes

`tests/run-tests.sh` roda `ruff format --check`, `ruff check` e os testes de `tests/` com unittest:

- `test_phrases.py`: a NPMI à mão e contra a PMI do NLTK, e quais pares são unidos;
- `test_dictionary.py`: os limites e a matriz à mão, e contra o `CountVectorizer` do scikit-learn;
- `test_gibbs.py`: as probabilidades de um sorteio à mão, as contagens depois de uma varredura, o laço compilado contra o
  mesmo código em Python puro, os mesmos bytes com uma thread e com quatro, e as dez barras achadas de novo;
- `test_coherence.py`: NPMI e UMass calculadas à mão, e as janelas deslizantes contra uma lista lenta de todas elas;
- `test_model.py`: "sessenta artigos inventados sobre uma fonte termal e um campeonato de queijo se dividem em exatamente
  esses dois tópicos", dois tópicos têm a maior coerência, os tamanhos somam o número de documentos, a mesma execução
  grava os mesmos bytes, e o número de processos não muda a escolha;
- `test_documents.py`: os arquivos que o trabalho de pré-processamento grava são os que este trabalho lê;
- `test_topicmap.py`: as distâncias contra o SciPy, e uma página só com palavras e números e sem pedido à rede;
- `test_note.py`: os exemplos resolvidos do texto de conceitos, nas duas línguas;
- `test_cli.py`: cada comando de ponta a ponta, os erros que dizem o que fazer, e a demonstração;
- `test_cbc.py` (com a coleção processada): os 60 tópicos ajustados do zero, com os tamanhos, as palavras e os rótulos da
  tabela acima.

Uma falha imprime o teste e a diferença; `build/unit.txt` guarda a execução inteira.

```sh
./run machine-learning/covid-news-topics test
```

## Limitações

- Os tópicos mudam com a semente, como a comparação mostra; nada aqui faz a média de várias execuções nem as alinha.
- O tópico dominante simplifica: ele tem menos de um terço do documento em 62% dos artigos.
- As diferenças de coerência entre 60 e 130 tópicos são menores do que as que existem entre sementes, então 60 é uma
  escolha pela simplicidade e não uma propriedade da coleção.
- A coerência é medida na coleção em que os tópicos foram ajustados, depois da remoção das stopwords, então uma janela de
  10 tokens cobre mais de 10 palavras do texto original.
- Os bigramas foram formados depois que as stopwords saíram, então um par como *state_emergency* tinha uma palavra entre
  as suas partes. Expressões mais longas só são unidas em pares.
- Os 102 artigos cujo texto repete outro artigo são mantidos, e o HTML e os links que estavam no texto coletado viraram
  palavras.
- Os rótulos foram escritos a partir das palavras e de dez títulos por tópico, e nenhuma segunda pessoa os rotulou.
- O α é o mesmo para todos os tópicos e não é aprendido.
- No mapa, duas dimensões mantêm 8% da dispersão das distâncias entre os 60 tópicos. Ele é um lugar para começar a
  leitura, e as distâncias nele são no máximo uma pista.
- As cores escuras do mapa não foram olhadas num navegador.

## Além do enunciado

- **Um amostrador de Gibbs próprio**, testado em tópicos conhecidos: a primeira cena do `demo`.
- **Um mapa interativo**, um arquivo HTML sem bibliotecas: círculos por tamanho e semelhança, as palavras de um tópico com
  um controle que vai de frequentes a distintivas, a sua proporção semana a semana e uma tabela com tudo: `run map`, e
  depois abra `data/cbc-covid-news-topics/topic-map.html`.
- **Uma comparação** com outra semente, com a LDA variacional e com a NMF, que casa os tópicos um a um: `run compare`.
- **Os tópicos no tempo**, pela data de publicação: `run weeks`.
- **Um olhar por dentro** de qualquer tópico ou artigo: `run topic 4`, `run document 525`.
- **Resultados que não dependem de threads nem de processos**: `--jobs` só muda quanto tempo o `choose` leva.
- **Uma demonstração em oito cenas**, cada uma com a sua conferência: `./run machine-learning/covid-news-topics demo`.

O [estudo de modelos de n-gramas](../../self-study/nlp/ngram-models/README.pt-BR.md) conta os mesmos bigramas com outro
fim, prever a próxima palavra.

## Referências

- BLEI, D. M. Probabilistic topic models. Communications of the ACM, 55(4), 2012.
- GRIFFITHS, T. L.; STEYVERS, M. Finding scientific topics. PNAS, 101(suppl. 1), 2004.
- RÖDER, M.; BOTH, A.; HINNEBURG, A. Exploring the Space of Topic Coherence Measures. WSDM, 2015.
- LAU, J. H.; NEWMAN, D.; BALDWIN, T. Machine Reading Tea Leaves: Automatically Evaluating Topic Coherence and Topic
  Model Quality. EACL, 2014.
- LEE, D. D.; SEUNG, H. S. Learning the parts of objects by non-negative matrix factorization. Nature, 401, 1999.
- SIEVERT, C.; SHIRLEY, K. LDAvis: A method for visualizing and interpreting topics. 2014.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
- scikit-learn 1.9, Decomposing signals in components: NMF e alocação latente de Dirichlet.

Veja as [referências de aprendizado de máquina](../../docs/references/machine-learning.md) para os ISBNs, DOIs e links.
