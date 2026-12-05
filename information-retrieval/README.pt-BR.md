[English](README.md) · **Português**

# Recuperação de informação

Como um buscador encontra documentos: a análise do texto, o índice, os modelos que ordenam sobre ele e como
saber se as respostas são boas. Os textos são em português. Cada pasta abaixo é um trabalho próprio, com o seu
README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [inverted-index](inverted-index/README.pt-BR.md) | `ptindex`, um pacote e uma ferramenta de terminal sem dependências: tokens e normalização para o português, com os pronomes ligados aos verbos; stopwords; o stemmer RSLP lido de um arquivo de regras, com o rastro das regras; um índice invertido posicional com os códigos de byte variável e gama de Elias, salvo em um formato documentado; busca de palavras e frases com os acentos da consulta restaurados; estatísticas e um gráfico de Zipf; o stemmer comparado com o NLTK e o índice com uma varredura linear | `python`, com a coleção, as regras e as stopwords baixadas por `tools/fetch_dataset.py` |
| [retrieval-models](retrieval-models/README.pt-BR.md) | `retrieval`, um pacote e uma ferramenta de terminal sobre esse índice: expressões booleanas com AND, OR, NOT, frases e parênteses; TF-IDF com similaridade do cosseno; BM25; precisão, revocação, MAP, nDCG, bpref e a fração de documentos julgados; os três modelos comparados nas 150 consultas da JurisTCU com um teste de aleatorização e ao lado dos números do artigo dela; uma varredura de $k_1$ e $b$ e curvas de precisão e revocação, com gráficos em SVG; o efeito de cada passo da análise; um prompt de busca que marca as ocorrências e explica uma pontuação | `python`, com a coleção, as consultas e os julgamentos baixados por `tools/fetch_dataset.py` |
| [headline-search](headline-search/README.pt-BR.md) | `headline_search`, uma ferramenta de terminal sobre os dois pacotes para as manchetes que o [raspador de notícias](../self-study/news-scraper/README.pt-BR.md) imprime: o formato da saída dele e um conversor; consultas com resultados ordenados, também enquanto são digitadas; a mesma notícia de dois sites juntada pelo índice de Jaccard; manchetes por dia; precisão em $k$ com o maior valor possível dela, em 18 consultas marcadas à mão sobre 104 manchetes inventadas; e o que sobra do $k_1$ e do $b$ quando nenhuma palavra se repete | `python`; as manchetes dos sites são coletadas por quem usa e não estão no repositório |

A partir da raiz do repositório:

```sh
# uma vez: a coleção, as consultas e os julgamentos dela, as regras do stemmer e as stopwords
uv run tools/fetch_dataset.py juristcu-documents juristcu-queries juristcu-judgements rslp-portuguese portuguese-stopwords
./run information-retrieval/inverted-index test                          # ruff e todos os testes
./run information-retrieval/inverted-index demo                          # sete cenas, sem entrada
./run information-retrieval/inverted-index run build                     # indexa a coleção, em data/
./run information-retrieval/inverted-index run lookup "restos a pagar"   # uma frase
./run information-retrieval/retrieval-models test                        # ruff e todos os testes
./run information-retrieval/retrieval-models demo                        # sete cenas, sem entrada
./run information-retrieval/retrieval-models run index                   # uma vez: os índices que ele usa
./run information-retrieval/retrieval-models run search                  # o prompt de busca
./run information-retrieval/retrieval-models run compare                 # os três modelos, medidos
./run information-retrieval/headline-search test                         # ruff e todos os testes
./run information-retrieval/headline-search demo                         # oito cenas, sem entrada
./run information-retrieval/headline-search run search --sample          # busca enquanto você digita
./run information-retrieval/headline-search run measure                  # precisão em k
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Python, ao lado do [pré-processamento de
texto](../machine-learning/README.pt-BR.md) de aprendizado de máquina e dos trabalhos de [processamento de
linguagem natural](../self-study/nlp/README.pt-BR.md). O índice é um pacote que outros trabalhos importam: os
[modelos de recuperação](retrieval-models/README.pt-BR.md) ordenam documentos sobre ele, e a [busca em manchetes
de notícias](headline-search/README.pt-BR.md) aplica os dois a outra coleção, e a [busca
densa](../self-study/nlp/dense-retrieval/README.pt-BR.md) de processamento de linguagem natural compara vetores com eles.

## Conceitos

| Texto | O que explica |
|---|---|
| [Análise de texto e índice invertido](notes/inverted-index.pt-BR.md) | o que o português pede de um tokenizador, acentos, o stemmer RSLP e os seus dois tipos de erro, listas de postagens, frases a partir das posições, os códigos de byte variável e gama com os seus bytes, e a lei de Zipf, com exemplos resolvidos sobre uma gazeta inventada |
| [Modelos de recuperação e como medi-los](notes/ranking-and-measuring.pt-BR.md) | expressões booleanas sobre listas ordenadas, o TF-IDF e o cosseno, o BM25 e o que os parâmetros dele fazem, precisão, revocação, precisão média, nDCG e a curva de precisão e revocação, documentos que ninguém julgou, o teste de aleatorização e a escolha dos parâmetros, com todos os exemplos resolvidos à mão em quatro documentos curtos |
| [Busca em textos curtos](notes/short-texts.pt-BR.md) | o BM25 quando toda palavra aparece uma vez, empates, precisão em $k$ com poucos documentos relevantes, palavras que ainda estão sendo digitadas, e o índice de Jaccard para textos que dizem o mesmo, com exemplos em quatro manchetes |

Os livros e artigos estão nas
[referências de recuperação de informação](../docs/references/information-retrieval.md), e os datasets em
[datasets](../docs/datasets.md).
