[English](README.md) · **Português**

# Aprendizado de máquina

Aprendizado de máquina em dados reais, dos arquivos brutos ao que um modelo lê e a quão bem ele prevê: uma
coleção de notícias e os seus tópicos, e a lista de passageiros de uma competição do Kaggle. Cada pasta abaixo é um trabalho, com
o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [covid-news-preprocessing](covid-news-preprocessing/README.pt-BR.md) | `newsprep`, um pacote e uma ferramenta de terminal: a coleção de notícias da CBC sobre COVID-19 lida e descrita, a linha malformada e os artigos repetidos descartados, e o título, a descrição e o texto de cada artigo normalizados, tokenizados, passados para minúsculas, limpos de stopwords e lematizados com o morphy do WordNet; o resultado gravado em JSON Lines com um vocabulário e um manifesto, uma amostra conferida à mão, o vocabulário depois de cada passo; o morphy comparado com o do NLTK | `python`, com a coleção e o WordNet baixados por `tools/fetch_dataset.py` |
| [covid-news-topics](covid-news-topics/README.pt-BR.md) | `newstopics`, um pacote e uma ferramenta de terminal: os tópicos da coleção de notícias processada, com bigramas unidos por PMI normalizada, o dicionário e a matriz documento-palavra, a alocação latente de Dirichlet por um amostrador de Gibbs colapsado compilado com numba, o número de tópicos escolhido pela coerência NPMI sobre três sementes, os tópicos em ordem de documentos com rótulos escritos à mão para os dez maiores; outra semente, a LDA variacional e a NMF do scikit-learn ao lado, os tópicos por semana e um mapa interativo num arquivo HTML | `python`, com a coleção processada por `covid-news-preprocessing` |
| [titanic-competition](titanic-competition/README.pt-BR.md) | `titanic`, um pacote e uma ferramenta de terminal para a competição Titanic do Kaggle: as listas de passageiros descritas com a sobrevivência por variável principal e gráficos SVG, atributos do título no nome, da família e da cabine, campos vazios preenchidos dentro dos folds, oito modelos comparados por validação cruzada estratificada repetida com sementes fixas, uma ablação, uma busca aleatória com a sua estimativa aninhada, uma curva de aprendizado, importância por permutação e erros por grupo; o arquivo de envio gravado e conferido contra o formato, um registro dos envios e o notebook para o Kaggle | `python`, com os arquivos da competição baixados do Kaggle pelo `fetch.py` |
| [six-capybaras](six-capybaras/README.pt-BR.md) | os exemplos resolvidos dos textos sobre aprendizado supervisionado e não supervisionado: uma tabela de seis capivaras por uma reta, polinômios, Ridge, o Lasso, regressão logística, Naive Bayes, vizinhos, árvores, boosting, k-means, misturas e componentes principais, e seis cartas por análise semântica latente, NMF e LDA, tudo calculado pelos trabalhos deste repositório e pelo scikit-learn; um mapa dos algoritmos; um teste que calcula cada número dos textos e segue os seus links | `python` |

A partir da raiz do repositório:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet                           # uma vez: a coleção e o WordNet 3.0
./run machine-learning/covid-news-preprocessing test                          # ruff e todos os testes
./run machine-learning/covid-news-preprocessing demo                          # sete cenas, sem entrada
./run machine-learning/covid-news-preprocessing run process                   # a coleção processada, em data/
./run machine-learning/covid-news-preprocessing run text "Ducks weren't wearing masks"
./run machine-learning/covid-news-topics test                                 # ruff e todos os testes
./run machine-learning/covid-news-topics demo                                 # oito cenas, sem entrada
./run machine-learning/covid-news-topics run fit                              # 60 tópicos da coleção processada
./run machine-learning/covid-news-topics run map                              # o mapa interativo, um arquivo HTML
uv run --no-project machine-learning/titanic-competition/fetch.py --zip CAMINHO/titanic.zip   # uma vez, no host
./run machine-learning/titanic-competition test                               # ruff e todos os testes
./run machine-learning/titanic-competition demo                               # sete cenas, sem entrada
./run machine-learning/titanic-competition run compare                        # oito modelos, folds estratificados
./run machine-learning/titanic-competition run predict --model boosting       # o arquivo de envio
./run machine-learning/six-capybaras demo                                     # todos os exemplos dos dois textos, conferidos
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Python, ao lado dos modelos clássicos do
[estudo de aprendizado de máquina](../self-study/machine-learning/README.pt-BR.md) e dos trabalhos de
[processamento de linguagem natural](../self-study/nlp/README.pt-BR.md), cujos tokenizadores e
classificadores leem texto do mesmo jeito. A coleção processada é a entrada da extração de tópicos. A competição Titanic aplica a prática de validação do
[estudo de validação de modelos](../self-study/machine-learning/model-validation/README.pt-BR.md): folds
estratificados, cada passo que aprende ajustado dentro deles, e uma estimativa aninhada para um modelo
ajustado por busca.

## Conceitos

| Texto | O que explica |
|---|---|
| [Aprendizado supervisionado](notes/supervised-learning.pt-BR.md) | um só esqueleto para todos os modelos, uma perda e um freio; regressão, as suas medidas e o sobreajuste; o Ridge e o Lasso como opiniões; as perdas dos classificadores, regressão logística, Naive Bayes, vetores de suporte, vizinhos, árvores, florestas e boosting; métricas, limiares a partir dos custos e classes raras; o caminho dos dados a um modelo validado; qual modelo, e quando; cada um com o link para a sua dedução e o seu código |
| [Aprendizado não supervisionado](notes/unsupervised-learning.pt-BR.md) | grupos, componentes e tópicos como uma tabela escrita como o produto de duas; k-means e grupos suaves, quantos grupos e o índice de Rand ajustado; componentes principais ao lado da regressão; análise semântica latente, NMF e LDA com um passo do seu amostrador de Gibbs, e coerência; qual método, e quando |
| [Pré-processamento de texto](notes/text-preprocessing.pt-BR.md) | tokens e tipos, um tokenizador como lista ordenada de padrões, clíticos e siglas, caixa baixa, listas de stopwords e os seus problemas conhecidos, radicalização contra lematização, o morphy do WordNet com as suas regras de destacamento e listas de exceções, a escolha da classe gramatical por sentidos etiquetados, e o vocabulário depois de cada passo da coleção da CBC |
| [Modelos de tópicos](notes/topic-models.pt-BR.md) | colocações por PMI e PMI normalizada, o saco de palavras e o dicionário, a alocação latente de Dirichlet como história e a amostragem de Gibbs colapsada, tópicos dominantes, coerência NPMI e UMass e como ler a curva delas, fatoração em matrizes não negativas, relevância, rótulos e mapas de tópicos, com exemplos resolvidos |
| [Aprendizado supervisionado numa tabela](notes/supervised-learning-on-a-table.pt-BR.md) | linhas de base, atributos e o preenchimento de campos vazios aprendido no fit, vazamento e pipelines, validação cruzada k-fold estratificada e repetida e o que a sua dispersão diz, os modelos comparados, uma busca aleatória e a validação cruzada aninhada, curvas de aprendizado e importância por permutação, com exemplos resolvidos sobre dezesseis passageiros escritos à mão |

Os livros, artigos e manuais estão nas
[referências de aprendizado de máquina](../docs/references/machine-learning.md), e os datasets em
[datasets](../docs/datasets.md).
