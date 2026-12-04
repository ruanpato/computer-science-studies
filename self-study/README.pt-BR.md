[English](README.md) · **Português**

# Estudo por conta própria

Programas pequenos e uma primeira API REST, escritos enquanto eu aprendia: os subconjuntos de uma palavra, os
números de Fibonacci, tropas divididas entre comandantes, um raspador de notícias e uma API em Flask sobre o
PostgreSQL; um estudo de atualização bayesiana, da binomial ao modelo Beta-Binomial, e de testes A/B em cima dele; cadeias de Markov,
PageRank, passeios aleatórios e processos de Poisson, simulados e exatos; Monte Carlo via cadeias de Markov
feito do zero; modelos ocultos de Markov, da verossimilhança ao aprendizado; processamento de sinais de fala
do zero, de um arquivo WAV até os MFCC; dois reconhecedores de fala sem internet comparados pela taxa de
erro de palavras, e vozes comparadas pelo quanto esses reconhecedores as entendem; modelos de linguagem de n-gramas, um etiquetador morfossintático, um
tokenizador em subpalavras e vetores de palavras de texto em português; regressão linear de três maneiras, regressão
logística e Naive Bayes escritos do zero, a
validação desses modelos, vizinhos mais próximos, árvores e florestas, máquinas de vetores de suporte, grupos, componentes principais e
misturas sem rótulos, e classificadores de sentimento feitos com os modelos lineares. Cada pasta abaixo é um
trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [subsets](subsets/README.pt-BR.md) | o conjunto das letras de uma linha e todos os seus subconjuntos, contados em binário, impressos e gravados num arquivo | `c-cpp` |
| [iterative-fibonacci](iterative-fibonacci/README.pt-BR.md) | os $n$ primeiros números de Fibonacci, cada um a soma dos dois anteriores, guardados numa lista | `python` |
| [troop-splitter](troop-splitter/README.pt-BR.md) | as tropas de um jogo de estratégia divididas entre comandantes pela divisão inteira, com o resto indo para o primeiro | `python` |
| [news-scraper](news-scraper/README.pt-BR.md) | as manchetes de dois sites de notícias, tiradas do HTML pela tag e pela classe com o Beautiful Soup; testado em páginas gravadas | `python` |
| [flask-restful-api](flask-restful-api/README.pt-BR.md) | uma API REST em Flask com um recurso, e um ajudante que lista e acrescenta pessoas no PostgreSQL com parâmetros | `python`, com o serviço `postgres` |
| [comandos de voz](algorithms-basics/py_implementations/voice_recognition/README.pt-BR.md) | o plano de uma interface de voz para o divisor de tropas; não tem código | nada a rodar |
| [bayesian-and-stochastic/beta-binomial](bayesian-and-stochastic/beta-binomial/README.pt-BR.md) | uma priori Beta atualizada por dados binomiais, os intervalos de credibilidade dela ao lado dos intervalos de confiança de Wald, Wilson e Clopper-Pearson, a cobertura deles para amostras pequenas e a preditiva a posteriori; comparado com o SciPy | `python` |
| [bayesian-and-stochastic/ab-testing](bayesian-and-stochastic/ab-testing/README.pt-BR.md) | qual de duas variantes tem a maior taxa: a probabilidade de B ser melhor por sorteios, por quadratura e por uma soma exata, a perda esperada de cada escolha, o teste z de duas proporções nas mesmas contagens, e o que olhadas repetidas fazem com os dois, simulado e exato; comparado com o SciPy | `python` |
| [bayesian-and-stochastic/markov-chains](bayesian-and-stochastic/markov-chains/README.pt-BR.md) | cadeias de Markov finitas com a distribuição estacionária por sistema linear, pelo método da potência e por uma execução longa, o PageRank sozinho e somado ao BM25, a ruína do jogador e as cadeias absorventes, as voltas de passeios aleatórios à origem, e processos de Poisson, cada simulação dentro de uma tolerância do seu resultado exato; comparados com o SciPy | `python` |
| [bayesian-and-stochastic/mcmc](bayesian-and-stochastic/mcmc/README.pt-BR.md) | Metropolis-Hastings de passeio aleatório com o passo ajustado, amostragem de Gibbs e Monte Carlo hamiltoniano, com traços, autocorrelação, tamanho efetivo da amostra e R-hat, em posterioris com resposta exata; o balanço detalhado conferido em poucos estados; comparados com o PyMC e o ArviZ, cujos resumos estão guardados | `python` |
| [bayesian-and-stochastic/hidden-markov-models](bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md) | forward e backward com escala e com logaritmos, o Viterbi com a treliça desenhada passo a passo, a decodificação pela posteriori e o Baum-Welch com recomeços, no tempo adivinhado por um gato, num dado viciado e numa máquina de café; comparados com a enumeração de todos os caminhos e com o NLTK | `python` |
| [speech/signal-processing](speech/signal-processing/README.pt-BR.md) | arquivos WAV, a FFT, o espectrograma, a pré-ênfase e os filtros, o banco de filtros mel e os MFCC, com deltas e pitch, cada um escrito com NumPy e comparado com o SciPy e o librosa; sinais sintéticos e gravações de dígitos falados | `python` |
| [speech/recognition](speech/recognition/README.pt-BR.md) | dois reconhecedores de português sem internet, o Vosk e o Whisper, nas mesmas gravações: uma taxa de erro de palavras com o seu alinhamento, a normalização do texto em quatro níveis, intervalos por bootstrap e fatores de tempo real, um comando que transcreve um arquivo WAV, e o que cada um escreve quando ninguém fala; a taxa de erro comparada com o JiWER | `python`, com modelos e gravações buscados por `tools/fetch_dataset.py` |
| [speech/synthesis](speech/synthesis/README.pt-BR.md) | um sintetizador de formantes feito do zero, da escrita do português aos fones por regras e ao som por ressonadores, ao lado de uma voz brasileira do Piper e do modelo português do Coqui TTS, sem internet, com scripts para o pyttsx3 e o gTTS; as mesmas vinte frases, com fatores de tempo real, uma conferência de cada arquivo, a taxa de erro de palavras de três reconhecedores, espectrogramas lado a lado, uma sessão de escuta às cegas e um comando que lê um arquivo de texto em voz alta; as regras comparadas com o eSpeak NG | `python`, com vozes e reconhecedores buscados por `tools/fetch_dataset.py` |
| [nlp/ngram-models](nlp/ngram-models/README.pt-BR.md) | modelos de linguagem de n-gramas de palavras e de letras de um corpus em português, suavizados por Laplace, soma $k$ e Kneser-Ney, a perplexidade deles num texto separado, frases geradas e um prompt da próxima palavra; comparado com o NLTK | `python`, com um corpus baixado por `tools/fetch_dataset.py` |
| [machine-learning/linear-regression](machine-learning/linear-regression/README.pt-BR.md) | mínimos quadrados pela equação normal, descida do gradiente em lote, em mini-lotes e estocástica, Ridge e Lasso pela descida por coordenadas, caminhos de regularização e escala das variáveis; comparado com o scikit-learn | `python`, com um conjunto de dados baixado por `tools/fetch_dataset.py` |
| [nlp/text-classification](nlp/text-classification/README.pt-BR.md) | classificadores de sentimento em features de saco de palavras e TF-IDF de unigramas e bigramas, com o Naive Bayes e a regressão logística do trabalho abaixo; resultados numa parte separada e em validação cruzada contra a linha de base majoritária, os termos que mais pesam, uma análise de erros e um prompt que explica cada decisão; comparado com o scikit-learn | `python`, com um dataset baixado por `tools/fetch_dataset.py` |
| [nlp/pos-tagging](nlp/pos-tagging/README.pt-BR.md) | um etiquetador morfossintático do português como modelo oculto de Markov de uma ou duas etiquetas de contexto, decodificado pelo Viterbi dos [modelos ocultos de Markov](bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md), com sufixos e formas para as palavras desconhecidas, a acurácia nas conhecidas e nas desconhecidas com a matriz de confusão, e um prompt que colore as etiquetas; comparado com a etiqueta mais frequente e com dois etiquetadores do NLTK | `python`, com um corpus baixado pelo `tools/fetch_dataset.py` |
| [nlp/bpe-tokenizer](nlp/bpe-tokenizer/README.pt-BR.md) | um tokenizador por codificação de pares de bytes só com a biblioteca padrão: as fusões aprendidas num corpus em português, qualquer texto em UTF-8 codificado e devolvido exatamente, um arquivo documentado, os tokens por palavra por tamanho do vocabulário e uma visão que colore os tokens; comparado com a biblioteca tokenizers, cujos resultados estão gravados | `python`, com um corpus baixado pelo `tools/fetch_dataset.py` |
| [nlp/word-embeddings](nlp/word-embeddings/README.pt-BR.md) | vetores de palavras aprendidos da Wikipédia em português por skip-gram e CBOW com amostragem negativa, escritos do zero, com os gradientes conferidos por diferenças finitas; um prompt de vizinhas e analogias, a fração de analogias resolvidas ao lado de uma linha de base que ignora a relação, e mapas nas componentes principais de [grupos e misturas](machine-learning/clustering-and-mixtures/README.pt-BR.md); comparados com o gensim, cujas medidas estão guardadas | `python`, com um texto baixado pelo `tools/fetch_dataset.py` |
| [machine-learning/logistic-and-naive-bayes](machine-learning/logistic-and-naive-bayes/README.pt-BR.md) | regressão logística binária e softmax por descida do gradiente, Naive Bayes gaussiano e multinomial, precisão, revocação, F1, curvas ROC e calibração; comparado com o scikit-learn | `python` |
| [machine-learning/model-validation](machine-learning/model-validation/README.pt-BR.md) | validação cruzada em k folds e estratificada, a decomposição em viés e variância por simulação e exata, curvas de aprendizado e de validação, o vazamento e a correção por um pipeline, validação cruzada aninhada, intervalos bootstrap, busca em malha e aleatória, e um estudo de caso com uma parte reservada; comparado com o scikit-learn | `python` |
| [machine-learning/trees-and-forests](machine-learning/trees-and-forests/README.pt-BR.md) | os k vizinhos mais próximos, árvores de decisão por entropia e Gini, e florestas aleatórias com o erro out-of-bag e duas importâncias para cada variável; fronteiras de decisão, árvores desenhadas como texto, DOT e Mermaid, e validação cruzada aninhada; comparados com o scikit-learn, as árvores corte a corte | `python` |
| [machine-learning/support-vector-machines](machine-learning/support-vector-machines/README.pt-BR.md) | a estrada mais larga entre duas classes, por descida de subgradiente na perda hinge e por otimização mínima sequencial do dual, com kernels polinomial e RBF, um gap de dualidade em cada resposta, os vetores de suporte desenhados, e uma página com controles deslizantes para $`C`$ e $`\gamma`$; comparada com o scikit-learn, e o problema que cada classe dele resolve | `python` |
| [machine-learning/clustering-and-mixtures](machine-learning/clustering-and-mixtures/README.pt-BR.md) | o k-means com o k-means++, componentes principais pela covariância e por uma SVD escrita do zero, e misturas de gaussianas por EM; o número de grupos por três critérios, as iterações como filme, e as posterioris do EM ao lado das de um modelo oculto de Markov; comparados com o scikit-learn | `python` |
| [machine-learning/time-series](machine-learning/time-series/README.pt-BR.md) | a carga horária de duas vilas e do Brasil numa hypertable do TimescaleDB, com consultas de janela iguais ao pandas através de lacunas e mudanças de relógio; decomposição e Holt-Winters do zero, um ARIMA e uma regressão em defasagens, a partir de uma origem móvel e ao lado da cópia da semana passada, com a cobertura dos intervalos; comparados com o statsmodels | `python`, com o serviço `postgres` e um dataset baixado por `tools/fetch_dataset.py` |

