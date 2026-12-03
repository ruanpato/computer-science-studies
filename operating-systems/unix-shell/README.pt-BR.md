[English](README.md) · **Português**

# Um pequeno shell de Unix

O `conch` (concha, que em inglês também é *shell*) lê uma linha de comando, começa os programas que ela cita,
liga-os com pipes e arquivos, espera por eles e diz como terminaram. É pequeno o bastante para ser lido de uma vez,
e dá para ver o que ele faz com processos e descritores enquanto acontece. Uma linha ou faz o mesmo que no `sh` ou é
recusada com uma mensagem, com as poucas diferenças listadas abaixo.

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (C11 e POSIX), GCC, Make, AddressSanitizer, clang-format; Python nos testes e na demonstração |
| Roda em | `c-cpp` |

## O que pede

Um shell em C que roda programas com as chamadas de sistema do Unix:

- separar uma linha de comando em comandos, argumentos e operadores;
- rodar programas com `fork`, `execvp` e `waitpid`, e informar o status de saída;
- os comandos embutidos `cd` e `exit`;
- redirecionar a entrada e a saída com `<`, `>` e `>>`;
- pipelines de qualquer tamanho, com `pipe` e `dup2`;
- um Ctrl-C que para o comando em execução e não o shell.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [run.h](run.h), [run.c](run.c) | `fork`, `execvp`, `pipe`, `dup2` e os redirecionamentos: o coração do shell |
| [jobs.h](jobs.h), [jobs.c](jobs.c) | `waitpid`, a lista de jobs, os sinais e quem tem o terminal |
| [builtins.h](builtins.h), [builtins.c](builtins.c) | `cd`, `exit`, `export`, `unset`, `jobs`, `fg`, `bg` e `wait` |
| [parse.h](parse.h), [parse.c](parse.c) | do texto de uma linha aos comandos, com a gramática no começo |
| [expand.h](expand.h), [expand.c](expand.c) | aspas e variáveis |
| [main.c](main.c) | as opções, o prompt e o laço que lê as linhas |
| [shell.h](shell.h), [support.h](support.h), [support.c](support.c) | o estado do shell, memória, mensagens e o `--trace` |
| [samples/](samples/) | uma lista de convidados, e um script que o `sh` também roda |
| [terminal.py](terminal.py), [demo.py](demo.py) | uma pessoa num terminal, interpretada pelo Python, e a sessão roteirizada do `./run ... demo` |
| [tests/](tests/) | os testes, e as linhas que são comparadas com o `sh` |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/unix-shell test     # compila, confere o formato e roda os testes
./run operating-systems/unix-shell run      # abre o shell; Ctrl-D sai
./run operating-systems/unix-shell run --trace -c 'sort samples/guests.txt | uniq'
./run operating-systems/unix-shell demo     # uma sessão roteirizada, sem entrada
./run operating-systems/unix-shell shell    # o bash na mesma imagem, onde build/conch roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O shell começa nesta pasta, e o que se digita nele é de
verdade: um `rm` ali apaga arquivos do clone. Dentro do contêiner não há mais nada da sua máquina, e não há rede.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make`; `clang-format` e Python 3.10 ou mais novo para os testes, onde o `/bin/sh` é o `dash` | `make && build/conch`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | `make && build/conch` |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows. Não se espera que o
`make test` passe no macOS, que não tem `/proc` e tem outro `sh`.

### Opções

| Comando | O que faz |
|---|---|
| `conch` | lê linhas da entrada padrão; num terminal, mostra um prompt e controla jobs |
| `conch ARQUIVO` | lê as linhas de um arquivo |
| `conch -c LINHA` | roda a linha |
| `--trace` | escreve cada chamada de sistema que começa, liga ou espera um processo |
| `--no-color` | sem cores no prompt; a variável `NO_COLOR` faz o mesmo |
| `--help` | as opções, e o que uma linha pode ter |

### Exemplo

O prompt mostra a pasta e, quando não é zero, o último status de saída.

```text
conch:party$ sort guests.txt | uniq | wc -l
3
conch:party$ hire-a-dj || echo 'Brutus will sing'
conch: 2: hire-a-dj: not found
Brutus will sing
conch:party$ cat missing.txt
cat: missing.txt: No such file or directory
conch:party [1]$ sh -c 'echo waiting for the cake; exec cat'
waiting for the cake
^C
conch:party [130]$ echo still here > out.txt; cat out.txt
still here
```

## O que uma linha pode ter

```text
program     = { sequence ( ";" | "&" | newline ) }        "&" deixa a sequência em segundo plano
sequence    = pipeline { ( "&&" | "||" ) pipeline }
pipeline    = command { "|" command }
command     = { word | redirection }                      pelo menos um
redirection = [ digit ] ( "<" | ">" | ">>" ) word  |  [ digit ] ( "<&" | ">&" ) digit
```

Uma palavra pode ter aspas `'simples'` e `"duplas"`, barras invertidas, e as variáveis `$NAME`, `${NAME}`, `$?`,
`$$` e `$!`; o valor de uma variável fora das aspas duplas é cortado nos espaços. `#` começa um comentário. Uma
linha continua na seguinte depois de uma barra invertida, dentro de aspas, e depois de `|`, `&&` e `||`.

