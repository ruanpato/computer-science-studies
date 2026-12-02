[English](README.md) · **Português**

# Recuperação de informação

Como um buscador encontra documentos: a análise do texto, o índice e o que se responde a partir dele. Os
textos são em português. Cada pasta abaixo é um trabalho próprio, com o seu README, o seu `work.toml` e os
seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [inverted-index](inverted-index/README.pt-BR.md) | `ptindex`, um pacote e uma ferramenta de terminal sem dependências: tokens e normalização para o português, com os pronomes ligados aos verbos; stopwords; o stemmer RSLP lido de um arquivo de regras, com o rastro das regras; um índice invertido posicional com os códigos de byte variável e gama de Elias, salvo em um formato documentado; busca de palavras e frases com os acentos da consulta restaurados; estatísticas e um gráfico de Zipf; o stemmer comparado com o NLTK e o índice com uma varredura linear | `python`, com a coleção, as regras e as stopwords baixadas por `tools/fetch_dataset.py` |

A partir da raiz do repositório:

```sh
uv run tools/fetch_dataset.py juristcu-documents rslp-portuguese portuguese-stopwords   # uma vez
./run information-retrieval/inverted-index test                          # ruff e todos os testes
./run information-retrieval/inverted-index demo                          # sete cenas, sem entrada
./run information-retrieval/inverted-index run build                     # indexa a coleção, em data/
./run information-retrieval/inverted-index run lookup "restos a pagar"   # uma frase
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Python, ao lado do
[pré-processamento de texto](../machine-learning/README.pt-BR.md) de aprendizado de máquina e dos trabalhos de
[processamento de linguagem natural](../self-study/nlp/README.pt-BR.md). O índice é um pacote que outros
trabalhos importam: os
[modelos de recuperação e métricas de eficácia](https://github.com/ruanpato/computer-science-studies/issues/106)
ordenam documentos sobre ele, e a
[busca em manchetes de notícias](https://github.com/ruanpato/computer-science-studies/issues/150) o aplica a
outra coleção.

## Conceitos

| Texto | O que explica |
|---|---|
| [Análise de texto e índice invertido](notes/inverted-index.pt-BR.md) | o que o português pede de um tokenizador, acentos, o stemmer RSLP e os seus dois tipos de erro, listas de postagens, frases a partir das posições, os códigos de byte variável e gama com os seus bytes, e a lei de Zipf, com exemplos resolvidos sobre uma gazeta inventada |

Os livros e artigos estão nas
[referências de recuperação de informação](../docs/references/information-retrieval.md), e os datasets em
[datasets](../docs/datasets.md).
