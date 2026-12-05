[English](README.md) · **Português**

# Processamento de linguagem natural

Estudos de como um programa pode modelar, etiquetar e classificar texto, dar um lugar às suas palavras, continuar a escrevê-lo e responder a partir dele, em corpora em português. Cada pasta abaixo é um
trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [ngram-models](ngram-models/README.pt-BR.md) | modelos de linguagem de n-gramas de palavras e de letras, suavizados por Laplace, soma $k$ e Kneser-Ney (interpolado e com backoff), a perplexidade deles num texto separado, a geração a partir de uma semente e um prompt da próxima palavra; comparado com o NLTK | `python` |
| [text-classification](text-classification/README.pt-BR.md) | classificadores de sentimento em features de saco de palavras e TF-IDF de unigramas e bigramas, com o Naive Bayes multinomial e a regressão logística de [aprendizado de máquina](../machine-learning/README.pt-BR.md); resultados numa parte separada e em validação cruzada contra a linha de base majoritária, os termos que mais pesam, uma análise de erros, treino num site e teste em outro, e um prompt que explica cada decisão; comparado com o scikit-learn | `python` |
| [pos-tagging](pos-tagging/README.pt-BR.md) | um etiquetador morfossintático do português como modelo oculto de Markov de uma ou duas etiquetas de contexto, decodificado pelo Viterbi dos [modelos ocultos de Markov](../bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md), com sufixos e formas para as palavras desconhecidas, a acurácia nas conhecidas e nas desconhecidas com a matriz de confusão, e um prompt que colore as etiquetas; comparado com a etiqueta mais frequente e com dois etiquetadores do NLTK | `python` |
| [bpe-tokenizer](bpe-tokenizer/README.pt-BR.md) | um tokenizador por codificação de pares de bytes só com a biblioteca padrão: as fusões aprendidas num corpus, qualquer texto em UTF-8 codificado e devolvido exatamente, um formato de texto para o vocabulário, os tokens por palavra por tamanho do vocabulário ao lado de bytes, caracteres e palavras, e uma visão que colore os tokens e explica o treino passo a passo; comparado com a biblioteca tokenizers, cujos resultados estão gravados | `python` |
| [word-embeddings](word-embeddings/README.pt-BR.md) | vetores de palavras aprendidos da Wikipédia em português por skip-gram e CBOW com amostragem negativa, escritos do zero, com os gradientes conferidos por diferenças finitas; um prompt de vizinhas e analogias, a fração de analogias resolvidas ao lado de uma linha de base que ignora a relação, e mapas nas componentes principais de [grupos e misturas](../machine-learning/clustering-and-mixtures/README.pt-BR.md); comparados com o gensim, cujas medidas estão guardadas | `python` |
| [transformer](transformer/README.pt-BR.md) | a atenção e um transformer só com decodificador, feitos do zero em NumPy e em PyTorch, treinados em subpalavras do [bpe-tokenizer](bpe-tokenizer/README.pt-BR.md) e em caracteres dos romances de Machado de Assis; texto sorteado com temperatura e top-k, mapas da atenção no terminal, um cache de chaves e valores com o tempo medido, e os bits por caractere ao lado dos n-gramas do [ngram-models](ngram-models/README.pt-BR.md); comparados com a atenção do PyTorch | `python` |
| [sequence-tasks](sequence-tasks/README.pt-BR.md) | o [transformer](transformer/README.pt-BR.md) treinado para copiar, inverter e somar: as respostas certas por comprimento, dos dois lados do último comprimento do treino, com posições aprendidas, senos, sem posições e com uma rede recorrente; os mapas da atenção medidos contra a posição de que cada resposta precisa, e com cada cabeça desligada; uma demo que treina as três e falha quando uma não é aprendida; comparado com um transformer das camadas do PyTorch | `python` |
| [dense-retrieval](dense-retrieval/README.pt-BR.md) | a busca por significado ao lado do BM25 de [recuperação de informação](../../information-retrieval/README.pt-BR.md), na mesma coleção, com as mesmas consultas e medidas: trechos pela média dos vetores de palavras e por um modelo de frases, a busca exata ao lado de uma em grupos, e as duas buscas juntas; um modelo de linguagem publicado sobre a atenção do [transformer](transformer/README.pt-BR.md), que responde a partir dos trechos achados e os mostra, com e sem eles, em perguntas de resposta conhecida; comparado com o transformers e o tokenizers, cujos resultados estão guardados | `python` |

O corpus dos modelos de n-gramas, do etiquetador e do tokenizador, o treebank Bosque do português do Universal
Dependencies, o dataset dos classificadores, o Sentiment Labelled Sentences do repositório UCI, o texto dos vetores
de palavras, uma parte da Wikipédia em português, os romances do transformer, de Machado de Assis, e os dois modelos da busca densa são baixados por um
script e listados em [datasets](../../docs/datasets.md). As ideias estão explicadas em
[modelos de linguagem de n-gramas](../notes/ngram-language-models.pt-BR.md), em
[classificação de texto](../notes/text-classification.pt-BR.md), em
[etiquetagem morfossintática](../notes/part-of-speech-tagging.pt-BR.md), em
[tokenização em subpalavras](../notes/subword-tokenization.pt-BR.md), em
[vetores de palavras](../notes/word-embeddings.pt-BR.md), em
[atenção e transformers](../notes/attention-and-transformers.pt-BR.md), em
[três tarefas pequenas](../notes/three-small-tasks.pt-BR.md) e em
[busca densa e respostas a partir de trechos](../notes/dense-retrieval.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).

O [pré-processamento de uma coleção de notícias sobre COVID-19](../../machine-learning/covid-news-preprocessing/README.pt-BR.md),
na área de [aprendizado de máquina](../../machine-learning/README.pt-BR.md), acrescenta stopwords e
lematização com o WordNet aos tokens destes trabalhos, e os
[tópicos dessa coleção](../../machine-learning/covid-news-topics/README.pt-BR.md) unem os bigramas dela num token só.
