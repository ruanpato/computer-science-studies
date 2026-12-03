[English](cpu-scheduling.md) · **Português**

# Escalonamento da CPU

Um computador roda mais processos do que tem processadores, então alguém decide quem usa a CPU em seguida e por
quanto tempo: o escalonador do sistema operacional. Este texto explica as políticas clássicas (por ordem de
chegada; o menor primeiro; prioridades; round-robin; filas com envelhecimento), no que cada uma é boa e o que
ela custa, todas sobre uma carga pequena que dá para acompanhar à mão.

**Antes de ler:** o que é um processo, e que o sistema operacional pode parar um processo e continuar com ele
depois. Nada mais é preciso. [Processos, descritores e pipes](processes-and-descriptors.pt-BR.md) mostra de onde vêm
os processos. [Sincronizar threads](synchronisation.pt-BR.md) mostra o que pode dar errado quando
o escalonador para uma thread num momento ruim.
**Neste repositório:** o [simulador de escalonamento da CPU](../cpu-scheduling/README.pt-BR.md), que desenha todas
as escalas deste texto.

## Processos, rajadas e a fila de prontos

Um processo alterna entre **rajadas** de computação e esperas por outra coisa: um disco, a rede, uma tecla.
Enquanto espera pela própria CPU, ele está **pronto**, e os processos prontos formam a **fila de prontos**.

```mermaid
stateDiagram-v2
    state "Pronto" as Ready
    state "Executando" as Running
    state "Bloqueado" as Blocked
    [*] --> Ready: chega
    Ready --> Running: o escalonador o escolhe
    Running --> Ready: perde a CPU
    Running --> Blocked: pede entrada ou saída
    Blocked --> Ready: o dispositivo responde
    Running --> [*]: termina
```

O escalonador tem de escolher sempre que a CPU fica livre. Uma política **não preemptiva** só escolhe nessa hora:
quem está com a CPU fica com ela até o fim da rajada. Uma política **preemptiva** também pode tirar a CPU do
processo que está rodando, quando chega um melhor ou quando um temporizador dispara. Passar a CPU adiante é uma
**troca de contexto**: os registradores de um processo são guardados e os do outro são carregados, e nenhum
processo avança enquanto isso.

Este texto, como o simulador, acompanha uma única rajada de cada processo: um instante de chegada, uma duração e,
para algumas políticas, uma prioridade, em que um número menor é mais urgente.

### Medir uma escala

Para um processo que chega em $a$, tem uma rajada de duração $b$, recebe a CPU pela primeira vez em $s$ e termina
em $f$:

$$
\text{retorno} = f - a \qquad
\text{espera} = f - a - b \qquad
\text{resposta} = s - a
$$

O tempo de retorno (*turnaround*) é quanto o processo ficou no sistema, o de espera (*waiting*) é a parte dele
passada na fila de prontos, e o de resposta (*response*) é quanto ele demorou para começar. Quem espera um
relatório se importa com o retorno; quem digitou uma letra se importa com a resposta. As médias dos processos
comparam duas políticas na mesma carga.

Como a rajada é a mesma em qualquer política, as médias de espera e de retorno diferem sempre pela rajada média:
uma política que é a melhor numa delas é a melhor nas duas.

Outra forma de ver o tempo de espera é contar quem está na fila. Se $n$ processos terminam num tempo $T$ e esperam
$W$ em média, a fila de prontos tem em média

```math
L = \frac{n}{T} \, W
```

processos, porque tanto $`L\,T`$ quanto $`n\,W`$ somam cada unidade de tempo que cada processo esperou. Essa é a lei de
Little, e é por ela que um escalonador e a fila de um banco acabam sendo um assunto só.

### A carga deste texto

Cinco almoços e um micro-ondas de escritório, que é a CPU. As rajadas são minutos, e a prioridade 1 é de quem tem
reunião.

| Processo | Chegada | Rajada | Prioridade |
|---|---|---|---|
| lasagna | 0 | 7 | 3 |
| noodles | 2 | 4 | 2 |
| coffee | 4 | 1 | 1 |
| popcorn | 5 | 4 | 2 |
| fish | 6 | 3 | 4 |

Ela é o arquivo [workloads/office-microwave.txt](../cpu-scheduling/workloads/office-microwave.txt), e os gráficos
abaixo vêm do simulador: `#` é rodando e `.` é esperando.

## Por ordem de chegada

Na FCFS (*first come, first served*), a fila de prontos é mesmo uma fila: quem chega vai para o fim, e a CPU atende
o primeiro até ele terminar.

