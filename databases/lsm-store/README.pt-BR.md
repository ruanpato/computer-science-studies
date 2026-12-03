[English](README.md) · **Português**

# Armazenamento chave-valor sobre uma árvore LSM

Um armazenamento de chaves e valores em C que nunca muda um arquivo no meio. As mudanças vão para um log e para uma tabela
ordenada na memória, que vira um arquivo ordenado quando está grande o bastante, e os arquivos ordenados são intercalados de
tempos em tempos. Ele sobrevive a uma queda em qualquer ponto, e conta as suas páginas como o
[simulador de SGBD](../dbms-simulator/README.pt-BR.md) conta, para que os dois jeitos de manter um índice possam ser comparados
pelo que custam.

| | |
|---|---|
| Área | [Bancos de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11, GCC, Make, AddressSanitizer, UBSan, Valgrind e clang-format; Python 3 para dois dos testes |
| Roda em | `c-cpp` |

Ele está em C porque o simulador está: os dois dividem o cabeçalho de uma página, o seu checksum e o programa que mede a árvore
B+, e uma página quer dizer a mesma coisa nos dois.

## O que pede

Um armazenamento chave-valor sobre uma *log-structured merge tree*, uma árvore de intercalação estruturada em log:

- uma tabela ordenada na memória que aceita inserções, buscas e remoções, em que uma remoção deixa uma lápide (*tombstone*);
- arquivos que nunca mudam, escritos a partir dessa tabela na ordem das chaves, cada um com um índice esparso;
- um log escrito antes (*write-ahead log*), para que uma queda não perca nada do que foi escrito;
- compactação: arquivos que são intercalados em um só, sem os valores que foram sobrescritos e as chaves que foram apagadas;
- um filtro de Bloom para cada arquivo, para que uma chave que não existe custe quase nada;
- as páginas que ele escreve e lê, ao lado das da árvore B+ do simulador, e quando cada estrutura é melhor.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run databases/lsm-store test     # compila e roda os testes
./run databases/lsm-store run      # abre o programa
./run databases/lsm-store demo     # toca uma sessão pronta, sem entrada
./run databases/lsm-store shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `run` guarda os dados em `build/store`, ou na pasta que
recebe; `run --help` tem as opções. No `shell`, `make costs` mede tudo o que está na seção sobre os custos, em menos de um
minuto.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make`; `python3`, `valgrind` e `clang-format` para os testes | `make && build/lsm my-store`, `make test`, `make costs`, `sh demo.sh` |
| macOS | as Xcode Command Line Tools (`xcode-select --install`) | o mesmo; os testes pulam o Valgrind e o clang-format quando eles não existem |
| Windows | WSL, com os requisitos do Linux | o mesmo |

Esses comandos foram conferidos no Linux, dentro do container, e não no macOS nem no WSL.

### Exemplo

```text
$ ./run databases/lsm-store run
A new store in build/store. Type .help for help and .quit to leave.
lsm> put capybara asleep in the fountain
pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)
lsm> put boto pink, as usual
pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)
lsm> .fill 5000
5000 sightings were written.
pages written: 168 (88 log, 40 flush, 37 merges, 3 manifest)
The memtable went to a sorted file 2 times.
1 merge read 34 pages.
Dropped on the way: 17 old values and 0 tombstones.
lsm> delete boto
pages written: 1 (1 log, 0 flush, 0 merges, 0 manifest)
lsm> .trace capybara
place       level  pages read  answer
memtable        -           0  it is not there
000006.run      1           1  found
asleep in the fountain
pages read: 1, files that a filter refused: 0
lsm> .trace boto-constrictor
place       level  pages read  answer
memtable        -           0  it is not there
000006.run      1           0  the filter says no
There is no such key.
pages read: 0, files that a filter refused: 1
```

### Os comandos

| Comando | O que faz |
|---|---|
| `put KEY VALUE`, `get KEY`, `delete KEY` | escrever, buscar e apagar. O valor vai até o fim da linha |
| `scan [FROM [TO]]`, `count [FROM [TO]]` | as chaves em ordem, de `FROM` até a anterior a `TO`, ou quantas são |
| `.trace KEY` | onde uma busca procura, e o que cada lugar responde |
| `.files`, `.run FILE [PAGE]` | a memtable, o log e os arquivos de cada nível; o índice ou as entradas de um arquivo |
| `.costs` | o que foi lido e escrito desde que a pasta foi aberta, e a amplificação de escrita e de espaço |
| `.flush`, `.compact` | mandar a memtable para um arquivo agora; intercalar tudo em um arquivo |
| `.check` | ler todos os arquivos e conferi-los |
| `.fill COUNT` | escrever essa quantidade de avistamentos de animais que ninguém viu |
| `.crash` | parar o programa na hora, sem fechar nada |

Uma chave com espaços vai entre aspas simples, e uma aspa dentro delas é escrita duas vezes: `'boto''s hat'`. Uma chave tem de 1
byte a um quarto de página, e um valor até 16 MiB.

Cada pasta guarda as configurações com que foi criada: `--page-size` (4096), `--memtable` (65.536 bytes), `--policy` (`leveling`
ou `tiering`), `--fan-out` (4) e `--bits-per-key` (10, ou 0 para nenhum filtro). O `--no-sync` não espera pelo disco; ele é para
testes e para encher uma pasta, porque uma falta de luz pode então estragá-la.

## Como funciona

```mermaid
flowchart TB
    C["put, delete"] -->|"primeiro, acrescenta e sincroniza"| L["log"]
    C -->|"depois, insere"| M["memtable, ordenada, na memória"]
    M -->|"descarga, quando está grande o bastante"| A["nível 1: arquivos ordenados"]
    A -->|"intercalação, quando o nível tem demais"| B["nível 2: arquivos ordenados, maiores"]
    B -->|"intercalação"| D["nível 3 ..."]
    G["get"] -.->|"do mais novo para o mais velho"| M -.-> A -.-> B -.-> D