**Recusados, com o status 2 e antes de qualquer parte da linha rodar:** padrões de nomes de arquivo (`*`, `?`,
`[...]`), o `~`, `$(...)`, crases e contas, `${NAME:-palavra}` e parentes, `$1`, `$@` e os outros parâmetros de
scripts, `NAME=valor` sem `export`, `if`, `for`, `while`, `until`, `case`, `!`, `{ }`, parênteses e funções, `<<`,
`<>`, `>|` e `>&-`. Os comandos embutidos que só o `sh` tem, como `read`, `set`, `trap` e `exec`, são recusados na
hora em que rodariam. O mesmo vale para uma variável fora das aspas duplas cujo valor tem um padrão, porque o `sh`
procuraria arquivos com ele.

**Aceitos, e não exatamente como no `sh`:**

- `echo`, `printf`, `test`, `pwd`, `kill` e `true` são os programas do sistema e não comandos embutidos. O `echo` do
  `dash` transforma `\n` num fim de linha, e o programa não; o `kill` não conhece `%1`.
- Toda variável está no ambiente, e as que o `sh` guarda para si, como `IFS` e `PS1`, não podem ser definidas.
- O `cd` segue os links: depois de `cd link`, o `$PWD` é a pasta para onde o link aponta. `CDPATH` não é usado.
- `fg` e `bg` só existem num terminal, e a lista do `jobs` tem um formato próprio.
- Um nome de comando vazio, `""`, é `not found`; o `dash` diz `Permission denied`. Os dois dão 127.

## O que cada recurso faz com processos e descritores

Um descritor é um número que um processo usa para algo aberto: 0 é a entrada dele, 1 a saída e 2 os erros. Um filho
feito pelo `fork` recebe cópias de todos, e o `execvp` troca o programa e os mantém. Tudo abaixo decorre desses dois
fatos. O [texto de conceitos](../notes/processes-and-descriptors.pt-BR.md) os explica desde o começo.