```text
         0     2     4     6     8     10    12    14    16    18
         |-----|-----|-----|-----|-----|-----|-----|-----|-----|--
lasagna  #####################
noodles        ...............############
coffee               .....................###
popcorn                 .....................############
fish                       ..............................#########
```

Os tempos de espera são 0, 5, 7, 7 e 10, então a média é $29/5 = 5{,}8$. O café precisa de um minuto e espera sete.
Quando um processo longo está na frente de muitos curtos, todos pagam por ele: é o **efeito comboio**.

A FCFS é simples, ninguém é passado para trás, e a CPU só muda de mãos quando um processo termina. É uma escolha
ruim quando há gente esperando resposta.

## O menor primeiro

Se os curtos são os que sofrem, atenda os curtos primeiro. Quando a CPU fica livre, a SJF (*shortest job first*)
escolhe a menor rajada entre os processos prontos. Em 7, quando a lasanha termina, todos os outros estão esperando:
o café precisa de 1, o peixe de 3, o macarrão (`noodles`) e a pipoca de 4, e o macarrão chegou antes.

```text
lasagna  #####################
noodles        ...........................############
coffee               .........###
popcorn                 ..............................############
fish                       ......#########
```

A espera média cai para $24/5 = 4{,}8$.

### Por que o menor primeiro

Quando todos os processos estão lá desde o começo, nenhuma outra ordem espera menos. Pegue qualquer ordem em que um
processo com rajada $x$ vem logo antes de um com rajada $y$, e $x > y$. Trocar os dois não muda mais ninguém: os
processos de antes e os de depois ficam com os mesmos tempos. O de rajada $y$ começa $x$ mais cedo e o de rajada $x$
começa $y$ mais tarde, então a espera total muda em $y - x < 0$. Toda ordem que não está ordenada pela rajada tem um
par assim e por isso pode melhorar, e o que sobra é a ordem crescente.

### Com preempção: o menor tempo restante primeiro

Esse argumento precisa que todos estejam lá. Quando um processo chega depois, uma política não preemptiva pode estar
no meio de uma rajada longa. A **SRTF** (*shortest remaining time first*) compara o que o recém-chegado precisa com o
que *falta* para o processo que está rodando, e dá a CPU ao menor.

| Instante | O que acontece | Tempos restantes | Quem fica com a CPU |
|---|---|---|---|
| 0 | lasagna chega | lasagna 7 | lasagna |
| 2 | noodles chega | lasagna 5, noodles 4 | noodles |
| 4 | coffee chega | lasagna 5, noodles 2, coffee 1 | coffee |
| 5 | popcorn chega, coffee termina | lasagna 5, noodles 2, popcorn 4 | noodles |
| 6 | fish chega | lasagna 5, noodles 1, popcorn 4, fish 3 | noodles continua |
| 7 | noodles termina | lasagna 5, popcorn 4, fish 3 | fish |
| 10 | fish termina | lasagna 5, popcorn 4 | popcorn |
| 14 | popcorn termina | lasagna 5 | lasagna |

```text
lasagna  ######....................................###############
noodles        ######...######
coffee               ###
popcorn                 ...............############
fish                       ...#########
```

A espera média é $19/5 = 3{,}8$, e com uma CPU e trocas de contexto que não custam nada nenhuma política tem uma
menor, quaisquer que sejam as chegadas: Schrage demonstrou isso em 1968. Os testes do simulador comparam a SRTF com todas
as outras políticas em 500 cargas aleatórias.

### O que custa

- **Inanição** (*starvation*). A lasanha esperou 12 minutos, mais do que na FCFS. Se processos curtos continuarem
  chegando, um longo pode nunca rodar.
- **Conhecer o futuro.** Ninguém diz ao escalonador quanto vai durar a próxima rajada. Uma estimativa comum é uma
  média que esquece o passado aos poucos: depois de uma rajada que levou $t_n$, o palpite para a próxima é
  $`\tau_{n+1} = \alpha\,t_n + (1 - \alpha)\,\tau_n`$, com $0 \le \alpha \le 1$. O simulador lê as rajadas do arquivo,
  então mostra o que essas políticas fariam com palpites perfeitos.

## Prioridades

Cada processo tem um número que diz o quanto é urgente, e a CPU vai para o processo pronto mais urgente. A SJF é o
caso particular em que a prioridade é a rajada.

Sem preempção, o café (1) vai primeiro em 7, depois o macarrão e a pipoca (2), depois o peixe (4): a espera média é
$26/5 = 5{,}2$. Com preempção, quem chega com um número *mais* urgente toma a CPU na hora:

