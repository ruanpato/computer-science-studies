[English](README.md) · **Português**

# Simulador de memória cache

Um simulador de uma memória principal e de uma cache na frente dela, cujo tamanho, tamanho de bloco,
mapeamento, política de substituição e política de escrita são escolhidos na linha de comando. Ele
reproduz traços de acessos à memória, como os que o RARS grava para os programas RISC-V deste
repositório e para os programas que o [compilador de Tatu](../../compilers/back-end/README.pt-BR.md) gera, conta acertos e faltas, diz por que cada falta aconteceu e mostra as linhas de cada
conjunto com o bit de validade, o bit de sujeira, a tag e o contador da política.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.10 ou mais novo, só a biblioteca padrão; ruff |
| Roda em | `python` |

Ele é em Python, como o [pipeline de cinco estágios](../pipeline-simulator/README.pt-BR.md) desta área, que importa
o pacote `cachesim` e manda os seus acessos à memória para duas destas caches, uma de instruções e uma de dados.

## O que pede

Construir um modelo da memória principal e de uma cache cuja organização é um parâmetro, e usá-lo para
reproduzir execuções gravadas de programas:

- memória principal, blocos, conjuntos e linhas com tamanhos configuráveis;
- mapeamento direto, associativo por conjunto e totalmente associativo;
- as políticas de substituição LRU (a padrão), FIFO, MRU, LFU e aleatória;
- write-back e write-through;
- o número de acessos, acertos e faltas, em números absolutos e em porcentagens;
- o conteúdo da cache conjunto a conjunto: bit de validade, bit de sujeira, tag e o contador da política;
- traços de acesso lidos de um arquivo, para que execuções gravadas possam ser reproduzidas.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [cachesim/config.py](cachesim/config.py) | `CacheConfig`: a geometria e as políticas, e a divisão de um endereço em tag, índice e deslocamento |
| [cachesim/memory.py](cachesim/memory.py) | `MainMemory`: bytes lidos e escritos um bloco por vez |
| [cachesim/policies.py](cachesim/policies.py) | as cinco políticas de substituição e os seus contadores |
| [cachesim/cache.py](cachesim/cache.py) | `Cache`: busca, carga, despejo, write-back e write-through, estatísticas e a causa de cada falta |
| [cachesim/trace.py](cachesim/trace.py) | lê e escreve traços |
| [cachesim/view.py](cachesim/view.py), [cachesim/cli.py](cachesim/cli.py) | as tabelas e a linha de comando |
| [traces/](traces/README.pt-BR.md) | o formato dos traços, traços de exemplo e os programas RISC-V de onde foram gravados; um trabalho à parte |
| [tests/](tests/) | testes de unidade, traços resolvidos à mão, um modelo com listas para comparação e as execuções de ponta a ponta |
| [demo.sh](demo.sh) | a sessão roteirizada do `./run ... demo` |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-organization/cache-simulator test    # formato, lint, testes de unidade e de ponta a ponta
./run computer-organization/cache-simulator run run traces/snack-drawer.trace
./run computer-organization/cache-simulator demo    # uma sessão roteirizada, sem entrada
./run computer-organization/cache-simulator shell   # um shell onde python -m cachesim roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `./run <pasta> run` inicia
`python -m cachesim` e acrescenta os próprios argumentos, daí os dois `run` acima; os caminhos são
relativos a esta pasta.

### Nativo

Nesta pasta, com Python 3.10 ou mais novo e nada mais instalado:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3.10+ | `python3 -m cachesim run traces/snack-drawer.trace` |
| macOS | Python 3.10+ | `python3 -m cachesim run traces/snack-drawer.trace` |
| Windows | Python 3.10+ | `py -m cachesim run traces/snack-drawer.trace` |

`python3 -m unittest discover -s tests` roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e
também precisa do ruff. Os comandos foram conferidos no container, e o simulador e os testes de unidade
também com Python 3.12 no Windows, por meio de `uv run --no-project python`.

### Comandos

| Comando | O que faz |
|---|---|
| `run TRAÇO` | reproduz o traço e imprime as estatísticas, o tráfego com a memória e o conteúdo da cache |
| `step TRAÇO` | reproduz um acesso por vez: os campos do endereço, o resultado e o conjunto depois dele |
| `compare TRAÇO` | a taxa de acerto de cada política para cada número de vias, com um tamanho de cache |
| `explain ENDEREÇO` | divide um endereço em tag, índice e deslocamento e diz para onde o bloco dele pode ir |

