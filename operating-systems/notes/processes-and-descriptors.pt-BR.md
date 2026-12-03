[English](processes-and-descriptors.md) · **Português**

# Processos, descritores e pipes

O Unix começa um programa em dois passos, um que copia um processo e outro que troca o programa dele, e um processo fala
com tudo o que está fora dele por números pequenos chamados descritores. Com essas duas ideias e meia dúzia de chamadas
de sistema, um shell liga programas que não sabem nada um do outro. Este texto explica as chamadas uma a uma e acompanha
uma linha de comando inteira, descritor por descritor.

**Antes de ler:** funções e ponteiros em C, e já ter usado um terminal.
**Neste repositório:** o [pequeno shell de Unix](../unix-shell/README.pt-BR.md), cuja opção `--trace` mostra cada passo
deste texto. Os [servidores com sockets](../../computer-networks/sockets/README.pt-BR.md) usam o mesmo `fork` para
atender vários clientes ao mesmo tempo.

## Processos: copiar, trocar, esperar

Um **processo** é um programa em execução: a memória dele, o ponto do código em que está, a pasta, os descritores. O
sistema lhe dá um número, o *pid*, e lembra quem é o pai dele. Três chamadas fazem quase todo o trabalho.

- **`fork()`** faz uma cópia do processo que a chama. Dali em diante há dois processos na mesma linha do mesmo programa,
  com cópias separadas da mesma memória. A única diferença é o valor que o `fork` devolveu: 0 no filho, e o pid do filho
  no pai.
- **`execvp(nome, argumentos)`** joga fora o programa do processo e carrega outro no lugar. O processo é o mesmo, com o
  mesmo pid, a mesma pasta e os mesmos descritores. A chamada só volta quando falha, já que não sobra ninguém para quem
  voltar.
- **`waitpid(pid, &status, 0)`** espera um filho terminar e dá o status dele.

```c
pid_t pid = fork();
if (pid == 0) {                       // o filho
    execvp(arguments[0], arguments);
    perror(arguments[0]);             // só se execvp() falhou
    _exit(127);
}
waitpid(pid, &status, 0);             // o pai
```

```mermaid
sequenceDiagram
    participant S as shell
    participant C as filho
    S->>C: fork(): uma cópia do shell
    Note over C: ainda é o código do shell
    C->>C: execvp("sort"): agora é o sort
    S->>S: waitpid(): dorme
    C-->>S: exit(0): o status
    Note over S: $? é 0
```

Por que duas chamadas, se outros sistemas têm uma que faz tudo? Por causa do momento entre elas. O filho já é outro
processo, e ainda roda o código do shell: pode abrir arquivos e mudar os descritores, a pasta e o grupo dele com
chamadas comuns, sem tocar no shell. Depois o `execvp` mantém tudo isso para o programa novo.

### O status, e o filho que terminou e fica

Um processo termina quando chama `exit` ou quando um sinal acaba com ele. O `waitpid` diz qual dos dois, e o shell
transforma isso num número, o `$?`:

| O que aconteceu | `$?` |
|---|---|
| o programa chamou `exit(n)` | $n$, de 0 a 255; 0 é sucesso |
| o sinal $s$ acabou com ele | $128 + s$: 130 para o Ctrl-C, cujo sinal é o 2 |
| o `execvp` não achou o programa | 127 |
| o `execvp` achou, e ele não pode rodar | 126 |

Um filho que terminou ainda ocupa uma linha na tabela de processos, com o status dele, até o pai perguntar. Esse
processo é um **zumbi**: não usa memória nem processador, e não dá para matá-lo, porque já está morto. Um pai que
nunca chama `waitpid` enche a tabela. Se o pai termina antes, o processo 1 adota os filhos e espera por eles.

### Por que o `cd` não pode ser um programa

