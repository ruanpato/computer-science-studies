[English](README.md) · **Português**

# Tabela hash distribuída ao estilo do Chord

Uma simulação de uma tabela hash espalhada por muitos nós sem ninguém no comando. Nós e chaves recebem lugares num
anel, cada nó conhece alguns outros, e isso basta para achar qualquer chave em poucos passos, também enquanto nós
entram, saem e falham. O programa desenha o anel, segue buscas, executa mudanças uma a uma ou aos milhares a partir de
uma semente, e mede como as chaves e os passos se espalham.

| | |
|---|---|
| Área | [Sistemas distribuídos](../README.pt-BR.md) |
| Linguagem e ferramentas | Go 1.27, só a biblioteca padrão; `gofmt`, `go vet`, `go test` |
| Roda em | `go` |

O trabalho é em Go, como o [broker](../pubsub-broker/README.pt-BR.md) da área. Os gráficos são SVG que o próprio
programa escreve, para que uma imagem só rode tudo.

## O que pede

Construir uma tabela hash distribuída segundo a ideia do Chord, como simulação:

- um anel de identificadores em que o hashing consistente põe os nós e as chaves;
- a busca pelo dono de uma chave com tabelas de dedos (*finger tables*), e uma contagem dos saltos;
- nós que entram, assumem as suas chaves e põem as tabelas de dedos em dia;
- nós que saem, e as rodadas de estabilização que consertam o anel;
- muitas buscas, entradas e saídas a partir de uma semente;
- gráficos das chaves de cada nó, e dos saltos contra o número de nós.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run distributed-systems/chord test                                              # gofmt, go vet e todos os testes
./run distributed-systems/chord demo                                              # nove cenas, sem entrada
./run distributed-systems/chord run ring                                          # desenha um anel pequeno
./run distributed-systems/chord run lookup --from capybara-0 snack-9              # uma busca, nó por nó
./run distributed-systems/chord run play join:teapot@40 get:snack-4 settle check  # mudanças, uma a uma
./run distributed-systems/chord run simulate                                      # 200 rodadas de mudanças
./run distributed-systems/chord run load --svg build/load.svg                     # as chaves de cada nó, e o gráfico
./run distributed-systems/chord run hops --svg build/hops.svg                     # os saltos, e o gráfico
./run distributed-systems/chord shell                                             # um terminal na imagem go
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Os gráficos ficam em `build/`, dentro desta pasta;
um navegador os abre.

### Nativo

