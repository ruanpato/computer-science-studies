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
| [support-vector-machines](support-vector-machines/README.pt-BR.md) | uma máquina linear por descida de subgradiente na perda hinge com um gap de dualidade, o dual com kernels linear, polinomial e RBF por otimização mínima sequencial, a margem e os vetores de suporte desenhados, o que $`C`$ e $`\gamma`$ fazem, uma página com controles deslizantes, e as duas famílias por validação cruzada aninhada; comparadas com o scikit-learn, e o problema que cada classe dele resolve | `python` |
| [clustering-and-mixtures](clustering-and-mixtures/README.pt-BR.md) | o k-means com o começo k-means++, o cotovelo, a silhueta e o BIC, componentes principais pela covariância e por uma SVD de rotações de Jacobi, misturas de gaussianas por EM com a log-verossimilhança, as iterações como filme, e a mistura lida como modelo oculto de Markov; comparados com o scikit-learn | `python` |
| [time-series](time-series/README.pt-BR.md) | uma série horária numa hypertable do TimescaleDB, médias móveis, intervalos de tempo, preenchimento de lacunas e um agregado contínuo iguais ao pandas; a decomposição clássica, o STL, o MSTL e o Holt-Winters do zero, um ARIMA sazonal, e uma regressão em defasagens com os mínimos quadrados de linear-regression; um backtest com origem móvel contra duas previsões ingênuas, e a cobertura dos intervalos; comparados com o statsmodels | `python`, com o serviço `postgres` e um dataset baixado por `tools/fetch_dataset.py` |

As ideias estão explicadas em [regressão linear de três maneiras](../notes/linear-regression.pt-BR.md),
[regressão logística e Naive Bayes](../notes/logistic-regression-and-naive-bayes.pt-BR.md),
[validação de modelos e o compromisso entre viés e variância](../notes/model-validation.pt-BR.md),
[vizinhos, árvores e florestas](../notes/neighbours-trees-and-forests.pt-BR.md),
[máquinas de vetores de suporte e kernels](../notes/support-vector-machines.pt-BR.md),
[grupos, componentes e misturas](../notes/clusters-components-and-mixtures.pt-BR.md) e
[séries temporais](../notes/time-series.pt-BR.md),
e as referências estão nas [referências de estudo por conta própria](../../docs/references/self-study.md).

[Aprendizado supervisionado](../../machine-learning/notes/supervised-learning.pt-BR.md) e
[Aprendizado não supervisionado](../../machine-learning/notes/unsupervised-learning.pt-BR.md) põem todos estes modelos lado
a lado numa tabela de seis amostras, e dizem quando usar cada um.

A área de [aprendizado de máquina](../../machine-learning/README.pt-BR.md) na raiz trabalha com coleções
reais de texto, a começar pelo [pré-processamento de uma coleção de notícias sobre COVID-19](../../machine-learning/covid-news-preprocessing/README.pt-BR.md),
e com a [competição Titanic do Kaggle](../../machine-learning/titanic-competition/README.pt-BR.md), que compara
classificadores do scikit-learn por validação cruzada estratificada com cada passo ajustado dentro dos folds,
a prática que [model-validation](model-validation/README.pt-BR.md) constrói do zero.