A pasta é do processo. Um programa chamado `cd` rodaria num filho, mudaria a pasta do filho e terminaria; o shell
continuaria onde estava. Por isso o próprio shell chama `chdir`. O mesmo vale para tudo o que muda o shell: o `exit`, as
variáveis, a lista de jobs. Esses são os comandos **embutidos**.

## Descritores: três tabelas

Um **descritor** é um índice numa tabela que cada processo tem. O `open` pega o menor índice livre e o devolve. Por
convenção, 0 é a entrada de um programa, 1 é a saída e 2 é para os erros.

A tabela de um processo aponta para os **arquivos abertos** do sistema, onde está a posição da próxima leitura ou
escrita, e estes apontam para os arquivos em si:

```mermaid
flowchart LR
    subgraph P["processo: descritores"]
        D0["0"]
        D1["1"]
        D2["2"]
    end
    subgraph O["sistema: arquivos abertos"]
        T["terminal"]
        F["list.txt, posição 34"]
    end
    subgraph D["arquivos"]
        FT["/dev/pts/0"]
        FF["list.txt"]
    end
    D0 --> T
    D1 --> F
    D2 --> T
    T --> FT
    F --> FF
```

- O `fork` copia a primeira tabela. Pai e filho apontam então para os *mesmos* arquivos abertos, e dividem a posição:
  quando um deles lê, o outro continua de onde ele parou.
- O `execvp` mantém a primeira tabela, menos os descritores marcados com `FD_CLOEXEC`, que ele fecha.
- **`dup2(a, b)`** faz o índice $b$ apontar para onde $a$ aponta, depois de fechar o que $b$ era. Os dois passam a
  apontar para o mesmo arquivo aberto.
- `close(a)` libera o índice $a$. O arquivo aberto em si some quando nenhum índice de nenhum processo aponta para ele.

### Redirecionamento

Para `uniq > list.txt`, o filho faz três coisas entre o `fork` e o `execvp`:

| Passo | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| depois do `fork` | terminal | terminal | terminal | |
| `open("list.txt", O_WRONLY \| O_CREAT \| O_TRUNC, 0666)` dá 3 | terminal | terminal | terminal | list.txt |
| `dup2(3, 1)` | terminal | list.txt | terminal | list.txt |
| `close(3)` | terminal | list.txt | terminal | |

O `uniq` escreve no 1, como sempre, e nunca fica sabendo que o 1 é um arquivo. O `>>` é igual, com `O_APPEND` no
lugar de `O_TRUNC`, e cada escrita vai então para o fim do arquivo; o `<` abre para leitura e copia para o 0.

A ordem importa quando há vários. `> all.txt 2>&1` primeiro aponta o 1 para o arquivo, e depois o `dup2(1, 2)`
aponta o 2 para onde o 1 aponta: o arquivo. `2>&1 > all.txt` copia antes, quando o 1 ainda é o terminal, e os erros
ficam lá.

## Pipes

**`pipe(ends)`** faz uma fila de bytes dentro do sistema, com dois descritores: o que se escreve em `ends[1]` se lê de
`ends[0]`. Um pipe não tem nome, então o único jeito de dividir um é criá-lo e depois chamar `fork`.

Três regras fazem um pipeline funcionar sem que nenhum dos programas saiba dele:

1. Ler de um pipe vazio espera, enquanto **algum processo tiver a ponta de escrita aberta**.
2. Ler de um pipe vazio cuja ponta de escrita ninguém tem aberta devolve 0, o fim do arquivo.
3. Escrever num pipe cheio espera alguém ler, e escrever num pipe cuja ponta de leitura ninguém tem aberta acaba com
   quem escreve, com o sinal SIGPIPE.

A regra 3 é o motivo de `yes | head -n 2` terminar, embora o `yes` escreva para sempre. A regra 1 está por trás do erro
mais comum com pipes, mais abaixo.

### Exemplo resolvido

