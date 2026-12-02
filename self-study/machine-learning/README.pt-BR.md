[English](README.md) · **Português**

# Aprendizado de máquina clássico

Estudos dos modelos clássicos de aprendizado de máquina, escritos do zero com o NumPy e comparados com o
scikit-learn. Cada pasta abaixo é um trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [linear-regression](linear-regression/README.pt-BR.md) | mínimos quadrados pela equação normal (Cholesky e QR da álgebra linear deste repositório), descida do gradiente em lote, em mini-lotes e estocástica com cronogramas da taxa de aprendizado, Ridge em forma fechada e por descida, Lasso pela descida por coordenadas, caminhos de regularização e escala das variáveis; comparado com o scikit-learn em dados inventados e no Airfoil Self-Noise | `python`, com um conjunto de dados baixado por `tools/fetch_dataset.py` |
| [logistic-and-naive-bayes](logistic-and-naive-bayes/README.pt-BR.md) | regressão logística binária e softmax por descida do gradiente, Naive Bayes gaussiano e multinomial, a matriz de confusão, precisão, revocação, F1, curvas ROC, diagramas de confiabilidade com escalonamento de Platt e regressão isotônica; comparado com o scikit-learn | `python` |
| [model-validation](model-validation/README.pt-BR.md) | validação cruzada em k folds e estratificada, a decomposição em viés e variância por simulação e exata, curvas de aprendizado e de validação, o vazamento e a correção por um pipeline, validação cruzada aninhada, intervalos bootstrap, busca em malha e aleatória, e um estudo de caso com uma parte reservada; comparado com o scikit-learn | `python` |
| [trees-and-forests](trees-and-forests/README.pt-BR.md) | os k vizinhos mais próximos com quatro distâncias, árvores de decisão por entropia e Gini com limites, florestas aleatórias com o erro out-of-bag, a importância pela impureza e por permutação, árvores desenhadas como texto, DOT e Mermaid, e as três famílias por validação cruzada aninhada; comparados com o scikit-learn, as árvores corte a corte | `python` |

As ideias estão explicadas em [regressão linear de três maneiras](../notes/linear-regression.pt-BR.md),
[regressão logística e Naive Bayes](../notes/logistic-regression-and-naive-bayes.pt-BR.md),
[validação de modelos e o compromisso entre viés e variância](../notes/model-validation.pt-BR.md) e
[vizinhos, árvores e florestas](../notes/neighbours-trees-and-forests.pt-BR.md),
e as referências estão nas [referências de estudo por conta própria](../../docs/references/self-study.md).

A área de [aprendizado de máquina](../../machine-learning/README.pt-BR.md) na raiz trabalha com coleções
reais de texto, a começar pelo [pré-processamento de uma coleção de notícias sobre COVID-19](../../machine-learning/covid-news-preprocessing/README.pt-BR.md),
e com a [competição Titanic do Kaggle](../../machine-learning/titanic-competition/README.pt-BR.md), que compara
classificadores do scikit-learn por validação cruzada estratificada com cada passo ajustado dentro dos folds,
a prática que [model-validation](model-validation/README.pt-BR.md) constrói do zero.
