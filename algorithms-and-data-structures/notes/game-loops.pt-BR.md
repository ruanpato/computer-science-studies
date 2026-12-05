[English](game-loops.md) · **Português**

# Laços de jogo

Um programa que lê um número e imprime outro roda de cima para baixo e acaba. Um jogo não espera ninguém: as coisas se
movem enquanto o jogador pensa. O que torna isso possível é um laço que, muitas vezes por segundo, pergunta quais teclas
foram apertadas, leva o mundo um passo adiante e o desenha. Este texto desmonta esse laço, com o jogo
[LunchTime](../programming-fundamentals/lunchtime/README.pt-BR.md) como exemplo.

**Antes de ler:** [funções e registros](functions-and-records.pt-BR.md).
**Neste repositório:** o [LunchTime](../programming-fundamentals/lunchtime/README.pt-BR.md), um jogo para o terminal. O
[rasterizador por software](../../computer-graphics/software-rasteriser/README.pt-BR.md) trata da outra metade da maioria
dos jogos: como desenhar.

## Uma partida é um registro

Numa linguagem de blocos, cada personagem tem os seus roteiros, e o sistema roda todos ao mesmo tempo. Em C há uma linha
só de execução. A saída é pôr num registro tudo o que pode mudar, e ter uma função que recebe o registro e o deixa como
ele vai estar um momento depois.

### Como funciona

```text
passo(partida):
    move o jogador
    move o que está voando
    para cada personagem: um passo do que ele faz
    se alguém perdeu toda a vida: a partida acabou
```

Aquilo que um roteiro lembraria por estar no meio de um bloco vira um campo. Um roteiro que espera um segundo "está" no
bloco de espera; aqui o arremessador tem um contador, `rest`, que perde um em cada passo.

### Exemplo resolvido

Um aluno, que descansa por 30 passos e cuja bola voa por 45:

| Passo | `rest` | Bola |
|---|---|---|
| 0 | 30 | nenhuma |
| 29 | 1 | nenhuma |
| 30 | 0 | sai da mão, com o lugar do jogador anotado como alvo |
| 31 | 0 | 1 de 45 do caminho |
| 75 | 30 | chega ao alvo e some; o descanso recomeça |
| 105 | 0 | sai da mão |

O mesmo aluno joga a cada $30 + 45 = 75$ passos.

### O que isso dá

- **A ordem é conhecida.** Com roteiros que rodam juntos, quem anda primeiro é com o sistema. Numa função, é a ordem das
  linhas, e ela responde a perguntas como quem vence quando os dois caem no mesmo passo.
- **Uma cópia é barata.** O registro pode ser copiado, guardado e comparado. Um jogador feito de código pode experimentar
  um comando numa cópia e ver o que acontece.
- **Não há tela nele.** Um teste pode jogar mil partidas sem desenhar nenhuma.

### No código

`struct game` e `step_game()`, em `rules.h` e `rules.c`.

## O passo fixo

Quanto uma bola anda a cada volta do laço? Se ela anda 8 unidades por volta, o jogo roda duas vezes mais depressa numa
máquina duas vezes mais rápida. Há duas saídas: medir quanto cada volta demorou e andar na proporção, ou deixar o mundo
avançar só em passos de um tamanho, e dar tantos passos quantos o tempo pedir. A segunda tem a propriedade que mais
importa aqui: as mesmas teclas nos mesmos passos dão sempre a mesma partida.

### Como funciona

Sejam $r$ os passos por segundo, $t$ o tempo desde o começo em segundos e $s$ os passos já dados. Em cada volta o laço dá

$$n = \lfloor r t \rfloor - s$$

passos, desenha uma vez, e dorme até o momento $(s + 1) / r$ do passo seguinte, ou até chegar uma tecla.

```text
começo = agora
s = 0
enquanto o jogador não sai:
    lê as teclas que estão esperando
    n = piso(r * (agora - começo)) - s
    s = s + n
    dá min(n, 5) passos
    desenha
    dorme até começo + (s + 1) / r, ou até uma tecla
```

### Exemplo resolvido

Com $r = 30$, um passo a cada 33,3 ms, e um laço que a máquina atrapalha:

