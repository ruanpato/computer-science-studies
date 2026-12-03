[English](README.md) · **Português**

# Inteligência artificial

Redes neurais construídas com operações de matrizes, um passo de cada vez: um neurônio, a descida do
gradiente, um perceptron multicamadas, a retropropagação e a conferência do gradiente, cada passo um comando
que imprime as suas fórmulas ao lado dos seus números. Redes bayesianas, com respostas exatas por enumeração e
por eliminação de variáveis e respostas aproximadas por amostragem. Busca e jogos com os dois jogos deste
repositório: o A* com heurísticas admissíveis no tabuleiro do campo minado, e o minimax com poda alfa-beta no
dominó. Um shell de sistema especialista com regras em texto simples, encadeamento para frente e para trás, e
explicações do seu raciocínio. Um controlador fuzzy com inferência de Mamdani, em que cada passo pode ser seguido e
o último também é calculado de forma exata. Um planejador STRIPS que encontra as ações até um objetivo a partir de
uma descrição do que cada uma faz. Cada pasta abaixo é um trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [neural-networks](neural-networks/README.pt-BR.md) | o pacote `neuralnet` em Python e NumPy: um neurônio sigmoide e a descida do gradiente, o cálculo direto de uma rede 4-3-2, a retropropagação para uma amostra e para um lote, a conferência de cada gradiente por diferenças centrais, o treino com dados inventados, a fronteira de decisão ao longo do treino, experimentos com taxa de aprendizado e momento, uma comparação peso por peso com o scikit-learn e uma rede para os dígitos 8x8 | `python` |
| [bayesian-networks](bayesian-networks/README.pt-BR.md) | o pacote `bayesnet` em Python e NumPy: redes lidas de arquivos de texto, inferência por enumeração e por eliminação de variáveis com escolha da ordem, amostragem por rejeição, ponderação por verossimilhança e amostragem de Gibbs com os seus erros contra os exatos, d-separação, e um prompt em que cada observação atualiza todas as crenças, num alarme contra ladrões, no gato do escritório, numa impressora e numa lâmpada | `python` |
| [search-and-games](search-and-games/README.pt-BR.md) | o pacote `searchgames` em Python: busca em largura, busca de custo uniforme e A* com seis heurísticas para um sapador que desarma o tabuleiro do campo minado, cada heurística comparada com o custo exato de todos os estados; minimax, alfa-beta com ordenação das jogadas e aprofundamento iterativo para o dominó; um jogador que não vê as peças escondidas, o jogador do jogo em C, um torneio e uma partida para jogar no terminal | `python` |
| [expert-system](expert-system/README.pt-BR.md) | o pacote `expert` em Python: um formato de texto para fatos e regras se-então, com todos os erros apontados pela linha; encadeamento para frente; encadeamento para trás que pergunta os fatos desconhecidos e resiste a regras em círculo; respostas a how, why e why not; uma conferência de regras que nunca disparam, desenhos do raciocínio, e três bases de conhecimento inventadas com os seus casos | `python` |
| [fuzzy-controller](fuzzy-controller/README.pt-BR.md) | o pacote `fuzzy` em Python e NumPy: controladores em texto simples, com conjuntos triangulares e trapezoidais e regras se-então; inferência de Mamdani mostrada passo a passo, cinco métodos de defuzzificação e um centroide exato para medir o erro da amostragem; uma busca por leituras sem regra, uma medição de onde a saída contraria as regras, gráficos dos conjuntos e da superfície de controle, e o ventilador de uma barraca de brigadeiro simulado por uma tarde | `python` |
| [strips-planner](strips-planner/README.pt-BR.md) | o pacote `strips` em Python: um formato de texto para o que pode ser verdadeiro e o que pode ser feito, com todos os erros apontados pela linha; instanciação; busca em largura e A* com quatro estimativas, sobre a busca do trabalho search-and-games, com os estados que cada uma expande e as estimativas medidas contra a distância verdadeira de todos os estados; um validador de planos escrito à parte; o mundo dos blocos desenhado e animado, a anomalia de Sussman, entregas feitas por uma kombi e uma cabra, e uma bandeja que a contagem de objetivos não vê | `python` |