```text
lasagna  ######...........................###############
noodles        ######...######
coffee               ###
popcorn                 ......############
fish                       ..............................#########
```

Em 5, a pipoca chega com a prioridade do macarrão, que fica com a CPU: um empate não a tira de ninguém. A espera média
é $22/5 = 4{,}4$.

As prioridades dizem o que importa, o que nenhuma outra política deste texto consegue fazer, e matam de fome quem
importa menos. A carga [starvation.txt](../cpu-scheduling/workloads/starvation.txt) tem um backup de prioridade 5 que
está pronto em 0 e não começa antes de 32, quando termina o último de oito processos urgentes.

## Round-robin

O round-robin dá o mesmo a todos: o primeiro da fila roda por no máximo um **quantum** e, se não terminou, volta para
o fim da fila. É a FCFS com um temporizador.

```mermaid
flowchart LR
    A[chegadas] --> Q[fila de prontos]
    Q -->|o primeiro| C[CPU]
    C -->|terminou| F[sai]
    C -->|o quantum acabou| Q
```

### Exemplo resolvido

Com quantum 2, a fila da tabela é a de logo antes de cada escolha:

| Instante | O que acontece | Fila | Roda | Até |
|---|---|---|---|---|
| 0 | lasagna chega | lasagna | lasagna | 2 |
| 2 | noodles chega, o quantum de lasagna acaba | noodles, lasagna | noodles | 4 |
| 4 | coffee chega, o quantum de noodles acaba | lasagna, coffee, noodles | lasagna | 6 |
| 6 | fish chega (popcorn chegou em 5), o quantum de lasagna acaba | coffee, noodles, popcorn, fish, lasagna | coffee | 7 |
| 7 | coffee termina | noodles, popcorn, fish, lasagna | noodles | 9 |
| 9 | noodles termina | popcorn, fish, lasagna | popcorn | 11 |
| 11 | o quantum de popcorn acaba | fish, lasagna, popcorn | fish | 13 |
| 13 | o quantum de fish acaba | lasagna, popcorn, fish | lasagna | 15 |
| 15 | o quantum de lasagna acaba | popcorn, fish, lasagna | popcorn | 17 |
| 17 | popcorn termina | fish, lasagna | fish | 18 |
| 18 | fish termina | lasagna | lasagna | 19 |

```text
lasagna  ######......######.....................######.........###
noodles        ######.........######
coffee               ......###
popcorn                 ............######............######
fish                       ...............######............###
```

A resposta média é 2,2, contra 5,8 da FCFS, mas a espera média é a pior de todas, 6,8: muitos processos avançam juntos
e terminam tarde juntos.

### O mesmo instante

Em 2, duas coisas acontecem ao mesmo tempo: o macarrão chega e o quantum da lasanha acaba. O resultado depende de quem
entra na fila primeiro, e livros e programas divergem. Este repositório sempre deixa as chegadas entrarem primeiro. Se
a lasanha fosse primeiro, ela estaria na frente e rodaria de novo até 4, e todos os tempos depois disso mudariam. Um
exercício de round-robin só tem uma resposta quando diz essa regra.

### Escolher o quantum

Com $n$ processos prontos e um quantum $q$, ninguém espera mais do que $`(n-1)\,q`$ pela próxima vez. Um quantum pequeno
responde rápido mas troca o tempo todo, e cada troca custa um pouco; um quantum maior do que todas as rajadas nunca
acaba, e o round-robin vira a FCFS. `schedule quanta` mostra o caminho de um ao outro, para um processo longo seguido
de quatro curtos:

| Quantum | Espera | Resposta | Trocas |
|---|---|---|---|
| 1 | 3,20 | 1,00 | 9 |
| 2 | 3,40 | 2,20 | 6 |
| 8 | 7,80 | 6,60 | 5 |
| 32 | 27,00 | 25,80 | 5 |
| 64, ou a FCFS | 32,20 | 32,20 | 4 |

## Filas com envelhecimento

Um sistema pode ter processos de vários tipos. Uma **fila multinível** dá a cada prioridade uma fila própria, atendida
em round-robin, e só olha para uma fila quando as mais urgentes estão vazias. Sozinha, ela mata de fome a última fila,
como toda prioridade fixa. O **envelhecimento** (*ageing*) conserta isso: um processo que esperou o bastante numa fila
sobe para a seguinte, e depois da sua vez volta para a dele.

### Exemplo resolvido

