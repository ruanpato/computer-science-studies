[English](game-playing.md) · **Português**

# Jogos: minimax e alfa-beta

Em um jogo contra alguém, um plano não é um caminho: o outro jogador escolhe um passo a cada dois. O minimax
supõe que ele escolhe bem e acha a jogada cujo pior resultado é o melhor. A poda alfa-beta acha a mesma jogada
sem olhar todas as respostas, e uma função de estimativa permite parar a busca antes do fim.

**Antes de ler:** recursão, árvores e a [busca heurística](heuristic-search.pt-BR.md), pela contagem de estados
expandidos.
**Neste repositório:** [search-and-games](../search-and-games/README.pt-BR.md), que joga o dominó de
[domino-game](../../algorithms-and-data-structures/data-structures/domino-game/README.pt-BR.md).

## Minimax

Considere um jogo de dois jogadores em que o que um ganha o outro perde. Chame de Max o jogador que está
escolhendo e de Min o outro. Todo jogo terminado tem um valor para Max: aqui, 100 para a vitória, 0 para o empate e
−100 para a derrota. O valor de qualquer outra posição é o que Max consegue quando os dois jogam o melhor possível
a partir dali:

$$
V(s) =
\begin{cases}
\text{resultado}(s) & \text{se o jogo acabou} \\
\max_{a} V(s \cdot a) & \text{se é a vez de Max} \\
\min_{a} V(s \cdot a) & \text{se é a vez de Min}
\end{cases}
$$

em que $s \cdot a$ é a posição depois da jogada $a$.

### Como funciona

```text
valor(s, profundidade):
    se s acabou: devolve o resultado para Max
    se profundidade = 0: devolve estimativa(s)
    se é a vez de Max: devolve o maior valor(s . a, profundidade - 1) entre as jogadas a
    senão:             devolve o menor valor(s . a, profundidade - 1) entre as jogadas a
```

De quem é a vez vem da posição, não da profundidade. No dominó um jogador que compra uma peça joga de novo, então
dois níveis seguidos podem ser do mesmo jogador.

### Exemplo resolvido

Dominó sem monte. As pontas da linha são 0 e 6. Max tem 0-2 e 5-6, e Min tem 0-4 e 1-5.

```mermaid
flowchart TD
    S["Max joga, pontas 0 e 6<br/><b>100</b>"] -->|0-2| A["Min joga, pontas 2 e 6<br/><b>100</b>"]
    S -->|5-6| B["Min joga, pontas 0 e 5<br/><b>-100</b>"]
    A -->|passa| A1["Max joga, pontas 2 e 6<br/><b>100</b>"]
    A1 -->|5-6| A2["Max ficou sem peças<br/>100"]
    B -->|0-4| B1["Max joga, pontas 4 e 5<br/><b>-100</b>"]
    B -->|1-5| B2["Max joga, pontas 0 e 1<br/><b>100</b>"]
    B1 -->|passa| B3["Min joga, pontas 4 e 5<br/><b>-100</b>"]
    B3 -->|1-5| B4["Min ficou sem peças<br/>-100"]
    B2 -->|0-2| B5["Max ficou sem peças<br/>100"]
```

Jogar 5-6 ganha se Min responde 1-5 e perde se Min responde 0-4. Min escolhe a segunda resposta, então o valor da
jogada é −100. Jogar 0-2 deixa pontas em que Min não encaixa nada, e Max ganha. O valor da posição é
$\max(100, -100) = 100$, e a jogada é 0-2.

### Custo

Com $b$ jogadas por posição e $m$ jogadas até o fim, o minimax visita $O(b^m)$ posições e guarda só a linha de jogo
atual: $O(m)$ posições na memória. A árvore inteira do jogo da velha, sem usar simetria, tem 549.946 posições, que um
teste do trabalho conta.

### No código

`minimax`, em `searchgames/adversarial.py`, serve para qualquer jogo com `turn`, `moves`, `play`, `is_over` e `result`.
`searchgames/domino.py` é um desses jogos; os testes acrescentam mais dois, uma árvore escrita como tuplas aninhadas
e o jogo da velha.

## Funções de estimativa

Um jogo inteiro em geral é longo demais, então a busca para em um limite de profundidade e dá um palpite. Uma
**função de estimativa** dá um número a uma posição não terminada: maior quando ela parece melhor para Max. Ela tem de
ser barata, porque roda na maioria das folhas, e os seus palpites têm de ficar estritamente entre a derrota e a
vitória, para que uma vitória certa seja preferida a uma posição promissora.