`sort < guests.txt | uniq > list.txt`, como o shell faz. Cada linha é a tabela de um processo depois do passo; T é o
terminal, R e W são as duas pontas do pipe, a de leitura e a de escrita.

| Quem | Passo | 0 | 1 | 3 | 4 |
|---|---|---|---|---|---|
| shell | `pipe()` dá 3 e 4 | T | T | R | W |
| filho 1 | nasce do `fork` | T | T | R | W |
| shell | `close(4)`: só o filho 1 escreve | T | T | R | |
| filho 1 | `close(3)`: ele não vai ler | T | T | | W |
| filho 1 | `dup2(4, 1)`, `close(4)` | T | W | | |
| filho 1 | `open("guests.txt")` dá 3, `dup2(3, 0)`, `close(3)` | guests.txt | W | | |
| filho 1 | `execvp("sort")` | guests.txt | W | | |
| filho 2 | nasce do `fork`, depois que o shell fechou o 4 | T | T | R | |
| shell | `close(3)` | T | T | | |
| filho 2 | `dup2(3, 0)`, `close(3)` | R | T | | |
| filho 2 | `open("list.txt")` dá 3, `dup2(3, 1)`, `close(3)` | R | list.txt | | |
| filho 2 | `execvp("uniq")` | R | list.txt | | |
| shell | `waitpid` duas vezes | T | T | | |

```mermaid
flowchart LR
    G[guests.txt] -->|0| S[sort]
    S -->|1| P([pipe])
    P -->|0| U[uniq]
    U -->|1| L[list.txt]
```

Quando o `sort` termina, a cópia dele de W vai junto, e era a última. O `uniq` lê o que sobrou no pipe, recebe o fim do
arquivo e termina também.

O shell mostra os mesmos passos das chamadas de verdade, em que cada processo tem a sua ordem e as linhas de processos
diferentes se misturam:

```text
$ build/conch --trace -c 'sort < guests.txt | uniq > list.txt'
[shell]     pipe() gives 3 to read and 4 to write
[shell]     fork() starts process 1
[shell]     close(4)
[process 1] close(3)
[process 1] dup2(4, 1), close(4)
[process 1] open("guests.txt", O_RDONLY) gives 3
[process 1] dup2(3, 0), close(3)
[process 1] execvp("sort")
[shell]     fork() starts process 2
[shell]     close(3)
[process 2] dup2(3, 0), close(3)
[process 2] open("list.txt", O_WRONLY | O_CREAT | O_TRUNC) gives 3
[process 2] dup2(3, 1), close(3)
[process 2] execvp("uniq")
[shell]     waitpid() says that process 1 exited with 0
[shell]     waitpid() says that process 2 exited with 0
$ cat list.txt
Ada the armadillo
Brutus the snail
Olga the octopus
```

### No código

A função `start_pipeline`, em [run.c](../unix-shell/run.c), faz os pipes um por vez. A variável `input` leva a ponta
de leitura de um comando para o seguinte, então o shell nunca tem mais de três pontas abertas, e um pipeline de 200
comandos precisa de tão poucos descritores quanto um de três.

## Grupos, sinais e o terminal

Um **sinal** é um número que o sistema entrega a um processo. Cada processo diz o que fazer com cada um: a ação
padrão, que muitas vezes acaba com ele, nada, ou uma função dele, o tratador. O `fork` copia essas escolhas. O
`execvp` mantém o "nada" e devolve os tratadores ao padrão, já que as funções se foram.

O Ctrl-C não fala com um programa. O terminal vê a tecla e manda SIGINT a todos os processos de um **grupo de
processos**, o que está no *primeiro plano* dele. Um shell que estivesse no mesmo grupo dos seus programas
terminaria com eles. Por isso um shell com controle de jobs:

1. ignora ou trata os sinais das teclas;
2. põe cada pipeline num grupo próprio, com `setpgid`, e dá o terminal a ele, com `tcsetpgrp`;
3. no filho, antes do `execvp`, devolve os sinais ao que eram;
4. espera, e pega o terminal de volta.