Na raiz do repositório:

```sh
./run artificial-intelligence/neural-networks test          # ruff, os testes de unidade e as execuções de ponta a ponta
./run artificial-intelligence/neural-networks demo          # todos os passos, sem entrada
./run artificial-intelligence/neural-networks run train     # treina a rede 4-3-2 e imprime a curva da perda
./run artificial-intelligence/bayesian-networks test        # ruff e os 71 testes
./run artificial-intelligence/bayesian-networks demo        # nove cenas, cada uma conferida
./run artificial-intelligence/bayesian-networks run query   # há um ladrão? cinco métodos respondem
./run artificial-intelligence/search-and-games run solve    # desarma um campo minado com o A*
./run artificial-intelligence/search-and-games run play     # joga dominó contra o computador
./run artificial-intelligence/expert-system run consult knowledge/pamonha-car.rules   # descobre por que um carro está mudo
./run artificial-intelligence/fuzzy-controller run simulate controllers/brigadeiro-stall.fuzzy   # uma tarde de um ventilador fuzzy
./run artificial-intelligence/strips-planner run animate worlds/blocks/fridge.problem   # tira o bolo de baixo das marmitas
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho traz os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Redes neurais](notes/neural-networks.pt-BR.md) | o neurônio e a sigmoide, a entropia cruzada e a descida do gradiente, o perceptron multicamadas e o seu cálculo direto com matrizes, a retropropagação para uma amostra e para um lote, a conferência do gradiente por diferenças centrais, e o momento, com um exemplo resolvido de cada um a partir das saídas do trabalho |
| [Redes bayesianas](notes/bayesian-networks.pt-BR.md) | a distribuição conjunta em pedaços, a independência condicional e a d-separação, a enumeração, a eliminação de variáveis e a sua ordem, a amostragem por rejeição, a ponderação por verossimilhança, a amostragem de Gibbs e onde ela fica presa, resolvidas à mão no alarme contra ladrões |
| [Busca heurística](notes/heuristic-search.pt-BR.md) | espaços de estados, busca em largura e de custo uniforme, o A* e por que uma heurística admissível dá um caminho mais barato, heurísticas a partir de problemas relaxados com a demonstração de cada uma das do campo minado, e o A* ponderado |
| [Jogos](notes/game-playing.pt-BR.md) | o minimax, funções de estimativa e limites de profundidade, o alfa-beta com uma árvore resolvida à mão, a ordenação das jogadas e o aprofundamento iterativo, e o que fazer com peças escondidas |
| [Sistemas baseados em regras](notes/rule-based-systems.pt-BR.md) | o conhecimento separado do programa, fatos, regras, redes semânticas e frames, encadeamento para frente e para trás com um caso seguido pelos dois, regras em círculo, how e why, como escolher a estratégia, e o caminho daqui ao Prolog |
| [Controle fuzzy](notes/fuzzy-control.pt-BR.md) | conjuntos com graus e as suas operações, variáveis linguísticas, a inferência de Mamdani resolvida à mão, jeitos de defuzzificar, a integral e o erro de amostrá-la, por que regras que concordam podem dar uma saída que não, e o controlador em laço |
| [Planejamento](notes/planning.pt-BR.md) | tipos de agente, o STRIPS e o problema do quadro, a instanciação, quantos estados o mundo dos blocos tem e quão difícil ele é, quando contar objetivos dá um plano dos mais curtos, estimativas do problema sem o que se apaga feitas à mão, objetivos que se desfazem, e por que conferir um plano à parte |

Os livros e artigos estão nas [referências de inteligência artificial](../docs/references/artificial-intelligence.md).