No dominó, em que ganha a menor mão, com $m$ e $t$ as mãos de Max e de Min:

| Nome | Valor para Max |
|---|---|
| `pieces` | $\lvert t\rvert - \lvert m\rvert$ |
| `pips` | (pintas em $t$ − pintas em $m$) / 10 |
| `mobility` | `pieces` + (peças de $m$ que cabem nas pontas − peças de $t$ que cabem) / 2 |
| `zero` | 0 |

O valor de uma busca com limite de profundidade é tão bom quanto esses palpites. Um torneio é um jeito de
compará-los; o README do trabalho tem um.

## Poda alfa-beta

O minimax calcula valores que não podem importar. No exemplo acima, depois que se sabe que o valor de 0-2 é 100, e
que Min tem para 5-6 uma resposta que dá −100, a segunda resposta é irrelevante: qualquer que seja o valor dela, Min
já consegue segurar 5-6 em −100 ou menos, e Max não vai jogá-la.

A poda alfa-beta leva dois números árvore abaixo:

- $\alpha$: o valor que Max já tem garantido, pelas escolhas acima;
- $\beta$: o valor que Min já tem garantido, no mesmo sentido.

Quando $\alpha \ge \beta$ em uma posição, o jogo não vai chegar lá, e as jogadas que faltam nela são puladas.

### Como funciona

```text
valor(s, profundidade, alfa, beta):
    se s acabou: devolve o resultado para Max
    se profundidade = 0: devolve estimativa(s)
    se é a vez de Max:
        melhor <- -infinito
        para cada jogada a:
            melhor <- max(melhor, valor(s . a, profundidade - 1, alfa, beta))
            alfa   <- max(alfa, melhor)
            se alfa >= beta: para             # Min tem algo melhor acima
        devolve melhor
    senão:
        melhor <- +infinito
        para cada jogada a:
            melhor <- min(melhor, valor(s . a, profundidade - 1, alfa, beta))
            beta   <- min(beta, melhor)
            se alfa >= beta: para             # Max tem algo melhor acima
        devolve melhor
```

A chamada na raiz tem $\alpha = -\infty$ e $\beta = +\infty$, e o seu valor é exatamente o do minimax. Dentro da árvore o
número devolvido só é o valor exato quando fica entre o $\alpha$ e o $\beta$ da chamada. Quando não fica, ele é um
limite que basta para descartar a posição.

### Exemplo resolvido

Max escolhe um de três ramos e depois Min escolhe uma folha; as folhas são visitadas da esquerda para a direita.

```mermaid
flowchart TD
    R["Max<br/><b>4</b>"] --> A["Min: <b>4</b>"]
    R --> B["Min: no máximo 2"]
    R --> C["Min: no máximo 1"]
    A --> a1["4"]
    A --> a2["7"]
    A --> a3["9"]
    B --> b1["2"]
    B -.-> b2["8 pulada"]
    B -.-> b3["6 pulada"]
    C --> c1["5"]
    C --> c2["1"]
    C -.-> c3["3 pulada"]
```

| Folha | O que se sabe depois dela |
|---|---|
| 4, 7, 9 | o primeiro ramo tem valor 4, então $\alpha = 4$ |
| 2 | o segundo ramo tem valor no máximo 2: $\beta = 2 \le \alpha$, então 8 e 6 são puladas |
| 5 | o terceiro ramo tem valor no máximo 5, que ainda poderia superar 4 |
| 1 | agora no máximo 1: 3 é pulada |

Seis das nove folhas são visitadas. Se o 1 viesse antes do 5, seriam só cinco: a ordem das jogadas decide quanto é
podado.

### Custo

Com a melhor jogada sempre em primeiro lugar, a poda alfa-beta visita cerca de $`2\,b^{m/2}`$ folhas em vez de $b^m$ (Knuth
e Moore dão o número exato), então o mesmo trabalho alcança cerca do dobro da profundidade. Com a pior ordem ela não
pula nada. Daí os dois acréscimos de costume:

- **Ordenação das jogadas.** Tentar primeiro as promissoras. No dominó, as peças que deixam ao outro jogador menos
  respostas.
- **Aprofundamento iterativo.** Buscar até a profundidade 1, depois 2, depois 3, e assim por diante, tentando primeiro,
  em cada passada, a melhor linha da anterior. As primeiras passadas são pequenas perto da última quando a árvore
  ramifica muito, e há sempre uma jogada pronta se o tempo acabar.