| Opção | Significado | Padrão |
|---|---|---|
| `--cache-size TAMANHO` | bytes de dados na cache: `256`, `4KiB` | 1 KiB |
| `--block-size TAMANHO` | bytes por bloco, uma potência de dois | 16 |
| `--mapping` | `direct`, `set-associative` ou `fully-associative` | set-associative |
| `--ways N` | linhas por conjunto de uma cache associativa por conjunto | 4 |
| `--policy` | `lru`, `fifo`, `mru`, `lfu` ou `random` | lru |
| `--write` | `write-back` ou `write-through` | write-back |
| `--write-allocate`, `--no-write-allocate` | se uma falta de escrita traz o bloco para a cache | aloca só com write-back |
| `--memory-size TAMANHO` | bytes de memória principal, uma potência de dois | 4 GiB (endereços de 32 bits) |
| `--seed N` | semente da política aleatória | 1 |
| `--skip-fetches` | reproduz só os acessos a dados (`R` e `W`) | desligado |
| `--sets used\|all\|none` | `run`: quais conjuntos mostrar | used |
| `--flush` | `run`: escreve de volta as linhas sujas no fim | desligado |
| `--miss-penalty`, `--hit-time` | `run`: ciclos para o tempo médio de acesso | não mostrado; 1 |
| `--limit`, `--animate`, `--delay` | `step`: quantos acessos, redesenhar a tela, pausa | todos; desligado; Enter |
| `--no-color` | sem cores; a variável `NO_COLOR` faz o mesmo | cores num terminal |

### Exemplo

```text
$ python -m cachesim run traces/ping-pong.trace --cache-size 64 --ways 2 --sets all
Cache: 64 B, 16-byte blocks, 2-way set-associative: 2 sets of 2 lines
Policies: LRU replacement, write-back with write-allocate
Address: 32 bits = tag 27 | index 1 | offset 4, in a main memory of 4 GiB
Trace: traces/ping-pong.trace, 16 accesses

Accesses
  access       count  hits  misses  hit rate  miss rate
  fetches (I)      0     0       0         -          -
  reads (R)       16    12       4   75.00 %    25.00 %
  writes (W)       0     0       0         -          -
  total           16    12       4   75.00 %    25.00 %

Misses by cause
  cause       misses     share
  compulsory       4  100.00 %
  capacity         0    0.00 %
  conflict         0    0.00 %

Main memory traffic
  what                 count  bytes
  blocks read              4     64
  blocks written back      0      0
  words written            0      0
  lines evicted            0      -
  dirty lines left         0      -

Cache contents (LRU: age 0 is the line used last; the oldest leaves first)
  set  way  V  D  tag        block       age
    0    0  1  0  0x0000100  0x00002000    1
         1  1  0  0x0000102  0x00002040    0
    1    0  1  0  0x0000100  0x00002010    1
         1  1  0  0x0000102  0x00002050    0
```

Com `--mapping direct` o mesmo traço dá falta nos 16 acessos: os dois livros ficam exatamente a uma cache de
distância.

### Usando a partir do Python

O [simulador de pipeline](../pipeline-simulator/README.pt-BR.md), ou qualquer outro programa, pode comandar a cache
diretamente:

```python
from cachesim import Cache, CacheConfig

cache = Cache(CacheConfig.build(cache_size=256, block_size=16, ways=2, replacement="fifo"))
cache.memory.poke(0x10010000, (42).to_bytes(4, "little"))  # data in memory before the run
result = cache.access("R", 0x10010000, 4)  # or "I", or "W" with data=...
print(result.hit, result.set_index, result.miss_cause, result.data)
# False 0 compulsory b'*\x00\x00\x00'
print(cache.stats.hit_rate)  # 0.0
```

## Conceitos

- **O endereço.** Com blocos de $B$ bytes, $S$ conjuntos e $A$ bits de endereço, os $\log_2 B$ bits de
  baixo são o deslocamento dentro do bloco, os $\log_2 S$ bits seguintes são o índice do conjunto e os
  $A - \log_2 S - \log_2 B$ bits restantes são a tag que uma linha guarda para dizer qual bloco tem.
- **Mapeamento.** Uma cache de $L$ linhas com $W$ vias tem $S = L / W$ conjuntos. O mapeamento direto é
  $W = 1$: cada bloco tem uma linha possível. O totalmente associativo é $W = L$: qualquer linha. Entre os
  dois, um bloco pode ir para qualquer uma das $W$ linhas do seu conjunto.
- **Substituição.** Quando o conjunto está cheio, a LRU despeja a linha usada há mais tempo, a FIFO a que
  entrou primeiro, a MRU a usada por último, a LFU a menos usada desde que entrou, e a aleatória qualquer uma.
- **Escritas.** O write-back marca a linha como suja e escreve o bloco na memória só quando ele sai; o
  write-through manda cada escrita para a memória. A alocação na escrita traz o bloco numa falta de escrita.
