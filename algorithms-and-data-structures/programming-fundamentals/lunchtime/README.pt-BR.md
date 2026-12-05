[English](README.md) · **Português**

# LunchTime

Um jogo para o terminal: entre a última aula e o primeiro prato há quatro alunos de boné e a chefia deles, e todos
jogam coisas. O LunchTime foi feito primeiro numa linguagem de blocos; aqui as regras dele são funções em C que não
sabem nada da tela, e quem lê pode ver o que cada grupo de blocos vira numa linguagem de texto.

| | |
|---|---|
| Área | [Fundamentos de programação](../README.pt-BR.md) |
| Linguagem e ferramentas | C11 com ncurses; GCC, Make, Valgrind, os sanitizers do GCC, e Python para o teste num pseudoterminal |
| Roda em | `c-cpp` |

O jogo é em português. O que a linha de comando imprime é em inglês.

## O que pede

Um jogo com as regras do que foi feito em blocos, jogado com o teclado num terminal.

### As regras

| | |
|---|---|
| Lugar | uma sala de aula vista de cima, com 480 unidades de largura e 360 de altura; o jogador está à direita, quatro alunos estão à esquerda, e a chefia está atrás deles |
| Lados | nas Exatas o jogador anda 8 unidades por passo e atira a letra π; nas Humanas, 11 unidades, e os tiros são livros |
| Jogador | 10 de vida; atira para a esquerda, um tiro por segundo, e o tiro leva um segundo até a parede |
| Alunos | 5 de vida cada um; cada um descansa um segundo e joga uma bola de papel no lugar em que o jogador está naquele momento, que voa por 1,5, 1,67, 1,7 ou 1,33 segundo e tira 1 de vida |
| Aluno com 2 de vida ou menos | fica vermelho; sem nenhuma, cai e fica cinza |
| Chefia | 10 de vida, e não perde nenhuma enquanto houver aluno de pé; a bola dela voa por 2 segundos e tira 2 |
| Bola de um aluno que caiu | continua a ser jogada, no mesmo ritmo e ainda tirando 1, mas pela chefia: quanto menos alunos, mais a chefia joga |
| Fim | o jogador vence quando a chefia fica sem vida, e perde quando ele fica sem vida; se os dois caem no mesmo passo, o jogador perde |
| Pontos | 10 por tiro que tira vida; uma vitória soma 20 por vida que sobrou e 2 por segundo que sobrou de um intervalo de almoço de dois minutos |

Um passo é um trinta avos de segundo.

### Os controles

| Tecla | Na partida | Nas outras telas |
|---|---|---|
| setas, W A S D | andam naquela direção até outra tecla, uma parede ou a fileira de carteiras | escolhem o lado |
| espaço | para | pula a abertura |
| E, H | atiram | pulam a abertura |
| P | pausa; qualquer tecla continua | |
| Enter, 1, 2 | | começam com o lado escolhido, com as Exatas, com as Humanas |
| V | | mostra a máquina jogando com o lado escolhido |
| Q | sai da partida | sai do jogo |

**Um toque basta para andar.** Um terminal avisa o programa de que uma tecla foi apertada, e nunca de que ela foi
solta. Se o jogador parasse quando a tecla para de repetir, o andar dependeria da repetição de cada teclado, e a
primeira repetição demora uma fração de segundo. Por isso a direção vale até que algo a mude, e a barra de espaço
faz parar.

### O que ficou e o que mudou

São regras do jogo em blocos: os dois lados e as velocidades deles, as vidas, o voo e o descanso de cada bola, as
bolas que miram o lugar em que o jogador está, o dano, a chefia que fica protegida e que joga pelos que caíram, as
cores dos alunos, as setas, WASD, E e H, a abertura que qualquer tecla pula, a escolha do lado, a contagem a partir
de 3, e os dois finais.

| Em blocos | Aqui | Porque |
|---|---|---|
| a vida caía em cada quadro em que um tiro encostava em alguém, e um tiro podia tirar mais de 1 | um tiro acerta uma vez e some | o dano não depende de quão depressa a máquina desenha |
| cada tiro começava laços que não acabavam, e o dano crescia durante a partida | toda vida se perde numa função só, `hurt()` | esse crescimento era um defeito |
| o tempo era o dos blocos que esperam e deslizam | o tempo é contado em passos, e todo número acima é um número de passos | as mesmas teclas dão a mesma partida em qualquer máquina |
| o lado era escolhido com o mouse | ele é escolhido com o teclado | um terminal sempre tem um |
| duas teclas davam diagonais, e em algumas delas as letras se misturavam com as setas | quatro direções | um terminal não diz quais teclas estão apertadas juntas |
| imagens e sons | caracteres, e nenhum som | os projéteis, as chefias e todos os textos também são novos |
| nenhum ponto | os pontos acima, o tempo e a melhor pontuação de cada lado | é um acréscimo |