A [algorithms-basics](algorithms-basics/README.pt-BR.md) é a pasta onde estes programas começaram: guarda as
regras de nomes daquela época.

Da raiz do repositório:

```sh
./run self-study/subsets test                        # compila e confere um trabalho
echo "Ana Banana" | ./run self-study/subsets run     # roda um programa com uma linha de entrada
./run self-study/flask-restful-api test              # sobe o serviço PostgreSQL e confere a API
./run self-study/bayesian-and-stochastic/beta-binomial demo   # passa a atualização bayesiana, cena a cena
./run self-study/bayesian-and-stochastic/ab-testing demo      # duas placas no píer, e alguém que não para de olhar
./run self-study/bayesian-and-stochastic/markov-chains demo   # cadeias, PageRank, ruína, passeios e capivaras
./run self-study/bayesian-and-stochastic/mcmc demo            # três amostradores e como perceber quando falham
./run self-study/bayesian-and-stochastic/hidden-markov-models demo   # verossimilhança, decodificação e aprendizado, cena a cena
./run self-study/speech/signal-processing demo                # de sons sintéticos aos MFCC, cena a cena
./run self-study/speech/recognition demo                      # dois reconhecedores, os erros deles e uma chaleira
./run self-study/speech/synthesis demo                        # um robô, duas vozes neurais e quem as entende
./run self-study/nlp/ngram-models demo                       # conta, suaviza, mede e gera texto
./run self-study/machine-learning/linear-regression demo          # três caminhos para a mesma reta, cena a cena
./run self-study/nlp/text-classification demo                # features, dois classificadores e os seus erros
./run self-study/nlp/pos-tagging demo                        # etiqueta frases sobre patos, cena a cena
./run self-study/nlp/bpe-tokenizer demo                      # papa, pata, pato e as fusões que os juntam
./run self-study/nlp/word-embeddings demo                    # aprende quem é patinho, só pela fofoca
./run self-study/machine-learning/logistic-and-naive-bayes demo   # dois classificadores, cena a cena
./run self-study/machine-learning/model-validation demo           # folds, curvas, vazamentos e um estudo de caso
./run self-study/machine-learning/trees-and-forests demo          # uma cabra, os chapéus dela e três classificadores
./run self-study/machine-learning/support-vector-machines demo    # uma estrada entre gansos e tomates
./run self-study/machine-learning/clustering-and-mixtures demo    # abelhas, meias perdidas e dígitos sem rótulos
./run self-study/machine-learning/time-series demo                # uma cabra, um cabo e quem vence a semana passada
./run --all test                                     # testa todos os trabalhos do repositório
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos. O raspador precisa da rede, que os contêineres do `./run` não têm, então os testes dele leem
páginas gravadas no seu `tests/pages/`.

## Conceitos

| Texto | O que explica |
|---|---|
| [Subconjuntos, sequências e partilhas](notes/subsets-sequences-and-shares.pt-BR.md) | o conjunto das partes contado em binário, a recorrência de Fibonacci por iteração, e a partilha por quociente e resto |
| [HTTP, raspagem e uma API REST](notes/http-scraping-and-rest.pt-BR.md) | requisições, métodos e códigos de estado, achar elementos no HTML, recursos e REST no Flask, e parâmetros em SQL |
| [Atualização bayesiana de uma proporção](notes/bayesian-updating.pt-BR.md) | a regra de Bayes, a priori Beta conjugada da binomial, intervalos de credibilidade e de confiança, a cobertura deles, a preditiva a posteriori e a função beta incompleta |
| [Teste A/B bayesiano](notes/bayesian-ab-testing.pt-BR.md) | duas posterioris e a diferença delas, a probabilidade de uma variante ser melhor por três caminhos, a perda esperada deduzida, o teste z nas mesmas contagens e o que cada número diz, a priori contada como pessoas, e olhadas repetidas: os alarmes falsos das duas abordagens, e o que uma posteriori promete quando a priori está certa |
| [Cadeias de Markov e passeios aleatórios](notes/markov-chains.pt-BR.md) | matrizes e diagramas de transição, a distribuição estacionária com as classes e os períodos, a que distância dela uma simulação pode ficar, o balanço detalhado, o PageRank sozinho e numa busca, as cadeias absorventes e a ruína do jogador, as voltas à origem e o teorema de Pólya, o processo de Poisson e a sua espera, e tolerâncias em erros padrão |
| [Monte Carlo via cadeias de Markov](notes/markov-chain-monte-carlo.pt-BR.md) | sorteios no lugar de integrais, Metropolis-Hastings, amostragem de Gibbs e Monte Carlo hamiltoniano com o porquê de o balanço detalhado fazer cada um funcionar, o tamanho de um passo, e traços, autocorrelação, tamanho efetivo da amostra e R-hat com o que eles não conseguem mostrar |
| [Modelos ocultos de Markov](notes/hidden-markov-models.pt-BR.md) | o modelo e as suas duas hipóteses, forward e backward numa treliça, escala e logaritmos, posterioris, Viterbi, e o Baum-Welch com o argumento da verossimilhança que cresce |
| [Processamento de sinais de fala](notes/speech-signal-processing.pt-BR.md) | arquivos WAV, a DFT e a FFT, janelas e a STFT, pré-ênfase e filtros, a escala mel, MFCC, deltas e pitch por autocorrelação |
| [Reconhecimento de fala e a taxa de erro](notes/speech-recognition.pt-BR.md) | o reconhecimento como busca num modelo acústico, num dicionário e num modelo de linguagem, e como escrita por um codificador e um decodificador, por que o segundo pode escrever o que ninguém disse, a taxa de erro de palavras por alinhamento, a normalização do texto, o bootstrap sobre frases e o fator de tempo real |
| [Síntese de fala](notes/speech-synthesis.pt-BR.md) | de um texto aos fones por regras, com o acento tônico e as junções entre palavras, formantes como uma cascata de ressonadores, o VITS dos símbolos às amostras, e como comparar vozes por um reconhecedor, por pessoas e pela velocidade |
| [Modelos de linguagem de n-gramas](notes/ngram-language-models.pt-BR.md) | a regra da cadeia e a hipótese de Markov, marcadores de frase, contagens e máxima verossimilhança, Laplace e soma $k$, desconto absoluto e Kneser-Ney com contagens de continuação, interpolação e backoff, perplexidade e sorteio |
| [Regressão linear de três maneiras](notes/linear-regression.pt-BR.md) | os mínimos quadrados e as equações normais por Cholesky e QR, o Ridge e o encolhimento, a descida do gradiente com o passo 1/L e o número de condição, a escala das variáveis, mini-lotes, cronogramas da taxa de aprendizado e a média, o Lasso pela descida por coordenadas com o gap de dualidade, e os caminhos de regularização |
| [Regressão logística e Naive Bayes](notes/logistic-regression-and-naive-bayes.pt-BR.md) | a entropia cruzada e o seu gradiente, a softmax, a descida do gradiente e a checagem do gradiente, a regra de decisão do Naive Bayes com suavização, precisão, revocação, F1, a curva ROC e a calibração |
| [Validação de modelos e o compromisso entre viés e variância](notes/model-validation.pt-BR.md) | o erro em dados novos como viés, variância e ruído, a validação cruzada em k folds e a estratificada e o que a dispersão delas diz, como ler curvas de aprendizado e de validação, o vazamento, o otimismo da vencedora de uma busca e a validação cruzada aninhada, e um estudo em ordem |
| [Vizinhos, árvores e florestas](notes/neighbours-trees-and-forests.pt-BR.md) | as distâncias e a escolha do $k$, a entropia, Gini e o ganho de um corte, árvores gulosas e os seus limites, por que funciona a média de árvores correlacionadas, o bagging e o erro out-of-bag, e o que duas importâncias dizem de uma variável |
| [Máquinas de vetores de suporte e kernels](notes/support-vector-machines.pt-BR.md) | a margem e a perda hinge, os subgradientes, o primal e o dual deduzidos, o gap que garante uma resposta, quem são os vetores de suporte, o truque do kernel com os kernels polinomial e RBF, o que $`C`$ e $`\gamma`$ fazem, e a otimização mínima sequencial à mão |
| [Grupos, componentes e misturas](notes/clusters-components-and-mixtures.pt-BR.md) | o k-means e por que ele para, o k-means++, o cotovelo, a silhueta e o BIC, as componentes principais como autovetores e como vetores singulares, os passos E e M deduzidos, por que a verossimilhança nunca cai, e o k-means e os modelos ocultos de Markov como parentes da mistura |
| [Séries temporais](notes/time-series.pt-BR.md) | instantes e relógios, hypertables, `RANGE` e `ROWS`, lacunas preenchidas com o passado, agregados contínuos, tendência, sazonalidade e resto por médias móveis e por retas locais, o Holt-Winters e como o erro dele cresce, o ARIMA como uma regressão amarrada a dois pesos, a origem móvel, o MASE e a cobertura de um intervalo |
| [Classificação de texto](notes/text-classification.pt-BR.md) | tokens e n-gramas, o saco de palavras e o TF-IDF, Naive Bayes e regressão logística em palavras como um peso por termo, marcação de negação, a linha de base majoritária, F1 macro e validação cruzada sem vazamentos |
| [Etiquetagem morfossintática](notes/part-of-speech-tagging.pt-BR.md) | o conjunto de etiquetas e a linha de base, o modelo oculto de Markov de palavras e etiquetas, contagens com uma priori, as palavras desconhecidas pela terminação e pela forma, trigramas como pares de etiquetas, e como medir um etiquetador |
| [Tokenização em subpalavras](notes/subword-tokenization.pt-BR.md) | palavras, caracteres e as unidades entre eles, os bytes do UTF-8, a codificação de pares de bytes com os empates e as duas maneiras de contar, por que nenhuma cadeia é aprendida duas vezes, a codificação na ordem das fusões, os tokens especiais e o tamanho de um vocabulário |
| [Vetores de palavras](notes/word-embeddings.pt-BR.md) | as palavras pela companhia, skip-gram e CBOW, a amostragem negativa com os seus gradientes, a subamostragem e a tabela do alias, os vetores como fatoração da informação mútua, vizinhas, analogias e a linha de base delas, e os vieses do texto |

Os livros, os artigos e os manuais estão nas [referências de estudo por conta própria](../docs/references/self-study.md).
