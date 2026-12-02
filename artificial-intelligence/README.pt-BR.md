[English](README.md) · **Português**

# Inteligência artificial

Redes neurais construídas com operações de matrizes, um passo de cada vez: um neurônio, a descida do
gradiente, um perceptron multicamadas, a retropropagação e a conferência do gradiente, cada passo um comando
que imprime as suas fórmulas ao lado dos seus números. Redes bayesianas, com respostas exatas por enumeração e
por eliminação de variáveis e respostas aproximadas por amostragem. Cada pasta abaixo é um trabalho, com o seu README e os
seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [neural-networks](neural-networks/README.pt-BR.md) | o pacote `neuralnet` em Python e NumPy: um neurônio sigmoide e a descida do gradiente, o cálculo direto de uma rede 4-3-2, a retropropagação para uma amostra e para um lote, a conferência de cada gradiente por diferenças centrais, o treino com dados inventados, a fronteira de decisão ao longo do treino, experimentos com taxa de aprendizado e momento, uma comparação peso por peso com o scikit-learn e uma rede para os dígitos 8x8 | `python` |
| [bayesian-networks](bayesian-networks/README.pt-BR.md) | o pacote `bayesnet` em Python e NumPy: redes lidas de arquivos de texto, inferência por enumeração e por eliminação de variáveis com escolha da ordem, amostragem por rejeição, ponderação por verossimilhança e amostragem de Gibbs com os seus erros contra os exatos, d-separação, e um prompt em que cada observação atualiza todas as crenças, num alarme contra ladrões, no gato do escritório, numa impressora e numa lâmpada | `python` |

Na raiz do repositório:

```sh
./run artificial-intelligence/neural-networks test          # ruff, os testes de unidade e as execuções de ponta a ponta
./run artificial-intelligence/neural-networks demo          # todos os passos, sem entrada
./run artificial-intelligence/neural-networks run train     # treina a rede 4-3-2 e imprime a curva da perda
./run artificial-intelligence/bayesian-networks test        # ruff e os 71 testes
./run artificial-intelligence/bayesian-networks demo        # nove cenas, cada uma conferida
./run artificial-intelligence/bayesian-networks run query   # há um ladrão? cinco métodos respondem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho traz os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Redes neurais](notes/neural-networks.pt-BR.md) | o neurônio e a sigmoide, a entropia cruzada e a descida do gradiente, o perceptron multicamadas e o seu cálculo direto com matrizes, a retropropagação para uma amostra e para um lote, a conferência do gradiente por diferenças centrais, e o momento, com um exemplo resolvido de cada um a partir das saídas do trabalho |
| [Redes bayesianas](notes/bayesian-networks.pt-BR.md) | a distribuição conjunta em pedaços, a independência condicional e a d-separação, a enumeração, a eliminação de variáveis e a sua ordem, a amostragem por rejeição, a ponderação por verossimilhança, a amostragem de Gibbs e onde ela fica presa, resolvidas à mão no alarme contra ladrões |

Os livros e artigos estão nas [referências de inteligência artificial](../docs/references/artificial-intelligence.md).