Quatro regras são novas, porque alguma coisa tinha de acontecer: os dois caindo no mesmo passo, as carteiras que o
jogador não atravessa, o tiro que para na chefia protegida, e um segundo entre os tiros mesmo quando o primeiro
acerta antes.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run algorithms-and-data-structures/programming-fundamentals/lunchtime run      # joga
./run algorithms-and-data-structures/programming-fundamentals/lunchtime demo     # duas partidas que se jogam sozinhas, sem entrada
./run algorithms-and-data-structures/programming-fundamentals/lunchtime test     # compila e roda os testes
./run algorithms-and-data-structures/programming-fundamentals/lunchtime shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. A janela precisa de 80 colunas e 24 linhas; uma
menor avisa, para a partida, e continua quando ela cresce.

`--no-color` e a variável `NO_COLOR` desligam as cores. `--ascii` desenha só com caracteres ASCII, e um locale que
não é UTF-8 faz o mesmo. `--help` mostra as opções e as teclas.

### Nativo

Em `algorithms-and-data-structures/programming-fundamentals/lunchtime`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc`, `make` e `libncurses-dev` do gerenciador de pacotes; `valgrind` e `python3` para os testes | `make && build/lunchtime` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make && build/lunchtime` |
| Windows | WSL, com os requisitos do Linux | `make && build/lunchtime` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Uma tela da demonstração, com `make && build/lunchtime --demo`. A legenda diz que o primeiro aluno caiu e que, daí em
diante, a chefia joga no lugar dele:

```text
== 5. The first student fell. From now on the boss throws in that student's place.

┌── LUNCHTIME ───────────────────────────────────────────────┐  EXATAS
│                   ┆                                        │  a máquina joga
│                   ┆                                        │
│              (o=  ┆                                        │  Sua vida
│              /|\  ┆                                        │  ██████████
│                   ┆                                        │
│                   ┆                                        │  Alunos de boné
│               .   ┆                               ○      O │  █████
│              x_=  ┆                       ○             /|\│  ░░░░░ caiu
│   %%%             ┆      ☼               ○                 │  █████
│  (o_o)            ┆                                        │  █████
│  /[+]\       (o=  ┆                                        │
│              /|\  ┆                                        │  DOUTOR BÓSON
│                   ┆                                        │  ██████████
│                   ┆                                        │  com escolta
│              (o=  ┆                                        │
│              /|\  ┆                                        │  Tempo  0:04
│                   ┆                                        │  Pontos 50
│                   ┆                                        │
└────────────────────────────────────────────────────────────┘
 Menos um na fila. Agora a chefia joga por ele.
```

## Conceitos

### Dos blocos às funções

Em blocos, cada personagem tem os seus roteiros, e todos rodam ao mesmo tempo. Aqui há um registro com a partida
inteira, `struct game`, e uma função que a leva um passo adiante, `step_game()`, que chama as regras numa ordem que
nunca muda: o jogador anda, o jogador atira, o tiro se move, cada arremessador se move, e o fim é decidido.

| Numa linguagem de blocos | Neste programa |
|---|---|
| os roteiros de todos os personagens, rodando juntos | as chamadas dentro de `step_game()`, uma depois da outra |
| o laço que repete para sempre | o laço de `play()` em `terminal.c`, com um passo a cada trinta avos de segundo |
| um bloco que desliza até um ponto em alguns segundos | `launch()` anota a origem, o alvo e os passos; `fly()` anda um passo |
| um bloco que espera um segundo | o contador `rest` de cada arremessador, um a menos em cada passo de `move_thrower()` |
| um bloco que pergunta se um personagem encosta em outro | `touches()`, que compara dois retângulos |
| um bloco que muda uma variável, como a vida | `hurt()`, que não passa de zero |
| um evento quando uma tecla é apertada | `translate()` dá um sentido à tecla, `press_key()` decide o que ela faz naquela tela, e `command_game()` a leva ao jogador |
| uma mensagem que avisa a todos que a partida acabou | `decide()` escreve o desfecho no registro, e todos podem lê-lo ali |
| uma troca de fantasia | `draw_student()` olha a vida e escolhe a figura e a cor |

### Onde está cada regra

| Regra | Função |
|---|---|
| a velocidade de cada lado, o andar e as paredes | `player_speed()` e `walk()` em `rules.c` |
| um tiro por segundo, para a esquerda | `pull_trigger()` |
| o que um tiro alcança, e o que ele faz ali | `find_target()` e `move_shot()` |
| o descanso e o voo de cada bola | `move_thrower()` e `throw_steps()` |
| quem joga, e em que ponto | `throw_ball()` |
| o dano | `throw_damage()` e `hurt()` |
| a chefia protegida | `is_boss_shielded()` |
| o fim e os pontos | `decide()` e `score()` |
| a abertura, a escolha, a contagem e a pausa | `press_key()` e `step_session()` em `session.c` |
| os passos que cabem no tempo que passou | `due_steps()` em `frame_clock.c` |