Em 100 posições de dominó, média das posições expandidas (`python -m searchgames think --depth 10 --deals 50`):

| Profundidade | Minimax | Alfa-beta | Com ordenação | Aprofundamento iterativo |
|---|---|---|---|---|
| 4 | 50,1 | 31,1 | 22,5 | 40,5 |
| 6 | 284,6 | 106,6 | 55,6 | 129,6 |
| 8 | 1180,6 | 287,1 | 118,9 | 315,8 |
| 10 | 3508,8 | 605,5 | 197,8 | 638,0 |

No dominó a maioria das posições tem uma ou duas jogadas, então as passadas do aprofundamento iterativo custam mais do
que a ordem melhor economiza. O que ele traz aqui é a parada antecipada: quando uma passada chega ao fim de todas as
linhas de que precisa, o jogo está resolvido e as seguintes não são feitas.

## Peças escondidas

O minimax precisa conhecer a posição, e em uma mesa de dominó ninguém a conhece. Há três saídas honestas:

1. **Jogar com as peças abertas.** O valor passa a ser o de outro jogo, em que os dois jogadores veem as duas mãos e o
   monte. O jogador `open` faz isso. Ele não é um adversário justo.
2. **Olhar só o que se sabe**, como faz o jogador do computador do jogo em C: ele olha a mesa e a própria mão, e deixa
   nas pontas os números que menos aparecem nas peças que não vê.
3. **Imaginar o resto.** Sortear muitas posições inteiras que combinam com o que se sabe, buscar em cada uma com
   alfa-beta e jogar a jogada com o melhor total. O jogador `fair` faz isso. Ele sabe quantas peças a outra mão tem e
   lembra que um jogador que comprou ou passou não tinha nenhum dos dois números das pontas.

A terceira tem um defeito conhecido. Em cada posição imaginada a busca joga como se todas as peças estivessem à vista,
então ela acredita que pode escolher jogadas diferentes em situações que não vai conseguir distinguir. Frank e Basin
estudam isso, que chamam de fusão de estratégias, no carteado do bridge. Ela também nunca dá valor a esconder o que
tem.

## Erros comuns

- **Alternar Max e Min pela profundidade** em um jogo em que um jogador pode jogar duas vezes seguidas.
- **Ler um valor podado como exato.** Abaixo da raiz um valor pode ser um limite. Guarde a melhor jogada a partir da
  raiz e compare as jogadas dela com uma desigualdade estrita.
- **Uma estimativa tão grande quanto uma vitória.** A busca pode então preferir uma posição que parece boa a um jogo
  ganho.
- **Estimar do lado errado.** O número tem de ser do mesmo jogador em todas as folhas. Um teste de que a estimativa para
  um jogador é a do outro com o sinal trocado pega esse erro.
- **Acreditar que uma busca mais funda é sempre melhor.** Com uma estimativa ruim, pode não ser.

## Confira o que aprendeu

1. Na árvore do alfa-beta, ponha as folhas de cada ramo na ordem que mais poda. Quantas são visitadas?
2. Por que a poda alfa-beta dá o mesmo valor com qualquer ordem das jogadas, mas nem sempre a mesma jogada?
3. Acrescente 2-6 à mão de Max no exemplo do dominó. Quais das jogadas ganham?
4. Rode `python -m searchgames match open fair --seed 3`. Que números o outro jogador podia ter certeza de que a Dona
   Zuleide não tinha depois da vez 12, e por quê?

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Busca com
  adversário: minimax, alfa-beta, funções de estimativa e jogos em que parte do estado está escondida.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed.
  Addison-Wesley, 2008. Heurísticas em jogos, minimax até uma profundidade fixa e alfa-beta.
- COPPIN, B. Inteligência artificial. LTC, 2010. Jogos, em português.
- KNUTH, D. E.; MOORE, R. W. An analysis of alpha-beta pruning. Artificial Intelligence, 6(4), 293-326, 1975.
  DOI 10.1016/0004-3702(75)90019-3. Por que ela é correta e quanto pode economizar.
- FRANK, I.; BASIN, D. Search in games with incomplete information: a case study using Bridge card play. Artificial
  Intelligence, 100(1-2), 87-123, 1998. DOI 10.1016/S0004-3702(97)00082-9. O que dá errado quando as cartas escondidas
  são imaginadas uma distribuição de cada vez.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