| Tempo | $\lfloor rt \rfloor$ | $s$ antes | Passos nesta volta |
|---|---|---|---|
| 20 ms | 0 | 0 | 0 |
| 40 ms | 1 | 0 | 1 |
| 100 ms | 3 | 1 | 2 |
| 110 ms | 3 | 3 | 0 |
| 5100 ms | 153 | 3 | 150, dos quais 5 são dados |

Na última linha o programa ficou suspenso por cinco segundos. Dar os 150 passos mostraria ao jogador uma derrota que
ninguém jogou, então o laço dá alguns e esquece os outros. O limite também protege de uma espiral: se um passo demora mais
do que o tempo dele, a dívida cresce a cada volta, e pagá-la torna a seguinte maior.

### No código

`due_steps()` e `time_to_next_step()`, em `frame_clock.c`, recebem o tempo como um número, e por isso os testes podem dizer
que cinco segundos se passaram sem esperar por eles. O laço é `play()`, em `terminal.c`.

## Um teclado sem o soltar

Um sistema de janelas avisa o programa quando uma tecla desce e quando ela sobe. Um terminal manda caracteres: um quando a
tecla é apertada e, se ela fica apertada, outros depois de uma pausa, num ritmo que é do sistema de cada pessoa. Não há
caractere para o soltar, e segurar uma segunda tecla para a repetição da primeira.

Três jeitos de andar com isso:

| Jeito | O que o jogador sente |
|---|---|
| um passo por caractere | o personagem sai, para durante a pausa do teclado, e continua |
| continuar andando por algum tempo depois de cada caractere | ele continua depois do soltar, e o tempo que esconde a pausa num teclado não a esconde em outro |
| continuar andando até outra tecla | um toque basta; é preciso uma tecla para parar |

O terceiro não depende do teclado, e o teste consegue descrever uma partida em poucas teclas.

Ler também não pode travar: um `getchar()` pararia o mundo até vir uma tecla. O laço pede ao sistema que espere por uma
tecla *ou* pelo momento do passo seguinte, o que vier primeiro, e depois pega todas as teclas que estão esperando.

### No código

`read_keys()` e `wait_for_key()`, em `terminal.c`. `command_game()` guarda a direção no registro.

## As telas são estados

A abertura, o menu, a contagem, a partida, a pausa e o fim são telas em que a mesma tecla quer dizer coisas diferentes. Em
vez de seis laços, um dentro do outro, há um campo que diz em que estado o programa está, e cada tecla ou passo pode
mudá-lo.

```mermaid
stateDiagram-v2
    state "Abertura" as Opening
    state "Escolha" as Choice
    state "Contagem" as Ready
    state "Partida" as Playing
    state "Pausa" as Paused
    state "Fim" as Over
    [*] --> Opening
    Opening --> Choice: uma tecla, ou 12 segundos
    Choice --> Ready: Enter, 1, 2 ou V
    Ready --> Playing: 3 segundos
    Playing --> Paused: P, ou uma janela pequena demais
    Paused --> Playing: uma tecla
    Playing --> Over: alguém caiu
    Over --> Choice: Enter
    Ready --> Choice: Q
    Playing --> Choice: Q
    Paused --> Choice: Q
    Opening --> [*]: Q
    Choice --> [*]: Q
    Over --> [*]: Q
```

O desenho responde a perguntas difíceis de ver em laços aninhados: de quais telas se pode sair do jogo, e o que acontece
com a partida quando a janela encolhe no meio dela.

### No código

`enum phase`, `press_key()` e `step_session()`, em `session.c`.

## Linhas retas com números inteiros

Uma bola vai de $(x_0, y_0)$ a $(x_1, y_1)$ em $T$ passos. Depois de $k$ deles ela está em

$$x_k = x_0 + \frac{(x_1 - x_0) k}{T} \qquad y_k = y_0 + \frac{(y_1 - y_0) k}{T}$$

Calculando assim, a partir da origem, cada divisão é arredondada mas os erros não se somam, e em $k = T$ a bola está
exatamente no alvo. Somar uma velocidade arredondada em cada passo erraria o alvo.

### Exemplo resolvido

De um aluno em $(120, 60)$ até um jogador em $(432, 180)$, em 45 passos, com a divisão de inteiros do C:

