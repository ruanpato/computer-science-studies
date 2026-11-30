[English](README.md) · **Português**

# Processamento de linguagem natural

Estudos de como um programa pode modelar e classificar texto, em corpora em português. Cada pasta abaixo é um
trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [ngram-models](ngram-models/README.pt-BR.md) | modelos de linguagem de n-gramas de palavras e de letras, suavizados por Laplace, soma $k$ e Kneser-Ney (interpolado e com backoff), a perplexidade deles num texto separado, a geração a partir de uma semente e um prompt da próxima palavra; comparado com o NLTK | `python` |

O corpus, o treebank Bosque do português do Universal Dependencies, é baixado por um script e listado em
[datasets](../../docs/datasets.md). As ideias estão explicadas em
[modelos de linguagem de n-gramas](../notes/ngram-language-models.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