| Tecla | Sinal | O que faz por padrão | O que o shell faz |
|---|---|---|---|
| Ctrl-C | SIGINT (2) | acaba com o processo | mostra um prompt novo |
| Ctrl-\ | SIGQUIT (3) | acaba com ele e grava uma cópia da memória | ignora |
| Ctrl-Z | SIGTSTP (20 no Linux) | para o processo, até um SIGCONT | ignora, e sabe pelo `waitpid` que o job parou |
| Ctrl-D | nenhum: uma leitura vazia, o fim do arquivo | | sai |

O que está em segundo plano está em outro grupo. Não recebe nenhum sinal das teclas e, se tenta ler o terminal, o
sistema o para com SIGTTIN, para que dois programas não disputem o que se digita. O `fg` dá o terminal a ele e manda
SIGCONT.

Duas corridas se escondem aqui, e as duas têm uma resposta clássica:

- *Quem chama `setpgid`, o pai ou o filho?* Se for só o filho, o shell pode dar o terminal a um grupo que ainda não
  existe. Se for só o pai, o programa pode começar antes de ter o terminal. Os dois chamam, e a segunda chamada não
  muda nada.
- *E se o Ctrl-C vier logo antes de o shell começar a esperar uma linha?* O tratador roda, e depois o shell dorme
  como se nada tivesse acontecido. O `pselect` recebe um conjunto de sinais para deixar entrar só enquanto dorme, e
  faz as duas coisas num passo só.

## Erros comuns

- **Uma ponta de escrita esquecida aberta.** O último programa do pipeline espera para sempre por um fim que não
  vem. Veja quem ainda tem a ponta: muitas vezes é o próprio shell, ou um irmão que nasceu enquanto o shell a tinha.
  No Linux, `ls -l /proc/PID/fd` mostra.
- **Esperar o primeiro comando antes de começar o segundo.** Funciona enquanto a saída cabe no pipe (64 KB no Linux, por
  padrão), e depois os dois esperam um pelo outro. Comece todos, e só então espere.
- **`exit` num filho depois de um `execvp` que falhou.** O filho tem uma cópia do que o `printf` guardou e ainda não
  escreveu, e o `exit` escreve de novo. O `_exit` não.
- **`dup2` sem `close`.** O programa recebe um descritor a mais, de que não sabe, e se for a ponta de um pipe, veja o
  primeiro item.
- **Esquecer que outro filho pode ter terminado ou parado no meio.** O `waitpid(-1, ...)` devolve qualquer filho, e
  não o esperado. Anote a notícia, seja de quem for.

## Para conferir

1. Quantos processos `cat a | sort | uniq > b` começa? Quantos pipes, e quantas chamadas a `close` o shell faz?
2. O que `sh -c 'echo out; echo error >&2' 2>&1 > file` deixa no arquivo, e o que deixa na tela? Experimente no
   `conch --trace`.
3. Por que `cd samples | cat` não muda a pasta do shell?
4. Tire `close_end(ends[1])` de `start_pipeline`, compile e rode `cat guests.txt | cat`. Quem tem a ponta de
   escrita? Qual regra dos pipes deixa o segundo `cat` esperando?
5. O que o Ctrl-C faria se o shell não chamasse `setpgid`?

## Referências

Os ISBNs, o DOI e os endereços, e onde cada entrada foi conferida, estão nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).

- RITCHIE, D. M.; THOMPSON, K. The UNIX time-sharing system. Communications of the ACM, 17(7), 365–375, 1974. Para o
  `fork`, o `execute`, os pipes e o shell, descritos por quem os fez.
- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. Para os
  processos e a comunicação entre eles.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. Para os processos, e para
  como o Unix os faz.
- THE OPEN GROUP; IEEE. The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). Para o que cada chamada
  promete, e para o que um shell tem de fazer.