### Os módulos

```mermaid
flowchart LR
    main["main.c: opções"] --> terminal["terminal.c: ncurses, teclas, sinais"]
    main --> demo["demo.c: telas como texto"]
    terminal --> clock["frame_clock.c: passos que já cabem"]
    terminal --> scene["scene.c: uma tabela de caracteres"]
    demo --> scene
    scene --> session["session.c: abertura, escolha, pausa, fim"]
    session --> rules["rules.c: um passo da partida"]
    session --> pilot["pilot.c: a máquina joga"]
    pilot --> rules
```

Só `terminal.c` conhece a ncurses, o relógio e os sinais. O terminal, a demonstração e os testes partem da mesma
tabela de caracteres.

A explicação completa está em [Laços de jogo](../../notes/game-loops.pt-BR.md).

## Testes

- `tests/rules_test.c` dirige partidas inteiras com teclas escritas como texto (`"we5 s10"` segura W e E por 5 passos
  e depois S por 10) e confere o fim de cada uma. Subir e descer com o dedo no gatilho vence com 604 pontos nas
  Exatas e 506 nas Humanas, e ficar parado perde em 160 passos nas duas. Ele também olha cada regra sozinha: tiros
  que saem do campo, a chefia protegida, vidas que param em zero, e os dois que caem no mesmo passo, um passo antes e
  um passo depois. Em 200 partidas com teclas sorteadas, sempre as mesmas, as regras valem em todos os passos.
- `tests/screens_test.c` confere as telas e as teclas de cada uma, as cores, a forma ASCII de todo caractere e o
  relógio, com tempos que o teste escolhe.
- `tests/demo.sh` compara a demonstração com `tests/demo.expected` e `tests/demo-ascii.expected`.
- `tests/terminal_test.py` abre o programa de verdade num pseudoterminal, digita, e lê a tela. Ele perde uma partida
  inteira em tempo real, muda o tamanho da janela, encerra o programa com Ctrl-C e com outros sinais e confere que o
  terminal voltou a ser como era, e experimenta terminais que o jogo não pode usar.

Os dois primeiros rodam no Valgrind, quando ele está instalado, e de novo com o AddressSanitizer e o
UndefinedBehaviorSanitizer, que também estão no programa que o pseudoterminal roda. Nenhum teste espera um tempo
fixo. Uma falha imprime a linha da conferência, a diferença entre as telas, ou a última tela.

```sh
./run algorithms-and-data-structures/programming-fundamentals/lunchtime test
```

## Limitações

- Não há som, e o jogador anda em quatro direções, uma por vez.
- Nada é sorteado: as mesmas teclas nos mesmos passos dão a mesma partida, e os alunos nunca miram adiante do
  jogador.
- O campo tem 480 por 360 unidades e a tela mostra 60 por 18 caracteres, então uma bola pode passar a menos de um
  caractere sem encostar, ou encostar quando parece estar bem ao lado.
- A melhor pontuação de cada lado é esquecida quando o programa acaba.
- Um programa morto sem aviso (`kill -9`) não tem como devolver o terminal. O comando `reset` faz isso.
- Se a máquina para por um momento, a partida continua de onde estava: o tempo da tela é o da partida, e não o do
  relógio da parede.
- O teste no pseudoterminal usa só o tipo `xterm-256color`. No terminal do Windows, pelo Docker, a abertura e o
  Ctrl-C foram experimentados à mão.

## Além do enunciado

- **Uma pausa e um menu**, com a descrição de cada lado. A partida também para sozinha quando a janela fica pequena
  demais.
- **Um piloto.** V, no menu, mostra a máquina jogando. Ela não tem regra secreta: em cada passo copia a partida,
  experimenta todas as direções nas cópias por 24 passos, e fica com a que perde menos vida e chega mais perto da
  linha de um alvo.
- **A melhor pontuação de cada lado**, guardada enquanto o programa está aberto.
- **Terminais simples.** Experimente `--ascii`, `--no-color` ou uma janela pequena demais.

## Referências

- NYSTROM, R. Game Programming Patterns. Genever Benning, 2014. O laço com passo fixo e os estados de um jogo.
- RESNICK, M. et al. Scratch: programming for all. Communications of the ACM, 52(11), 60-67, 2009. Para que serve uma
  linguagem de blocos.
- FORBELLONE, A. L. V.; EBERSPÄCHER, H. F. Lógica de programação: a construção de algoritmos e estruturas de dados.
  3. ed. Pearson Prentice Hall, 2005.

Veja as [referências da área](../../../docs/references/algorithms-and-data-structures.md).
