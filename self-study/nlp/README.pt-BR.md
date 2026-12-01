[English](README.md) · **Português**

# Processamento de linguagem natural

Estudos de como um programa pode modelar e classificar texto, em corpora em português. Cada pasta abaixo é um
trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [ngram-models](ngram-models/README.pt-BR.md) | modelos de linguagem de n-gramas de palavras e de letras, suavizados por Laplace, soma $k$ e Kneser-Ney (interpolado e com backoff), a perplexidade deles num texto separado, a geração a partir de uma semente e um prompt da próxima palavra; comparado com o NLTK | `python` |
| [text-classification](text-classification/README.pt-BR.md) | classificadores de sentimento em features de saco de palavras e TF-IDF de unigramas e bigramas, com o Naive Bayes multinomial e a regressão logística de [aprendizado de máquina](../machine-learning/README.pt-BR.md); resultados numa parte separada e em validação cruzada contra a linha de base majoritária, os termos que mais pesam, uma análise de erros, treino num site e teste em outro, e um prompt que explica cada decisão; comparado com o scikit-learn | `python` |

O corpus dos modelos de n-gramas, o treebank Bosque do português do Universal Dependencies, e o dataset dos
classificadores, o Sentiment Labelled Sentences do repositório UCI, são baixados por um script e listados em
[datasets](../../docs/datasets.md). As ideias estão explicadas em
[modelos de linguagem de n-gramas](../notes/ngram-language-models.pt-BR.md) e em
[classificação de texto](../notes/text-classification.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).

O [pré-processamento de uma coleção de notícias sobre COVID-19](../../machine-learning/covid-news-preprocessing/README.pt-BR.md),
na área de [aprendizado de máquina](../../machine-learning/README.pt-BR.md), acrescenta stopwords e
lematização com o WordNet aos tokens destes trabalhos.