- **Faltas.** Uma falta é compulsória quando o bloco nunca esteve na cache, de capacidade quando até uma
  cache LRU totalmente associativa do mesmo tamanho o teria perdido, e de conflito nos outros casos.
- **Tempo médio de acesso.** $T = t_{\text{acerto}} + m \cdot t_{\text{penalidade}}$, onde $m$ é a taxa de falta.

A explicação completa está em [memória cache](../notes/cache-memory.pt-BR.md). O
[simulador de substituição de páginas](../../operating-systems/page-replacement/README.pt-BR.md) aplica a mesma ideia de
política por parâmetro um nível abaixo, às páginas da memória virtual, e lê os traços deste; o
[simulador de escalonamento da CPU](../../operating-systems/cpu-scheduling/README.pt-BR.md) faz isso para decidir qual
processo roda em seguida.

## Testes

O `tests/run-tests.sh` roda, nesta ordem:

- `ruff format --check` e `ruff check` em todos os fontes;
- os testes de unidade de `tests/test_*.py`, com `python -m unittest`: a configuração e a divisão do
  endereço, o leitor de traços, a própria cache e traços pequenos cujos acertos, faltas, write-backs e
  causas de falta foram resolvidos à mão, acesso por acesso, nos comentários de
  [tests/test_cache.py](tests/test_cache.py) (entre eles a FIFO com mais faltas com quatro linhas do que
  com três);
- a comparação com [tests/reference.py](tests/reference.py), um segundo modelo que guarda cada conjunto
  como uma lista do Python: para cada mapeamento, política e política de escrita, um traço de 1500
  acessos com semente fixa e os dois traços RISC-V gravados têm de dar o mesmo acerto ou falta em cada
  acesso e o mesmo tráfego com a memória;
- propriedades de execuções inteiras: acertos e faltas somam o total, uma cache LRU totalmente
  associativa maior nunca tem mais faltas, e as faltas compulsórias são os blocos distintos;
- execuções de ponta a ponta da linha de comando, cada uma com uma frase que diz o que mostra,
  comparadas com `tests/expected/`, incluindo os erros;
- a demonstração, que tem de tocar até o fim.

```sh
./run computer-organization/cache-simulator test
```

Uma comparação que falha diz o primeiro acesso em que os dois modelos discordam. `sh tests/run-tests.sh
--record` escreve os arquivos esperados de novo depois de uma mudança intencional.

## Limitações

- Um acesso tem de caber num bloco; um que passa do fim de um bloco é recusado com um erro em vez de ser
  dividido em dois.
- Há um nível de cache, compartilhado por instruções e dados; `--skip-fetches` deixa as buscas de fora,
  mas não há uma cache de instruções separada nem um segundo nível.
- O tempo só é modelado pelo tempo médio de acesso; não há latência por acesso, buffer de escrita nem
  pré-busca.
- Uma escrita num traço não traz valor, então os bytes da cache e da memória só mudam quando a
  interface em Python escreve dados.
- A LFU conta os usos desde que o bloco entrou e desempata pela LRU; existem outras definições.
- Com uma política que não é a LRU, as faltas de conflito incluem também as faltas causadas pela própria
  política, já que a referência para as faltas de capacidade é uma cache LRU.

## Além do enunciado

- Causas das faltas (compulsória, de capacidade e de conflito) em cada execução: `python -m cachesim run traces/ping-pong.trace --cache-size 64 --mapping direct`.
- Uma tabela que compara a taxa de acerto de cada política e número de vias para o mesmo traço:
  `python -m cachesim compare traces/matrix-rows.trace --cache-size 256 --skip-fetches`.
- Um modo passo a passo que mostra cada acesso e o seu conjunto, e num terminal uma visão animada da
  cache inteira: `python -m cachesim step traces/snack-drawer.trace --cache-size 64 --ways 2 --animate`
  (Enter avança, `q` sai; `--delay 0.5` toca sozinho).
- Uma explicação da divisão do endereço: `python -m cachesim explain 0x10010044 --ways 2`.
- A memória principal guarda bytes de verdade: pela interface em Python, uma cache write-back deixa a
  memória desatualizada até a linha suja sair, o que os testes de unidade conferem.
- O tráfego com a memória em blocos e em bytes, `--flush` no fim de uma execução e o tempo médio de
  acesso com `--miss-penalty`.
- Dois programas RISC-V que fazem o mesmo trabalho por linhas e por colunas, gravados como traços, que
  mostram a localidade espacial: 129 faltas contra 513 na mesma cache de mapeamento direto de 256 bytes.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro:
  Campus, 2005.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