Com o Go 1.27 ou mais novo, a partir desta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Go de [go.dev/dl](https://go.dev/dl/) ou do gerenciador de pacotes | `go test ./...`, `go run ./cmd/chord demo`, `go build -o build/chord ./cmd/chord` |
| macOS | Go de go.dev/dl ou do Homebrew (`brew install go`) | os comandos do Linux |
| Windows | Go de go.dev/dl ou `winget install GoLang.Go` | `go test ./...`, `go run ./cmd/chord demo`, `go build -o build\chord.exe ./cmd/chord` |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Comandos

```text
ring              desenha um anel pequeno, com o dono de cada chave
fingers NÓ        a tabela de dedos de um nó, com cada entrada explicada
lookup CHAVE      o caminho de uma busca, nó por nó
play EVENTO...    entradas, despedidas, falhas e rodadas, uma a uma
simulate          muitas mudanças e buscas a partir de uma semente
load              como as chaves se espalham pelos nós, também com nós virtuais (--svg ARQUIVO: um gráfico)
hops              quantos nós uma busca consulta conforme a rede cresce (--svg ARQUIVO: um gráfico)
```

Um nó é dado pelo nome ou pelo lugar. Os eventos de `play` são `join:NOME`, `join:NOME@LUGAR`, `leave:NÓ`, `fail:NÓ`,
`get:CHAVE`, `get:CHAVE@NÓ`, `round`, `settle`, `show` e `check`. `--nodes`, `--keys`, `--bits`, `--successors`,
`--copies` e `--seed` descrevem a rede, e `COMANDO --help` lista as opções. O status de saída é 1 quando uma rede que
devia estar em repouso não está certa, e 2 depois de um engano. As cores se desligam com `--no-color` ou com a
variável `NO_COLOR`.

### Exemplo

```text
$ chord lookup --from capybara-0 snack-9
  capybara-0 (44) looks for the place 33
  capybara-0 (44)        its nearest node before 33 is otter-0 (12), finger 5
  otter-0 (12)           its nearest node before 33 is wombat-0 (23), finger 0
  wombat-0 (23)          its successor is tapir-0 (42), and 33 is between the two
  ✔ it is at tapir-0 (42), after 3 hops and 0 questions to nodes that are gone
```

## Conceitos

### Hashing consistente

Os primeiros bits do SHA-1 de um nome são o lugar dele num anel de $2^m$ lugares. Uma chave pertence ao seu sucessor,
o primeiro nó no lugar dela ou depois dele, no sentido horário. Este é o `chord ring`, com 64 lugares e oito nós:

```text
                                    1
                                          3
                           · · ·  · ● · ●
                    · · ·                  · · ·
                 ··               0              ··
               ·                                    ·    10
            · ·                                      ● ·    12
           ·                                            ●
          ··                                            ··
          ·                                              ·
          ·                                               ·
          ·                                              ·
          ··                                            ··
           ●                                            ·
      44    ● ●                                      · ·
       4342    ·                                    ●
                 ··                              ··     23
                    · · ·                  · · ·
                           · · ·  · · · ·
```

Uma chave em 33 pertence ao nó 42, e uma em 54 ao nó 1, depois do 0. Quando um nó entra ou sai, só se movem as chaves
entre ele e o nó anterior, $1/n$ delas em média. Com `hash mod n`, quase todas se moveriam.

### A busca

O dedo $i$ do nó $x$ é o sucessor de $x + 2^i$. Um nó que não conhece o dono manda quem pergunta ao nó que ele conhece
mais perto da chave, e antes dela. Pelo menos metade da distância some a cada passo, então uma busca leva $O(\log n)$
deles. Estes são os passos do exemplo acima:

```mermaid
flowchart LR
    C["capybara-0 (44)<br/>faltam 53 lugares"] -->|"dedo 5"| O["otter-0 (12)<br/>faltam 21"]
    O -->|"dedo 0"| W["wombat-0 (23)<br/>faltam 10"]
    W -->|"33 está em (23, 42]"| T["tapir-0 (42)<br/>o dono"]
```

A busca é iterativa: o nó que procura pergunta ele mesmo a cada um do caminho. Um nó que não responde fica anotado, e
o anterior a ele é consultado de novo, para indicar outro.

### Entrar e sair

Um nó que entra procura o próprio lugar, pega as suas chaves do sucessor na mesma hora e constrói os seus dedos. Os
outros ficam sabendo em rodadas: cada nó pergunta ao seu sucessor quem vem antes dele, apresenta-se e procura os seus
dedos de novo. Um nó que sai entrega as chaves; um que falha não entrega, e a lista de sucessores e as cópias das
chaves compensam isso. Enquanto não passa uma rodada, uma busca pode ter de dar um passo para trás, do sucessor a
alguém que acabou de entrar.

A explicação completa, com as demonstrações e os exemplos resolvidos, está em [Hashing consistente e
Chord](../notes/consistent-hashing-and-chord.pt-BR.md).

## O que ele mede

**As chaves de cada nó**, com `chord load`: 100.000 chaves em 100 nós. Cada lugar é um nó virtual.

| Lugares por nó | Menor | Mediana | Maior | Maior ÷ média | Desvio ÷ média |
|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 822 | 3785 | 3,79 | 0,83 |
| 8 | 296 | 914 | 2139 | 2,14 | 0,38 |
| 64 | 685 | 985 | 1485 | 1,49 | 0,15 |

Com um lugar, os arcos entre vizinhos têm comprimentos muito diferentes. O desvio diminui com a raiz quadrada do
número de lugares.

**Os saltos**, com `chord hops`: 20.000 buscas em cada rede. Um salto é um nó consultado, o dono entre eles.

| Nós | Média | $\frac{1}{2} \log_2 n$ | 99 % das buscas | Maior |
|---:|---:|---:|---:|---:|
| 16 | 2,40 | 2 | 4 | 4 |
| 64 | 3,56 | 3 | 5 | 6 |
| 256 | 4,57 | 4 | 7 | 8 |
| 1024 | 5,56 | 5 | 9 | 10 |
| 4096 | 6,62 | 6 | 10 | 12 |

**Uma rede movimentada**, com `chord simulate`: cerca de 100 nós, 2000 chaves e 200 rodadas. Em cada rodada dois nós
entram, um se despede, um falha, e 50 buscas passam antes da manutenção.

| | Dono certo | Chaves perdidas |
|---|---:|---:|
| três cópias de cada chave | 100,0 % | 0 |
| sem cópias (`--copies 1`) | 100,0 % | 1778 |
| quatro falhas por rodada, duas cópias (`--fails 4 --joins 5 --copies 2`) | 99,2 % ou mais em cada bloco de 20 rodadas | 520 |

Os números vêm da semente 1, e o mesmo comando os dá de novo.

## Testes

```sh
./run distributed-systems/chord test
```

- **O anel inteiro como referência** ([chord_test.go](chord_test.go)): `Ring` tem a lista de todos os nós, que nenhum
  nó tem. Em redes de 1 a 40 nós, em anéis de 6 a 63 bits, as buscas dão o dono que uma procura na lista dá, e nenhum
  passo volta nem vai longe demais. `Check` compara com a lista tudo o que cada nó sabe: sucessores, predecessor,
  dedos, chaves e cópias.
- **Mudanças sem uma rodada no meio:** nós que entram um depois do outro, também em lugares vizinhos, e depois de cada
  um toda chave tem de ser achada; e entradas e despedidas em qualquer ordem, em que nenhuma chave pode se perder.
- **Falhas:** com três cópias, pares de vizinhos que falham no mesmo momento, até sobrarem quatro nós. Com duas cópias,
  uma falha logo depois de um vizinho entrar ou se despedir, e uma falha por rodada até sobrar um só nó. E 60 histórias
  aleatórias com entradas, despedidas e falhas, depois das quais `Check` não pode achar nada.
- **Casos extremos:** um anel com um nó, um anel cheio, lugares que passam pelo 0, dois nós no mesmo lugar, chaves no
  mesmo lugar, o último nó que sai.
- **Crescimento:** a média de saltos de 16 a 4096 nós é metade do logaritmo e um pouco mais, e cresce um quando a rede
  cresce quatro vezes.
- **Um exemplo da literatura:** os dez nós do artigo sobre o Chord, com a tabela de dedos e a busca dele.
- **A mesma semente:** uma simulação e a demonstração inteira dão o mesmo resultado duas vezes.
- **Comandos e gráficos** ([internal/cli](internal/cli/cli_test.go), [internal/chart](internal/chart/chart_test.go)).

Um teste aleatório que falha imprime a semente. O de entradas e despedidas imprime também os vizinhos e as chaves de
cada nó nos últimos estados.

## Limitações

- Os nós são valores em um só processo. Uma pergunta tem a resposta na hora, e cada nó faz a manutenção sem ninguém no
  meio, então as corridas de uma rede de verdade não acontecem aqui. A [rede
  simulada](../logical-clocks/README.pt-BR.md) da área tem mensagens que levam tempo.
- Um anel pode se quebrar quando um nó perde a lista inteira de sucessores entre duas rodadas, quatro nós por padrão. Num
  anel de dois ou três nós, basta uma falha junto de uma entrada. Dois anéis não se encontram de novo.
- Um valor que muda pode voltar antigo: as cópias não têm versões. O [armazenamento
  replicado](../replicated-store/README.pt-BR.md) as tem. As chaves nunca são apagadas.
- Uma chave cujos detentores somem todos entre duas rodadas está perdida, e o `simulate` diz quantas.
- O `load` mede nós virtuais na lista de todos os nós. Nos outros comandos, cada nó tem um lugar.
- No `simulate`, a manutenção procura todos os dedos em todas as rodadas, o que é mais do que um sistema de verdade
  faria.
- Um nó pode escolher qualquer lugar livre, e acreditam em tudo o que ele diz.

## Além do enunciado

- **Nós virtuais** e o efeito deles na carga: `chord load --virtual 1,8,64`.
- **Listas de sucessores e cópias das chaves,** para que nós possam falhar sem uma palavra: `chord play fail:otter-0
  settle check`, e `chord simulate --copies 1` para ver o que acontece sem as cópias.
- **Uma linguagem de eventos** para montar qualquer situação e ver o que cada nó sabe, com um `!` no que está
  desatualizado: `chord play`.
- **Uma conferência de tudo o que cada nó sabe,** depois de cada simulação.
- **Gráficos sem biblioteca,** com dicas ao passar o mouse, para temas claro e escuro: `--svg`.

## Referências

- STOICA, I. et al. Chord: a scalable peer-to-peer lookup protocol for Internet applications. IEEE/ACM Transactions on
  Networking, 11(1), 2003. DOI 10.1109/TNET.2002.808407.
- STOICA, I. et al. Chord: a scalable peer-to-peer lookup service for Internet applications. Proceedings of SIGCOMM,
  2001. DOI 10.1145/383059.383071.
- KARGER, D. et al. Consistent hashing and random trees. Proceedings of the 29th ACM Symposium on Theory of Computing,
  1997. DOI 10.1145/258533.258660.
- ZAVE, P. Reasoning about identifier spaces: how to make Chord correct. IEEE Transactions on Software Engineering,
  43(12), 2017. DOI 10.1109/TSE.2017.2655056.
- National Institute of Standards and Technology. Secure hash standard. FIPS 180-4, 2015. DOI 10.6028/NIST.FIPS.180-4.
- COULOURIS, G.; DOLLIMORE, J.; KINDBERG, T. Sistemas distribuídos: conceitos e projeto. 4. ed. Bookman, 2007.

Onde e quando cada entrada foi conferida está nas [referências de sistemas
distribuídos](../../docs/references/distributed-systems.md).
