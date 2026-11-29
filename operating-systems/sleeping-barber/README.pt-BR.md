[English](README.md) · **Português**

# O barbeiro dorminhoco

Uma barbearia com um barbeiro e algumas cadeiras de espera. O barbeiro dorme enquanto não há ninguém; um
cliente que chega acorda o barbeiro ou senta para esperar, e vai embora se todas as cadeiras estão
ocupadas. O programa toca a barbearia com threads e semáforos e imprime a espera média.

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (GNU C11), threads e semáforos POSIX, GCC, Make, Valgrind (Helgrind), clang-format |
| Roda em | `c-cpp` |

## O que pede

O barbeiro e cada cliente são threads. O barbeiro tem de dormir quando não há cliente, sem ficar girando
num laço, e acordar quando um chega; um cliente tem de ver se há cadeira livre e ocupá-la num passo só, para
que dois clientes nunca peguem a mesma cadeira; e o barbeiro e o cliente têm de se encontrar a cada corte.

- o número de cadeiras e de clientes vem da linha de comando, com mais clientes do que cadeiras;
- um cliente chega a cada 100 ms, e cada corte leva um tempo sorteado de 0 a 400 ms;
- cada cliente espera e é atendido, ou vai embora porque as cadeiras estão cheias;
- no fim o programa imprime o tempo médio de espera de um cliente e quantos tiveram de ir embora.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/sleeping-barber test       # compila, confere o formato e roda as conferências
./run operating-systems/sleeping-barber run 4 10   # 4 cadeiras e 10 clientes
./run operating-systems/sleeping-barber shell      # abre um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes; `valgrind` e `clang-format` para os testes | `make && build/sleeping_barber 4 10`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | não deve funcionar: o macOS não implementa os semáforos POSIX sem nome (`sem_init`) |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

Duas cadeiras e seis clientes:

```text
$ build/sleeping_barber 2 6
Customer[pid = 131396710606528] is waiting.
Available seats: 1
Customer[pid = 131396702213824] is waiting.
Available seats: 0
A Customer left.
Customer was served.
Customer[pid = 131396710606528] is being served.
Customer was served.
Customer[pid = 131396702213824] is being served.
Customer[pid = 131396685428416] is waiting.
Available seats: 1
Customer[pid = 131396605572800] is waiting.
Available seats: 0
Customer was served.
Customer[pid = 131396685428416] is being served.
Customer was served.
Customer[pid = 131396605572800] is being served.
Customer was served.

------------------------------------------------
Average customers' waiting time: 227.200000 ms.
Number of customers that were forced to leave: 1
```

Os cortes levam tempos sorteados, então quem senta, quem vai embora e a média mudam de uma execução para
outra; o barbeiro e o cliente imprimem quase no mesmo instante, em qualquer ordem.

## Conceitos

- **Contar os clientes com um semáforo.** O `customer_ready` começa em 0 e cada cliente que senta o libera,
  então a contagem dele é o número de clientes esperando. O barbeiro chama `sem_wait` nele: sem cliente a
  contagem é 0 e o barbeiro dorme dentro do `sem_wait`, sem usar o processador.
- **O encontro para o corte.** O barbeiro libera o `barber_ready` quando desocupa uma cadeira, e o cliente
  espera nele, então cada cliente é chamado pelo barbeiro uma vez.
- **Um semáforo como trava.** O `seats_lock` começa em 1 e é pego em volta de toda leitura e escrita das
  cadeiras livres e dos contadores, o que faz de "há cadeira? então ocupe" um passo só.

A explicação completa, com um diagrama da barbearia, está em
[sincronizar threads](../notes/synchronisation.pt-BR.md#o-barbeiro-dorminhoco).

## Testes

O `tests/run-tests.sh`, que o `make test` roda, compara com `tests/expected/`:

- `build-sleeping_barber`: a compilação com `gcc -std=gnu11 -Wall -Wextra -Wpedantic` não imprime nenhum
  aviso;
- `format`: o arquivo segue o `.clang-format` do repositório;
- `barber`: quatro cadeiras e dez clientes; como quem senta depende dos cortes sorteados, a conferência conta
  os tipos de linha: todo cliente sentou ou foi embora, todos que sentaram foram atendidos e a contagem
  impressa dos que foram embora confere;
- `barber-helgrind`: a mesma barbearia no Helgrind, o detector de erros de threads do Valgrind, sem nenhuma
  possível condição de corrida;
- `barber-same-count` e `barber-one-argument`: as mensagens para tantas cadeiras quanto clientes e para um
  argumento faltando.

```sh
./run operating-systems/sleeping-barber test
```

Uma conferência que falha imprime a diferença entre o arquivo esperado e o que o programa imprimiu.

## Limitações

- A soma das esperas fica num `time_t`, então cada espera é cortada em milissegundos inteiros.
- Ele recusa tantas cadeiras quanto clientes, ou mais, e termina com código de saída 0 depois da mensagem.
- Com zero cadeiras todo cliente vai embora e o barbeiro espera um cliente para sempre.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- TANENBAUM, A. S.; WOODHULL, A. S. Sistemas operacionais: projeto e implementação. 3. ed. Bookman, 2008.
- The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024), for each POSIX call.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
