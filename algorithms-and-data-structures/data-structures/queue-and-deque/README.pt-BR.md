[English](README.md) · **Português**

# Fila e deque

Uma fila e uma fila de duas pontas sobre o mesmo vetor circular, que dá a volta no próprio fim e dobra de tamanho
quando enche, e um programa de comandos que desenha o vetor depois de cada operação.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `circular_array.h`, `circular_array.c` | O vetor por trás das duas estruturas: itens de qualquer tamanho, postos e tirados em qualquer ponta, com crescimento automático. |
| `queue.h`, `queue.c` | A fila: enfileirar, desenfileirar, espiar e contar. |
| `deque.h`, `deque.c` | O deque: pôr, tirar e espiar na frente e atrás, e contar. |
| `queues.c` | Um programa com uma fila e um deque de nomes, mudados por comandos. |

Cada cabeçalho diz o que as suas funções fazem, o que devolvem e quanto custam.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/data-structures test     # compila e testa a área
./run algorithms-and-data-structures/data-structures demo     # toca as sessões roteirizadas, sem entrada
./run algorithms-and-data-structures/data-structures shell    # um terminal na imagem
```

Nesse terminal, `make build/queue-and-deque/queues && build/queue-and-deque/queues` abre o programa, e `help` lista
os comandos dele. No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/queue-and-deque/queues && build/queue-and-deque/queues` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/queue-and-deque/queues && build/queue-and-deque/queues` |
| Windows | WSL, com os requisitos do Linux | `make build/queue-and-deque/queues && build/queue-and-deque/queues` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Parte da sessão gravada no teste `queue-wraps-and-grows`, depois que Duck, Moose e Yeti entraram:

```text
$ make -s build/queue-and-deque/queues && build/queue-and-deque/queues < tests/queue-and-deque/queues/queue-wraps-and-grows.in
> dequeue
Duck left.
queue: 2 of 4 slots in use
  slot   0       1       2       3
       +-------+-------+-------+-------+
       |       | Moose | Yeti  |       |
       +-------+-------+-------+-------+
                 front   back
  order  Moose, Yeti
> enqueue Gnome Kraken
queue: 4 of 4 slots in use
  slot   0        1        2        3
       +--------+--------+--------+--------+
       | Kraken | Moose  | Yeti   | Gnome  |
       +--------+--------+--------+--------+
         back     front
  order  Moose, Yeti, Gnome, Kraken
> enqueue Bigfoot
The array was full: Bigfoot made it grow from 4 to 8 slots, and 4 names were copied.
```

`--no-color` e a variável `NO_COLOR` desligam as cores.

## Conceitos

Uma fila devolve os itens na ordem em que eles chegaram, e um vetor que deslocasse todo mundo para a frente a cada
remoção levaria $\Theta(n)$ para isso. Um vetor circular move a frente em vez dos itens. Ele guarda a casa do
primeiro item, `head`, e o número de itens, `count`, e o item da posição $i$ está na casa

$$
(\text{head} + i) \bmod \text{capacidade},
$$

então a fileira continua na casa 0 depois da última. Tirar o primeiro item avança `head` uma casa; pôr um item
antes dele, como faz um deque, volta `head` uma casa.

```mermaid
flowchart LR
    subgraph slots ["capacidade 4, head 1, count 4"]
        s0["casa 0: Kraken (posição 3)"] --- s1["casa 1: Moose (posição 0)"] --- s2["casa 2: Yeti (posição 1)"] --- s3["casa 3: Gnome (posição 2)"]
    end
    s3 -->|"depois da última casa"| s0
```

Quando o vetor está cheio, a próxima inserção copia os itens, em ordem a partir da casa 0, para um vetor com o dobro
do tamanho.

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| `queue_enqueue`, `deque_push_front`, `deque_push_back` | $\Theta(1)$ | $\Theta(1)$ amortizado | $\Theta(n)$, quando o vetor cresce | $\Theta(n)$ quando cresce |
| `queue_dequeue`, `deque_pop_front`, `deque_pop_back` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `queue_peek`, `deque_peek_front`, `deque_peek_back` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| `queue_count`, `deque_count` | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |

$n$ é o número de itens. Inserir $n$ itens numa estrutura vazia copia menos de $2n$ itens em todos os crescimentos
juntos, e é daí que vem o $\Theta(1)$ amortizado.

A explicação completa está em [Filas e heaps](../../notes/queues-and-heaps.pt-BR.md).

## Testes

[tests/queue_and_deque_test.c](tests/queue_and_deque_test.c) tem os testes de unidade, que o `make test` também roda
no Valgrind. Uma falha mostra o arquivo, a linha e a condição que era falsa.

- Os casos vazio, com um item, cheio e com a volta no fim do vetor; o crescimento com os itens em dois trechos;
  itens de 112 bytes.
- 20.000 operações aleatórias numa fila e num deque, para cada uma de cinco sementes fixas, comparadas depois de cada
  operação com um vetor simples que desloca os itens.
- Uma alocação que falha: a inserção devolve `false` e os itens ficam como estavam. Os testes são compilados com o
  `malloc` trocado pelo de [tests/check_malloc.c](../tests/check_malloc.c), em que a memória pode acabar.

As sessões gravadas em `tests/queue-and-deque/` rodam o programa e comparam o que ele imprime, como descreve o
[README da área](../README.pt-BR.md#testes):

- `queues/queue-wraps-and-grows`: a fila dá a volta no fim do vetor e depois o faz dobrar.
- `queues/deque-both-ends`: nomes entram e saem pelas duas pontas do deque.
- `queues/wrong-commands`: um comando que não existe, um nome comprido demais, uma linha comprida demais e uma fila
  vazia recebem uma explicação, e o programa continua.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- O vetor cresce e nunca encolhe; só `queue_free` e `deque_free` devolvem a memória dele.
- O tamanho do item é dado quando a estrutura começa, e o compilador não confere o tipo do que entra e sai.
- O item dado a uma inserção não pode estar dentro da própria estrutura, porque o vetor pode mudar de lugar.
- Nada protege as estruturas de duas threads ao mesmo tempo.
- O desenho põe todas as casas numa linha só, então o terminal a quebra quando o vetor é grande.

## Além do enunciado

- Um programa que desenha o vetor circular depois de cada operação: `build/queue-and-deque/queues`, ou o comando
  `demo`.
- Itens de qualquer tamanho: as estruturas os copiam para dentro e para fora, e servem para nomes,
  números e registros. As visitas nível por nível da [árvore rubro-negra](../red-black-tree/README.pt-BR.md) e da
  [árvore B](../b-tree/README.pt-BR.md) guardam os nós delas nesta fila.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