```

1. **Uma mudança** vai para o fim do log, o disco diz que a tem, e só então a memtable e quem chamou ficam sabendo. Um grupo de
   mudanças é um registro do log: todas acontecem, ou nenhuma.
2. **A memtable** é uma *skip list*. Quando as suas entradas passam de 64 KiB, elas vão para um novo arquivo ordenado (a
   descarga, ou *flush*), e um novo log toma o lugar do antigo.
3. **Uma busca** pergunta à memtable e depois aos arquivos, do mais novo para o mais velho, e para no primeiro que conhece a
   chave. Um arquivo cuja primeira e última chaves não estão em volta dela, ou cujo filtro de Bloom diz não, não custa nada. Os
   outros custam uma página, porque a primeira chave de cada página está na memória.
4. **Uma remoção** escreve uma lápide. Um arquivo mais velho ainda pode ter a chave, e a lápide a esconde.
5. **Uma intercalação** lê alguns arquivos vizinhos em idade e escreve um. Para cada chave, fica a entrada mais nova. A política
   diz quando: com `leveling` um nível tem um arquivo, e o que chega é intercalado com ele; com `tiering` um nível tem tantos
   arquivos quanto o fan-out, no máximo, e eles viram um arquivo do próximo nível. Um arquivo que está sozinho e é grande demais
   para o seu nível desce sem ser escrito de novo.
6. **Um intervalo** lê todos os arquivos ao mesmo tempo por um iterador só, que dá a menor chave entre eles, uma vez, com o
   valor da fonte mais nova que a tem.

### Quando uma lápide pode sair

Uma lápide é descartada por uma intercalação, ou por uma descarga, quando nenhum arquivo mais velho que o resultado pode ter a
sua chave: a chave está fora do arquivo, ou o filtro diz não, e essa resposta nunca está errada. Descartá-la antes é um defeito
que espera: a próxima busca passa pelo lugar onde a lápide estava e acha o valor antigo. O `store_test` tem esse caso. Um boto
está num arquivo do nível 2, a sua lápide é intercalada acima dele, e uma chave de configuração que só o teste usa descarta a
lápide cedo demais: o boto volta.

## Quedas

Os arquivos de uma pasta são os que o manifesto lista, e mais nada. Uma descarga ou uma intercalação

1. escreve os arquivos novos e sincroniza cada um;
2. sincroniza a pasta, para que os nomes deles estejam lá;
3. escreve `manifest.new`, sincroniza, renomeia para `manifest` e sincroniza a pasta;
4. remove os arquivos que não são mais usados.

Uma queda antes da troca de nome deixa o estado antigo, e uma depois dela deixa o novo. O que uma queda deixa e não está no
manifesto é removido quando a pasta é aberta. O log não muda até o manifesto ter um arquivo com tudo o que está nele.

**O que o `fsync` dá.** Quando ele volta sem erro, os bytes do arquivo e o seu tamanho saíram do cache do sistema, e do cache do
disco também, se o disco obedece. Ele não diz nada sobre o nome do arquivo: este está na pasta, que tem o seu próprio `fsync`.
Quando ele volta com um erro, ninguém sabe o que está no disco, e por isso as mudanças são recusadas até a pasta ser aberta de
novo.

**O que o teste faz.** Tudo o que muda a pasta passa por passos, como acrescentar, sincronizar e renomear. O `crash_test` anota
esses passos durante um trabalho, e depois monta a pasta que uma falta de luz poderia deixar em cada ponto entre dois deles. O
que foi sincronizado está lá. O que não foi está lá, ou falta, ou está cortado, ou é lixo, e cada nome que não foi sincronizado
pode estar lá ou não, em muitas combinações. Cada uma dessas pastas precisa abrir, com todas as mudanças que foram prometidas, e
com a que estava sendo feita inteira ou ausente. Uma escrita do log é cortada em cada um dos seus bytes, com o resto faltando e
com lixo no lugar dele. O teste também quebra sete das regras acima, uma por vez, por exemplo removendo os arquivos intercalados
antes do manifesto, e precisa ver algo se perder em todas as vezes.

**O que ele não demonstra.**

- As pastas vêm de um modelo, o que está no começo de `src/disk.h`. Um sistema de arquivos ou um disco que promete menos que ele
  perderia dados, e o teste não saberia. Nenhuma máquina foi desligada: programas foram mortos, o que testa a ordem dos passos,
  mas não o `fsync`.
- O modelo nunca estraga o que foi sincronizado. Um disco que para no meio de um bloco pode estragar o fim do penúltimo
  registro, que está no mesmo bloco. O programa então diria que o log está estragado, ou descartaria esse registro também.
- O fim do log depois de uma queda é um palpite. Um último registro errado é tomado por um que estava sendo escrito. Se a pasta
  foi fechada antes, o log tem um registro que diz isso, e o mesmo estrago é um erro.

## Os arquivos

Os dados são uma pasta com `manifest`, um log, os arquivos ordenados e `lock`, um arquivo vazio que impede um segundo programa
de abri-la. Todo número é um inteiro sem sinal *little-endian*, aqui de `u8` a `u64`. Um CRC-32 é o do zlib e do PNG.

### Uma entrada

| Posição | Tipo | Campo |
|---:|---|---|
| 0 | `u16` | tamanho da chave |
| 2 | `u32` | tamanho do valor, ou `0xFFFFFFFF` para uma lápide |
| 6 | | a chave, e depois o valor |

As chaves são comparadas byte a byte, e uma que é o começo de outra vem antes dela.

### O log, como `000005.log`

Ele começa com 20 bytes: as letras `LSMWRLOG`, a versão 1 como `u32`, o número do log como `u32`, e o CRC-32 desses 16 bytes.
Depois vêm os registros:

| Posição | Tipo | Campo |
|---:|---|---|
| 0 | `u32` | CRC-32 do número do log (`u32`), da posição do registro no arquivo (`u64`), e dos bytes de 4 até o fim dele |
| 4 | `u32` | tamanho do que vem a seguir |
| 8 | `u32` | número de mudanças; 0 no registro que fecha o log |
| 12 | | as mudanças, como entradas |

O número e a posição estão no checksum para que bytes de outro log, ou um valor com um log dentro, não sejam tomados por um
registro.

### Um arquivo ordenado, como `000006.run`

Ele é um vetor de páginas com o cabeçalho de 16 bytes que
[toda página do simulador](../dbms-simulator/README.pt-BR.md#toda-página) tem: CRC-32, número da página, tipo, um byte que aqui
é 0, contagem e ligação.

| Páginas | Tipo | Do byte 16 em diante |
|---|---:|---|
| as primeiras | 7 | entradas, uma depois da outra; a contagem é quantas. Uma entrada não passa de uma página para outra. Uma que não cabe fica sozinha na sua página, e a ligação é a página onde ela continua |
| entre elas | 8 | mais bytes de uma entrada longa; a contagem é quantos, e a ligação é a próxima página, ou 0 |
| depois | 9 | o índice esparso: para cada página do tipo 7, o seu número (`u32`), e o tamanho (`u16`) e os bytes da sua primeira chave; a contagem é quantas são |
| depois | 10 | o filtro de Bloom; a contagem é quantos bytes dele |
| a última | 11 | o rodapé |

| Posição no rodapé | Tipo | Campo |
|---:|---|---|
| 16 | 8 bytes | `LSMSORTD` |
| 24 | `u8` | versão do formato: 1 |
| 25 | `u8` | funções de hash do filtro, ou 0 sem filtro |
| 26 | `u16` | tamanho da página |
| 28 | `u32`, `u32`, `u32` | páginas dos tipos 7 e 8; do índice; do filtro |
| 40 | `u64`, `u64` | entradas; quantas delas são lápides |
| 56 | `u64` | bits do filtro |
| 64 | `u64` | bytes das entradas |
| 72 | `u32` | número do arquivo |
| 76 | `u16` | tamanho da última chave |
| 78 | | a última chave |

O filtro tem o
[formato dos algoritmos aleatorizados](../../probability-and-statistics/randomised-algorithms/README.pt-BR.md#o-formato-do-filtro),
com os bits por chave da configuração vezes o número de entradas como tamanho, e as lápides são chaves como as outras.

### O manifesto

Um texto, que é trocado e nunca mudado. O checksum é o CRC-32 das linhas antes dele, `next` é o número do próximo arquivo, e os
arquivos ordenados vão do mais novo para o mais velho:

```text
lsm-store 1
page-size 4096
memtable 65536
policy leveling
fan-out 4
bits-per-key 10
next 7
log 5
run 6 level 1 pages 37
checksum 9509a29a
```

### O que é conferido

Cada página precisa ter o checksum certo, o número certo e um tipo que pode estar onde ela está, e cada tamanho precisa ficar
dentro da sua página. O que está errado vira uma frase com o lugar, como
`park/000073.run is damaged: page 2: its checksum is wrong` ou
`park/000005.log is damaged: byte 1204: the record is wrong, and there are right ones after it`. O `.check` também olha o que
está entre as páginas: a ordem das chaves, o índice, as contagens do rodapé, e se o filtro tem todas as chaves.

## O que custa

O `make costs` conta páginas, então os números são os mesmos em qualquer máquina. As duas primeiras tabelas põem a árvore B+ do
simulador ao lado deste trabalho, com as mesmas linhas na mesma ordem: um id de 8 bytes e um texto de 70, em páginas de 4096
bytes.

### O que uma página quer dizer em cada um

| | O simulador | Este trabalho |
|---|---|---|
| Lida | uma página que não está no cache, que começa vazio em cada comando | uma página de entradas. Os índices e os filtros são lidos quando a pasta é aberta, ficam na memória e não são contados |
| Memória | um cache de 16 páginas, 64 KiB | uma memtable de 64 KiB, e os índices e filtros: a última coluna da primeira tabela |
| Escrita | páginas inteiras da tabela e do índice, e os cabeçalhos dos arquivos | páginas inteiras dos arquivos ordenados, o manifesto, e as páginas do log em que um registro toca, mesmo que por poucos bytes |
| Depois de uma queda | os arquivos podem discordar: não há log | todas as mudanças estão lá |

### Uma linha

Páginas lidas para achar uma linha, em média, depois de as linhas serem inseridas numa ordem misturada. "LSM" é este trabalho:

| Linhas | Arquivos | Índice, uma linha | LSM, uma linha | LSM, nenhuma linha | LSM, KiB na memória |
|---:|---:|---:|---:|---:|---:|
| 100 | 0 | 2,00 | 0,00 | 0,00 | 0,0 |
| 1.000 | 1 | 3,01 | 1,00 | 0,01 | 1,5 |
| 10.000 | 2 | 3,02 | 1,00 | 0,02 | 15,1 |
| 100.000 | 3 | 4,01 | 1,01 | 0,03 | 150,6 |

A árvore LSM lê menos aqui, e o motivo é a memória: os seus índices esparsos e filtros ocupam 150,6 KiB para 100.000 linhas, e
crescem com os dados. O índice parte de um cache vazio e lê a sua raiz todas as vezes. Com as páginas internas na memória, ele
leria duas páginas, a folha e a da linha.

Páginas escritas para cada linha. Nas três primeiras colunas, 1.000 linhas vêm em cada mudança, e nas outras cada linha é uma
mudança sozinha, com as páginas lidas contadas também:

| Linhas | Índice, 1.000 linhas | LSM, 1.000 linhas | delas, o log | Índice, uma linha | LSM, uma linha | delas, o log |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 0,060 | 0,040 | 0,030 | 6,07 | 1,03 | 1,02 |
| 1.000 | 0,029 | 0,047 | 0,021 | 7,06 | 1,04 | 1,02 |
| 10.000 | 0,681 | 0,100 | 0,021 | 7,03 | 1,17 | 1,02 |
| 100.000 | 0,987 | 0,151 | 0,021 | 8,02 | 1,28 | 1,02 |

- Com 1.000 linhas, **o índice escreve menos**: todas as suas páginas cabem no cache, cada uma é escrita uma vez, e a árvore LSM
  escreve cada linha duas vezes, no log e num arquivo.
- Com 100.000, cada linha vai para uma folha que está em outro lugar, e o índice escreve quase uma página para cada linha. A
  árvore LSM escreve 0,151, porque uma página de um arquivo ordenado tem 48 linhas e é escrita poucas vezes na vida.
- Com uma linha em cada mudança, o log custa uma página a cada vez, quase vazia. É o preço da promessa de que a mudança está no
  disco, que o simulador não faz.

### Intervalos

Páginas lidas por um intervalo de ids, em 20.000 linhas que vieram numa ordem misturada. A árvore LSM tem 2 arquivos para ler
juntos:

| Linhas achadas | Tabela inteira | Índice, linhas misturadas | Índice, linhas em ordem | LSM |
|---:|---:|---:|---:|---:|
| 2 | 426 | 4 | 3 | 2 |
| 20 | 426 | 22 | 3 | 2 |
| 100 | 426 | 103 | 5 | 4 |
| 200 | 426 | 203 | 9 | 6 |
| 400 | 426 | 405 | 14 | 11 |
| 1.000 | 426 | 1.009 | 30 | 23 |
| 2.000 | 426 | 2.015 | 60 | 43 |
| 5.000 | 426 | 5.034 | 143 | 107 |
| 10.000 | 426 | 10.066 | 284 | 210 |
| 20.000 | 426 | 20.129 | 563 | 418 |

A árvore LSM guarda as próprias linhas na ordem das chaves, como um índice agrupado (*clustered*), então a comparação justa é
com a coluna das linhas em ordem. O índice do simulador também lê as suas folhas, que a árvore LSM não tem. Num intervalo curto
ela lê uma página de cada arquivo, e os filtros não ajudam, porque conhecem chaves e não intervalos.

### As duas políticas e o fan-out

20.000 linhas e depois 200.000 mudanças de linhas aleatórias, 100 por vez. A **amplificação de escrita** são os bytes escritos
para cada byte das mudanças, com o log, as descargas, as intercalações e o manifesto. A **amplificação de espaço** são os bytes
dos arquivos para cada byte que está vivo. Esta, os arquivos e as leituras são médias da última metade das mudanças:

| Política | Fan-out | Amplificação de escrita | Arquivos | Uma linha | Nenhuma linha | 100 linhas em ordem | Amplificação de espaço |
|---|---:|---:|---:|---:|---:|---:|---:|
| leveling | 2 | 5,29 | 3,6 | 0,99 | 0,02 | 7,0 | 1,78 |
| leveling | 4 | 6,71 | 2,5 | 0,99 | 0,02 | 5,4 | 1,42 |
| leveling | 6 | 8,78 | 1,9 | 0,98 | 0,02 | 4,2 | 1,19 |
| leveling | 8 | 9,02 | 1,9 | 0,98 | 0,01 | 4,3 | 1,23 |
| leveling | 10 | 9,63 | 1,9 | 0,98 | 0,01 | 4,5 | 1,28 |
| tiering | 2 | 7,38 | 4,6 | 0,99 | 0,04 | 9,6 | 2,52 |
| tiering | 4 | 4,53 | 7,1 | 1,00 | 0,05 | 14,1 | 3,51 |
| tiering | 6 | 3,92 | 7,9 | 1,00 | 0,06 | 14,7 | 3,41 |
| tiering | 8 | 3,56 | 10,0 | 1,00 | 0,08 | 17,9 | 3,99 |
| tiering | 10 | 3,37 | 10,8 | 1,01 | 0,08 | 17,7 | 3,52 |

A linha que sobe é `leveling`, e a que desce é `tiering`:

```mermaid
xychart-beta
    title "Amplificação de escrita"
    x-axis "fan-out" [2, 4, 6, 8, 10]
    y-axis "bytes escritos para cada byte das mudanças" 0 --> 10
    line [5.29, 6.71, 8.78, 9.02, 9.63]
    line [7.38, 4.53, 3.92, 3.56, 3.37]