| Recurso | Passos |
|---|---|
| Um programa | `fork`; o filho chama `execvp`, e o shell, `waitpid`, que dá o status e deixa o sistema esquecer o filho |
| O status | o `waitpid` diz se o filho chamou `exit` ou se um sinal acabou com ele: `$?` é o número do `exit`, ou 128 mais o do sinal. Quando o `execvp` falha, o filho ainda existe, e termina com 127 (não achou) ou 126 (achou, e não roda) |
| `cd` e `exit` | rodam no shell. A pasta é de um processo: um filho que mudasse a sua própria pasta deixaria a do shell como estava. Num pipeline eles rodam num filho, como no `sh`, e `cd x \| cat` não move ninguém |
| `<`, `>` e `>>` | no filho, entre o `fork` e o `execvp`: o `open` dá um descritor novo, o `dup2` o copia por cima do 0 ou do 1, e o `close` descarta a primeira cópia. O programa não sabe que a saída dele é um arquivo |
| `2>&1` | `dup2(1, 2)`. Os redirecionamentos vão da esquerda para a direita, então `> arquivo 2>&1` manda os dois para o arquivo, e `2>&1 > arquivo`, só a saída |
| Um redirecionamento de um embutido | no próprio shell, que antes copia os descritores para números a partir de 10 e depois os põe de volta |
| `a \| b \| c` | para cada comando menos o último, o `pipe` faz duas pontas; o filho põe a de escrita no 1, e o filho seguinte, a de leitura no 0. O shell fecha as suas cópias assim que cada filho tem a dele |
| `a &` | o mesmo, sem o `waitpid` na hora. Antes de cada prompt, o shell pergunta pelos que terminaram, com `WNOHANG`, e assim nenhum zumbi fica. Num terminal, o segundo plano é outro grupo; num script, a entrada dele é o `/dev/null` e o Ctrl-C não acaba com ele |
| `a && b &` | um filho do shell continua como um shell, porque alguém tem de esperar o `a` antes do `b` |
| Ctrl-C | o terminal manda SIGINT ao grupo de processos que está no primeiro plano dele. Cada job recebe um grupo próprio com `setpgid`, e o terminal com `tcsetpgrp`; o shell o pega de volta depois do `waitpid`. No prompt, o shell trata o sinal e mostra um prompt novo |
| Ctrl-Z, `fg` e `bg` | o SIGTSTP para o grupo, o `waitpid` com `WUNTRACED` conta ao shell, e o SIGCONT o faz continuar, com o terminal ou sem ele |

O `--trace` mostra os passos enquanto acontecem. Cada linha começa com quem fez a chamada; o que processos diferentes
escrevem pode se misturar em outra ordem, e a ordem de cada um é sempre a mesma.

```text
$ build/conch --trace -c 'sort < guests.txt | head -n 1 > first.txt'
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
[process 2] open("first.txt", O_WRONLY | O_CREAT | O_TRUNC) gives 3
[process 2] dup2(3, 1), close(3)
[process 2] execvp("head")
[shell]     waitpid() says that process 1 exited with 0
[shell]     waitpid() says that process 2 exited with 0
```

Os dois `close(4)` são o que deixa o pipeline terminar. Quem lê recebe o fim do arquivo quando ninguém tem a ponta
de escrita aberta, e o shell é alguém: se ele ficasse com a sua cópia do descritor 4, o `head` não sentiria falta,
porque sai depois de uma linha, e um `cat` no lugar dele esperaria para sempre.

## Conceitos

- **`fork` e `execvp`.** Uma chamada copia o processo, a outra troca o programa de um processo. Entre as duas há um
  momento em que o filho ainda roda o código do shell, e é ali que todo redirecionamento acontece.
- **A lista de jobs.** Um job para cada pipeline, com o estado de cada processo. Toda espera passa pelo
  `waitpid(-1, ...)`, que aceita quem mudou, então um job que termina enquanto o shell espera outro não se perde.
- **Duas chamadas para um fato.** O pai e o filho chamam os dois `setpgid` e `tcsetpgrp`, porque ninguém sabe qual
  deles roda primeiro, e o programa não pode começar antes de o grupo dele ter o terminal.
- **Sinais na hora certa.** SIGINT e SIGCHLD ficam bloqueados e só chegam dentro do `pselect` e do `sigsuspend`, que
  abrem a porta e vão dormir num passo só. Um Ctrl-C entre o prompt e a espera se perderia de outro jeito.