| $k$ | $x_k$ | $y_k$ |
|---|---|---|
| 0 | 120 | 60 |
| 1 | $120 + 312 / 45 = 126$ | $60 + 120 / 45 = 62$ |
| 15 | $120 + 4680 / 45 = 224$ | $60 + 1800 / 45 = 100$ |
| 45 | 432 | 180 |

Com uma velocidade arredondada de 6 e 2 unidades por passo, a bola acabaria em $(390, 150)$.

### No código

`launch()` e `fly()`, em `rules.c`.

## Encostou?

Cada figura é um retângulo, conhecido pelo centro, pela largura $w$ e pela altura $h$. Dois retângulos se encostam quando,
nos dois eixos, os centros estão mais perto do que metade da soma dos tamanhos:

$$2 \lvert x_a - x_b \rvert < w_a + w_b \quad \text{e} \quad 2 \lvert y_a - y_b \rvert < h_a + h_b$$

### Exemplo resolvido

O jogador tem 24 unidades de largura e uma bola tem 8, então eles se encostam em $x$ quando os centros estão a menos de 16:
com o jogador em 100, uma bola em 115 encosta e uma em 116 não.

### O que atravessa

A pergunta é feita uma vez por passo, então algo rápido pode estar antes do alvo num passo e depois dele no seguinte. Ele
não atravessa enquanto o que anda num passo, visto do alvo, é no máximo a largura em que os dois se encostam. O par mais
rápido do LunchTime é uma bola com 40 passos de voo que vem da chefia, que cruza no máximo 432 unidades e assim anda no
máximo 11 por passo, e um jogador que vai ao encontro dela a mais 11: 22 unidades, numa faixa de $24 + 8 = 32$.

### Uma vez cada

Um tiro que fica no alvo por alguns passos acertaria em todos eles. O acerto tem de mudar alguma coisa que impeça o
seguinte: aqui o tiro some.

### No código

`touches()`, `move_shot()` e `move_thrower()`, em `rules.c`.

## Erros comuns

- **Dano por quadro.** A vida cai uma quantidade diferente em cada máquina, ou em cada execução. Procure um acerto que não
  acaba com aquilo que acertou.
- **Tempo dentro das regras.** Uma regra que lê o relógio não pode ser testada sem esperar, e duas execuções nunca são
  iguais. Deixe as regras contarem passos, e um lugar só transformar tempo em passos.
- **Desenho dentro das regras.** Aí um teste precisa de uma tela. Desenhe a partir do registro, depois do passo.
- **Pôr em dia sem limite.** Depois que o computador dorme, o jogo joga minutos num instante.
- **Deixar o terminal do jeito que o jogo precisa.** Um programa que acaba no meio deixa um terminal sem cursor e sem eco. O
  tratador de sinal anota que o sinal chegou, e o laço sai do jeito de sempre.

## Teste-se

1. Em que passo a terceira bola do aluno do primeiro exemplo sai da mão?
2. Com 30 passos por segundo, quantos passos são dados aos 250 ms se 5 já tinham sido dados? Quando é a vez do seguinte?
3. Mude a ordem em `step_game()`, para os arremessadores se moverem antes do tiro. Qual teste do mesmo passo falha? Por quê,
   ou por que não? Rode `make test` para conferir.
4. Uma bola acaba no lugar em que o jogador estava. Uma muito rápida pode errar um jogador parado? E o tiro do jogador, que
   acaba na parede, pode atravessar um aluno? Mude `SHOT_STEPS` e descubra com um teste.
5. Refaça o diagrama de estados com uma tela de instruções que se abre do menu e da pausa. Quantas setas você acrescentou, e
   que campo precisa lembrar para onde voltar?

## Referências

- NYSTROM, R. Game Programming Patterns. Genever Benning, 2014. Os capítulos sobre o laço de jogo e sobre estados.
- RESNICK, M. et al. Scratch: programming for all. Communications of the ACM, 52(11), 60-67, 2009. As ideias por trás de uma
  linguagem de blocos, com roteiros que rodam juntos.
- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de dados.
  3. ed. Pearson Prentice Hall, 2005. Funções e registros, antes de qualquer linguagem.

O ISBN ou o DOI de cada um está nas
[referências da área](../../docs/references/algorithms-and-data-structures.md).
