[English](README.md) · **Português**

# Aprendizado de máquina

Aprendizado de máquina em coleções reais de texto, dos arquivos brutos ao que um modelo lê. Cada pasta abaixo
é um trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [covid-news-preprocessing](covid-news-preprocessing/README.pt-BR.md) | `newsprep`, um pacote e uma ferramenta de terminal: a coleção de notícias da CBC sobre COVID-19 lida e descrita, a linha malformada e os artigos repetidos descartados, e o título, a descrição e o texto de cada artigo normalizados, tokenizados, passados para minúsculas, limpos de stopwords e lematizados com o morphy do WordNet; o resultado gravado em JSON Lines com um vocabulário e um manifesto, uma amostra conferida à mão, o vocabulário depois de cada passo; o morphy comparado com o do NLTK | `python`, com a coleção e o WordNet baixados por `tools/fetch_dataset.py` |

A partir da raiz do repositório:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet                           # uma vez: a coleção e o WordNet 3.0
./run machine-learning/covid-news-preprocessing test                          # ruff e todos os testes
./run machine-learning/covid-news-preprocessing demo                          # sete cenas, sem entrada
./run machine-learning/covid-news-preprocessing run process                   # a coleção processada, em data/
./run machine-learning/covid-news-preprocessing run text "Ducks weren't wearing masks"
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Python, ao lado dos modelos clássicos do
[estudo de aprendizado de máquina](../self-study/machine-learning/README.pt-BR.md) e dos trabalhos de
[processamento de linguagem natural](../self-study/nlp/README.pt-BR.md), cujos tokenizadores e
classificadores leem texto do mesmo jeito. A coleção processada é a entrada da extração de tópicos que vem
depois.

## Conceitos

| Texto | O que explica |
|---|---|
| [Pré-processamento de texto](notes/text-preprocessing.pt-BR.md) | tokens e tipos, um tokenizador como lista ordenada de padrões, clíticos e siglas, caixa baixa, listas de stopwords e os seus problemas conhecidos, radicalização contra lematização, o morphy do WordNet com as suas regras de destacamento e listas de exceções, a escolha da classe gramatical por sentidos etiquetados, e o vocabulário depois de cada passo da coleção da CBC |

Os livros, artigos e manuais estão nas
[referências de aprendizado de máquina](../docs/references/machine-learning.md), e os datasets em
[datasets](../docs/datasets.md).