Na carga da inanição, com envelhecimento depois de 5 unidades, o backup tem prioridade 5 e os outros processos,
prioridade 1. Ele sobe para a fila 4 em 5, para a fila 3 em 10, para a fila 2 em 15 e para a fila 1 em 20. Lá ele fica
atrás de quem já estava na fila, então roda em 24, por um quantum de 4, e volta para a fila 5. Sem envelhecimento, teria
começado em 32.

```text
            0    5    10   15   20   25   30   35
            |----|----|----|----|----|----|----|-
old-backup  ........................####........#
selfie-1    ####
selfie-2       .####
selfie-3           .####
selfie-4               .####
selfie-5                   .####
selfie-6                       .####
selfie-7                           .....####
selfie-8                               .....####
```

O preço é que dois processos urgentes esperaram 5 em vez de 1. O envelhecimento não deixa a escala mais rápida; ele põe
um limite em quanto tempo alguém é ignorado.

## No código

O [scheduler.c](../cpu-scheduling/scheduler.c) tem um único laço de simulação para todas as políticas. Uma política é uma
linha da tabela `policies`: uma chave e quatro respostas de sim ou não.

| Política | Chave | Empates pelo lugar na fila | Preemptiva | Quantum | Envelhecimento |
|---|---|---|---|---|---|
| `fcfs` | nenhuma | não | não | não | não |
| `sjf` | tempo restante | não | não | não | não |
| `srtf` | tempo restante | não | sim | não | não |
| `priority` | prioridade | não | não | não | não |
| `priority-preemptive` | prioridade | não | sim | não | não |
| `rr` | nenhuma | sim | não | sim | não |
| `multilevel` | nível | sim | sim | sim | sim |

O laço não anda de um em um. Ele pula para o próximo instante em que algo pode mudar: uma chegada, o fim de uma rajada
ou de um quantum, ou um processo que esperou o bastante. Em cada um ele faz quatro coisas, e a ordem delas é a regra dos
empates:

```c
admit_arrivals(&simulation);
check_running(&simulation); // has it finished, or has its quantum ended?
if (parameters->policy->uses_ageing)
    apply_ageing(&simulation);
choose(&simulation);
```

A fila de prontos é um vetor mantido em ordem, então o próximo processo é sempre o primeiro, e entrar na fila leva um
tempo proporcional aos processos ultrapassados, no máximo $n$.

## Erros comuns

- **Comparar rajadas em vez de tempos restantes na SRTF.** Em 5, o macarrão tem uma rajada de 4 mas só precisa de mais
  2; comparado pela rajada, empataria com a pipoca.
- **Medir a espera até a primeira vez que o processo roda.** Isso é o tempo de resposta. Um processo que perdeu a CPU
  espera de novo.
- **Esquecer que a CPU pode ficar ociosa.** Se ninguém está pronto, o relógio pula para a próxima chegada, e esse tempo
  não é de ninguém.
- **Comparar duas escalas com regras de empate diferentes.** As médias podem ser diferentes com as duas certas.
- **Ler "prioridade 1" sem perguntar.** Em alguns sistemas, o número maior é o mais urgente.

## Para conferir

1. Por que a espera média de duas políticas difere tanto quanto o retorno médio delas?
2. Refaça o exemplo do round-robin com quantum 3 e confira com
   `./run operating-systems/cpu-scheduling run run workloads/office-microwave.txt --policy rr --quantum 3`.
3. Mude uma prioridade do micro-ondas do escritório para que `priority` dê a escala da `fcfs`. Uma só basta?
4. Na carga da inanição, qual é o menor tempo de envelhecimento com o qual o backup não recebe a CPU mais cedo do que
   sem envelhecimento? Experimente valores de `--ageing` a partir de 5.
5. Por que a SRTF só pode tirar a CPU de alguém quando um processo chega, e nunca em outro momento?

## Referências

Os ISBNs e DOIs, e onde cada entrada foi conferida, estão nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. Para as políticas e
  as medidas.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. Para as mesmas políticas,
  vistas a partir dos objetivos de cada tipo de sistema.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010. Para o mesmo assunto,
  num livro escrito em português.
- SCHRAGE, L. A proof of the optimality of the shortest remaining processing time discipline. Operations Research,
  16(3), 687–690, 1968. Para a demonstração sobre a SRTF.
- LITTLE, J. D. C. A proof for the queuing formula: $L = \lambda W$. Operations Research, 9(3), 383–387, 1961. Para a lei
  que liga o tempo de espera ao tamanho da fila.