```

O `leveling` paga em escritas para ter poucos arquivos, então os intervalos são curtos e pouco espaço se perde. O `tiering`
escreve menos e tem mais arquivos, com mais valores antigos neles. O fan-out leva cada um mais longe na sua direção. Com os
filtros, a busca de uma chave custa cerca de uma página em todos eles.

### Os filtros

Buscas de 49.999 chaves que nenhuma linha tem, em 50.000 linhas em 5 arquivos (`tiering`, fan-out 4). Um erro é um filtro que
diz "talvez" sobre uma chave que o seu arquivo não tem, e a proporção esperada deles é $`\left(1 - e^{-kn/m}\right)^k`$ para $k$
funções de hash, $m$ bits e $n$ chaves:

| Bits para cada chave | Funções de hash | Erros esperados | Erros medidos | Páginas lidas | Filtros, KiB |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 100,000% | 100,000% | 4,997 | 0,0 |
| 2 | 1 | 39,347% | 39,297% | 1,964 | 12,2 |
| 4 | 3 | 14,689% | 14,754% | 0,737 | 24,4 |
| 6 | 4 | 5,606% | 5,641% | 0,282 | 36,6 |
| 8 | 6 | 2,158% | 2,183% | 0,109 | 48,8 |
| 10 | 7 | 0,819% | 0,816% | 0,041 | 61,0 |
| 12 | 8 | 0,314% | 0,319% | 0,016 | 73,2 |
| 16 | 11 | 0,046% | 0,050% | 0,003 | 97,7 |

## Árvore B+ ou árvore LSM

| | Árvore B+ | Árvore LSM |
|---|---|---|
| Uma mudança | vai para a página a que a chave pertence, onde quer que esteja | vai para o fim de um log, e mais tarde para arquivos novos, escritos do começo ao fim |
| O que custa escrever | até uma página para cada linha, quando as linhas vêm numa ordem misturada e o índice é maior que o cache | cada byte algumas vezes: de 3,4 a 9,6 na tabela acima |
| Uma chave | um caminho até embaixo, sempre igual | os arquivos do mais novo para o mais velho; filtros e índices na memória fazem disso cerca de uma página |
| Uma chave que não existe | o mesmo que uma que existe | quase nada, com filtros; uma página de cada arquivo sem eles |
| Um intervalo | um caminho até embaixo e depois as folhas, em ordem | todos os arquivos juntos |
| Espaço | páginas de metade a dois terços cheias depois das divisões | páginas cheias, mas com valores antigos e lápides até uma intercalação |
| Quando o trabalho acontece | em cada mudança | em rajadas: a mudança que enche a memtable espera a descarga e as intercalações |
| Remoção | a chave vai embora | uma entrada a mais, até uma intercalação chegar ao arquivo mais velho que pode ter a chave |

Uma árvore LSM vale a pena quando há muito mais escritas que leituras, quando as chaves chegam numa ordem misturada, e quando o
índice não cabe na memória. Uma árvore B+ vale a pena quando leituras e intervalos vêm primeiro, quando as mudanças são poucas
ou vêm em ordem, quando tudo cabe no cache, ou quando cada mudança precisa levar o mesmo tempo.

## Conceitos

- **Log-structured merge tree.** As mudanças são juntadas na memória e chegam ao disco ordenadas, em pedaços grandes. O preço é
  pago depois, em intercalações, e pelas buscas, que têm mais de um lugar para procurar.
- **Skip list.** Uma lista encadeada ordenada com ligações que saltam sobre nós, escolhidas por sorteio. Buscar e inserir levam
  $O(\log n)$ passos em média, em qualquer ordem de inserção, e lê-la em ordem é seguir as ligações mais baixas.
- **Índice esparso.** Uma chave para cada página basta quando as entradas estão em ordem.
- **Write-ahead log.** A mudança está no disco, num lugar barato de escrever, antes de estar em qualquer outro.
- **Três amplificações.** O que é escrito, lido e guardado para cada byte que quem chamou escreveu, pediu ou ainda tem. Uma
  estrutura pode ser boa em duas delas à custa da terceira.

A explicação completa, com exemplos para acompanhar à mão, está em [árvores LSM](../notes/log-structured-merge-trees.pt-BR.md).

### Os arquivos de código

| Arquivo | O que tem |
|---|---|
| [lsm.c](lsm.c), [src/output.c](src/output.c) | o programa: opções, comandos e tabelas |
| [src/store.c](src/store.c) | o armazenamento: abertura, mudanças, buscas, descargas, e quais arquivos intercalar |
| [src/memtable.c](src/memtable.c), [src/log.c](src/log.c), [src/run.c](src/run.c), [src/bloom.c](src/bloom.c) | a skip list, o log, um arquivo ordenado e o seu filtro |
| [src/merge.c](src/merge.c) | o iterador sobre muitas fontes, para intervalos e intercalações |
| [src/manifest.c](src/manifest.c), [src/disk.c](src/disk.c) | quais arquivos existem, e cada passo que muda a pasta |
| [lsm_costs.c](lsm_costs.c) | a medição |

O cabeçalho de cada parte diz o que ela promete. O checksum, o cabeçalho de uma página e os erros são os arquivos
[page.c](../dbms-simulator/src/page.c) e [error.c](../dbms-simulator/src/error.c) do simulador.

## Testes

O `make test` compila os programas de teste com AddressSanitizer e UBSan e os roda. Cada linha diz o que demonstra, e uma
conferência que falha imprime o arquivo, a linha e a condição que era falsa. Os testes aleatórios têm sementes fixas e não
dependem do relógio.

- `parts_test`: a skip list contra um vetor ordenado; o filtro de Bloom contra o exemplo que os algoritmos aleatorizados dão a
  outros programas, sem recusar nenhuma chave sua, e com a proporção prevista de erros.
- `files_test`: arquivos ordenados de muitos tamanhos, com entradas perto do limite de uma página, e o log, cortado em cada
  tamanho e com lixo no lugar do seu fim.
- `store_test`: milhares de mudanças, buscas, intervalos, descargas, intercalações e reaberturas aleatórias, com configurações
  diferentes, contra um mapa na memória; a lápide que sai cedo demais; e quantas vezes um byte pode ser escrito.
- `crash_test`: as quedas descritas [acima](#quedas), um disco que falha em cada passo, e 40 programas mortos durante o
  trabalho.
- `damage_test`: cada byte de cada arquivo trocado, um por vez. O resultado é um erro que nomeia o arquivo ou só respostas
  certas. Páginas com conteúdo errado e checksum certo não podem derrubar o programa.
- `format_test.py`: um segundo leitor dos arquivos, em Python, escrito a partir da descrição acima, que compara os filtros com
  os de `randomised/bloom.py`, bit a bit.
- `readme_test.py`: cada linha das tabelas desta página é medida de novo e precisa ser igual.
- `tests/sessions/`: sessões gravadas, com o programa comum, com o conferido e sob o Valgrind.

```sh
./run databases/lsm-store test
```

`sh tests/run-tests.sh --record` escreve de novo as sessões esperadas a partir do que o programa imprime agora.

## Limitações

- Um programa por vez, com uma thread. Não há *snapshots*: quem lê um intervalo não pode mudar nada enquanto lê.
- Descargas e intercalações acontecem dentro da mudança que as pede, que espera. Um sistema de verdade as faz em outras threads.
- Uma intercalação escreve arquivos inteiros, então por um momento os dados ocupam até o dobro do espaço. Não há limite para o
  tamanho de um arquivo.
- Com cada mudança sozinha, um log sincronizado a cada vez é lento num disco de verdade: o `.fill` escreve 100 avistamentos
  juntos.
- Um estrago no último registro de um log que não foi fechado parece uma queda, e esse registro é descartado com um aviso. Um
  log cortado exatamente entre dois registros parece completo.
- As configurações não podem mudar depois da criação. Nem o log nem os arquivos são comprimidos.
- O checksum percebe acidentes, e não alguém que muda uma página e escreve o checksum de novo.
- No macOS, o `fsync` pode deixar os dados no cache do disco, e o programa não pede mais que ele.

## Além do enunciado

- **Um shell que mostra o que há dentro**: `.trace KEY` acompanha uma busca arquivo por arquivo, `.files` e `.run 6 0` mostram
  os níveis e as páginas, e `.crash` para o programa no meio do trabalho.
- **Percurso de intervalos com um iterador que intercala**: `scan boto caiman`.
- **Duas políticas**, `--policy tiering` e `--policy leveling`, com qualquer fan-out.
- **As amplificações de escrita, de leitura e de espaço medidas**, com barras no terminal: `make costs`. O `.costs` tem as da
  pasta aberta.
- **Um modelo de faltas de luz**, que tenta milhares de pastas que uma queda poderia deixar, e mostra que percebe quando uma
  regra é quebrada.

## Referências

- O'NEIL, P.; CHENG, E.; GAWLICK, D.; O'NEIL, E. The log-structured merge-tree (LSM-tree). Acta Informatica, 33(4), 1996.
- LUO, C.; CAREY, M. J. LSM-based storage techniques: a survey. The VLDB Journal, 29(1), 2020.
- CHANG, F. et al. Bigtable: a distributed storage system for structured data. ACM Transactions on Computer Systems, 26(2),
  2008.
- DAYAN, N.; ATHANASSOULIS, M.; IDREOS, S. Monkey: optimal navigable key-value store. SIGMOD, 2017.
- PUGH, W. Skip lists: a probabilistic alternative to balanced trees. Communications of the ACM, 33(6), 1990.
- BLOOM, B. H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, 13(7), 1970.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979.
- LINUX MAN-PAGES. fsync(2), versão 6.19.

Onde e quando cada entrada foi conferida está nas [referências de bancos de dados](../../docs/references/databases.md) e, para o
filtro, nas [referências de probabilidade e estatística](../../docs/references/probability-and-statistics.md).
