[English](README.md) · **Português**

# Estatística bayesiana e processos estocásticos

Estudos de inferência bayesiana e de processos aleatórios. Cada pasta abaixo é um trabalho, com o seu README,
o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [beta-binomial](beta-binomial/README.pt-BR.md) | uma priori Beta atualizada por dados binomiais, os intervalos de credibilidade dela ao lado dos intervalos de confiança de Wald, Wilson e Clopper-Pearson, a cobertura deles para amostras pequenas, e a preditiva a posteriori | `python` |
| [ab-testing](ab-testing/README.pt-BR.md) | duas posterioris Beta comparadas: a probabilidade de uma variante ser melhor por sorteios, por quadratura e por uma soma exata, a perda esperada de cada escolha, o teste z de duas proporções nas mesmas contagens, o efeito da priori, e olhadas repetidas com os alarmes falsos das duas abordagens e a calibração da posteriori; comparadas com o SciPy | `python` |
| [markov-chains](markov-chains/README.pt-BR.md) | cadeias de Markov finitas com a distribuição estacionária por sistema linear, pelo método da potência e por uma execução longa, o PageRank sozinho e somado ao BM25, a ruína do jogador e as cadeias absorventes, as voltas de passeios aleatórios à origem, e processos de Poisson, cada simulação dentro de uma tolerância do seu resultado exato; comparados com o SciPy | `python` |
| [mcmc](mcmc/README.pt-BR.md) | Metropolis-Hastings de passeio aleatório com o passo ajustado, amostragem de Gibbs e Monte Carlo hamiltoniano, com traços, autocorrelação, tamanho efetivo da amostra e R-hat, em posterioris com resposta exata; o balanço detalhado conferido em poucos estados; comparados com o PyMC e o ArviZ, cujos resumos estão guardados | `python` |
| [hidden-markov-models](hidden-markov-models/README.pt-BR.md) | forward e backward com escala e com logaritmos, o Viterbi com a treliça desenhada passo a passo, a decodificação pela posteriori e o Baum-Welch com recomeços, no tempo adivinhado por um gato, num dado viciado e numa máquina de café; comparados com a enumeração de todos os caminhos e com o NLTK | `python` |

As ideias estão explicadas em [atualização bayesiana de uma proporção](../notes/bayesian-updating.pt-BR.md), em
[teste A/B bayesiano](../notes/bayesian-ab-testing.pt-BR.md), em
[cadeias de Markov e passeios aleatórios](../notes/markov-chains.pt-BR.md), em
[Monte Carlo via cadeias de Markov](../notes/markov-chain-monte-carlo.pt-BR.md) e em
[modelos ocultos de Markov](../notes/hidden-markov-models.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