- **A entrada é dividida.** O shell lê as linhas um caractere por vez, porque os programas que ele começa leem do mesmo
  lugar: o `cat` num script que vem de um pipe recebe as linhas depois da dele.

A explicação completa está em [processos, descritores e pipes](../notes/processes-and-descriptors.pt-BR.md).

## Testes

O `tests/run-tests.sh`, que o `make test` roda depois de compilar, confere:

- o formato dos fontes, com o `.clang-format` do repositório;
- o leitor da linha e a expansão das palavras sozinhos, em [tests/unit_tests.c](tests/unit_tests.c), com tudo o que é
  recusado;
- as mesmas linhas no `sh` (o `dash`, na imagem) e no `conch`, cada uma numa pasta nova com os mesmos arquivos: a
  saída, os erros, o status e os arquivos que sobram têm de ser iguais. [tests/same-as-sh.txt](tests/same-as-sh.txt)
  tem os casos, cada um com uma frase, e cada um roda como argumento, como arquivo e pela entrada padrão. Depois,
  300 scripts feitos a partir da gramática por um gerador com sementes fixas fazem o mesmo;
- os erros clássicos, em [tests/test_processes.py](tests/test_processes.py): um pipeline de 200 comandos com poucos
  descritores, descritores que ficam abertos no shell ou num filho, zumbis, um `fork` que falha, uma linha de um
  megabyte, um shell iniciado sem entrada padrão;
- uma sessão num pseudoterminal, em [tests/test_terminal.py](tests/test_terminal.py): Ctrl-C, Ctrl-Z e Ctrl-D com um
  programa em primeiro plano, em segundo plano e no prompt, e quem tem o terminal depois de cada um;
- as sessões mostradas neste arquivo e no texto de conceitos;
- a demonstração, que tem de ir até o fim.

Tudo, menos a demonstração e as sessões, roda os programas compilados com AddressSanitizer e UndefinedBehaviorSanitizer.
Nenhum teste espera um tempo fixo: cada um espera algo acontecer, e desiste depois de dois minutos.

```sh
./run operating-systems/unix-shell test
```

Uma falha na comparação mostra as linhas e um `diff` entre os dois shells.

## Limitações

- É uma parte da linguagem do `sh`, listada acima, e não um shell de login nem um substituto do `/bin/sh`.
- Não há histórico, nem edição além do que o terminal já faz sozinho, que é apagar.
- Num terminal, `> fifo` sem comando, ou com um comando embutido, espera dentro do shell até alguém abrir o outro
  lado, e o Ctrl-C não acaba com essa espera.
- Os modos do terminal de um programa parado, como um editor, não são guardados para o `fg`; o programa tem de
  defini-los de novo quando continua.
- Um script guarda os status dos jobs em segundo plano até terminar ou listá-los, então um que comece milhões deles
  usa cada vez mais memória.
- Os números dos sinais e algumas mensagens vêm do sistema, e os testes esperam os do Linux.

## Além do enunciado

- O `--trace`, que mostra cada chamada: `build/conch --trace -c 'sort samples/guests.txt | uniq'`.
- Jobs em segundo plano com `&`, e `jobs`, `fg`, `bg`, `wait` e Ctrl-Z, com o terminal passando de um grupo a outro.
- `&&`, `||`, `;`, comentários e linhas que continuam na seguinte.
- Variáveis do ambiente, com `export` e `unset`, e o mesmo corte nos espaços que o `sh` faz.
- Redirecionamento de qualquer descritor de 0 a 9, e `2>&1`.
- Scripts, como o [samples/party.sh](samples/party.sh): `cd samples && ../build/conch party.sh`.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- RITCHIE, D. M.; THOMPSON, K. The UNIX time-sharing system. Communications of the ACM, 17(7), 365–375, 1974.
- THE OPEN GROUP; IEEE. The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024): Shell Command Language, e as
  páginas das chamadas de sistema.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
