[English](log-structured-merge-trees.md) · **Português**

# Árvores LSM

Uma árvore B+ mantém cada chave no seu lugar, e cada mudança precisa chegar a esse lugar. Uma *log-structured merge tree*, ou
árvore LSM, faz o contrário: escreve as mudanças onde é barato escrevê-las, e as põe em ordem depois, muitas de uma vez. Este
texto mostra como as peças se encaixam, o que cada uma custa, e quando cada uma das duas estruturas é o melhor índice.

**Antes de ler:** o que é uma página e como funciona uma árvore B+, em [páginas e índices](pages-and-indexes.pt-BR.md), e o que
um filtro de Bloom responde, em
[algoritmos aleatorizados](../../probability-and-statistics/notes/randomised-algorithms.pt-BR.md).
**Neste repositório:** o [armazenamento chave-valor](../lsm-store/README.pt-BR.md), e o
[simulador de SGBD](../dbms-simulator/README.pt-BR.md), com cuja árvore B+ ele é comparado.

## Escrever no lugar, ou escrever depois

Uma linha de 84 bytes está numa página de 4096. Para inseri-la numa árvore B+ maior que a memória, o sistema lê a folha a que a
chave pertence, muda 84 bytes dela, e escreve 4096 de volta: 48 bytes para cada byte da linha. Se a próxima linha pertence à
mesma folha, as duas dividem a escrita. Quando as chaves vêm numa ordem misturada, isso quase nunca acontece.

Uma árvore LSM **espera**. As mudanças ficam numa tabela ordenada na memória até haver o bastante para encher muitas páginas, e
então todas essas páginas são escritas de uma vez, cada uma cheia de linhas novas. A ordem entre esse pedaço e os mais velhos é
feita depois, **intercalando** arquivos ordenados, o que os lê e escreve do começo ao fim.

### Exemplo resolvido

100.000 linhas de 84 bytes, 1.000 em cada mudança, numa ordem misturada, medidas pelo `make costs`:

| | Páginas escritas para cada linha | Bytes escritos para cada byte das linhas |
|---|---:|---:|
| Árvore B+, com um cache de 64 KiB | 0,987 | $0{,}987 \times 4096 / 84 \approx 48$ |
| Árvore LSM, com uma memtable de 64 KiB | 0,151 | $0{,}151 \times 4096 / 84 \approx 7$ |

Com 1.000 linhas em vez de 100.000 a árvore B+ cabe no cache, cada uma das suas páginas é escrita uma vez, e ela escreve menos
que a árvore LSM: 0,029 páginas para cada linha contra 0,047. Esperar vale a pena quando o índice é maior que a memória.

## A memtable e os arquivos ordenados

A **memtable** tem as entradas mais novas, na ordem das chaves. Uma entrada é uma chave com um valor, ou uma chave com uma
**lápide** (*tombstone*), que diz que ela foi apagada. Qualquer estrutura ordenada serviria, e uma **skip list** é uma simples:
uma lista encadeada ordenada em que alguns nós, escolhidos por sorteio, estão também numa segunda lista, alguns destes numa
terceira, e assim por diante. Uma busca anda para a direita na lista mais alta enquanto a próxima chave é menor, e então desce:

```text
nível 2   início ----------------------------> jacana ---------> fim
nível 1   início ---------> capybara --------> jacana ---------> fim
nível 0   início -> boto -> capybara -> caiman -> jacana -> tapir -> fim
```

Procurando `caiman`: no nível 2 a próxima é `jacana`, longe demais; no nível 1 ela vai até `capybara`, e então `jacana` é longe
demais; no nível 0 a próxima é `caiman`. Quando um nó em cada quatro sobe um nível, o número esperado de passos é proporcional a
$\log n$, qualquer que seja a ordem das inserções.

Quando a memtable está grande o bastante, ela é **descarregada** (*flush*): as suas entradas são escritas, em ordem, num
**arquivo ordenado** que nunca mais muda. Como as entradas estão em ordem, uma chave para cada página basta para achar qualquer
uma: esse é o **índice esparso**.

### Exemplo resolvido

Um arquivo de três páginas, em que o índice diz que a página 0 começa com `anteater`, a página 1 com `jacana` e a página 2 com
`sloth`. A chave `ocelot` vem depois de `jacana` e antes de `sloth`, então está na página 1 ou em lugar nenhum. Uma página é
lida, e o índice de 100.000 chaves de 8 bytes tem só cerca de 2.100 delas, que cabem na memória.

### No código

`memtable_put()` e `find()` em `src/memtable.c`; `writer_add()`, `run_open()` e `run_get()` em `src/run.c`. O comando `.run 6 0`
mostra o índice e as entradas de um arquivo.

## O log

Até a descarga, a memtable está só na memória, e uma falta de luz a levaria. Por isso cada mudança vai primeiro para o fim de um
arquivo, o **write-ahead log**, e o programa diz "pronto" só depois que o disco a tem. O log tem as mudanças na ordem em que
vieram, o que é inútil para uma busca e perfeito para isto: depois de uma queda, lê-lo do começo faz a mesma memtable. Depois da
descarga, o arquivo ordenado tem tudo, e o log pode ir embora.

Escrever no fim de um arquivo não é o bastante. O sistema guarda os bytes na memória e os escreve quando quer, e o `fsync` é
como um programa espera pelo disco. Um arquivo também tem um nome, que está na pasta, e a pasta precisa do seu próprio `fsync`.

### Exemplo resolvido

Três mudanças estão no log, e a máquina para enquanto a quarta é escrita. O último registro fica cortado no meio:

```text
[cabeçalho][put capybara ...][put tapir ...][put boto ...][put tou
                                                           ^ o checksum não bate com os bytes que estão ali
```

O programa lê três registros, acha um que está errado e é o último, e o descarta. Ninguém ouviu que o toucan estava salvo. Se um
registro errado tem um certo depois dele, essa explicação não serve, porque um registro só é escrito depois que o anterior foi
sincronizado. Então o arquivo foi estragado por outra coisa, e isso é um erro.

### Trocar arquivos

Uma descarga e uma intercalação mudam vários arquivos, e uma queda pode vir entre dois passos quaisquer. O que as faz acontecer
de uma vez é um arquivo pequeno, o **manifesto**, com a lista dos arquivos que valem. Os arquivos novos são escritos e
sincronizados primeiro; depois um manifesto novo é escrito ao lado do antigo e toma o seu nome, e renomear um arquivo é um passo
só; e só então os arquivos antigos são removidos. Quem abre a pasta depois de uma queda acha uma das duas listas, inteira, e
remove os arquivos que não estão nela.

### No código

`log_write()` e `read_records()` em `src/log.c`, `manifest_write()` em `src/manifest.c`, e `install()` em `src/store.c`. O teste
`crash_test.c` para o trabalho entre cada dois passos, e mostra o que se perde quando falta uma das sincronizações.

## Procurar em muitos lugares

A mesma chave pode estar na memtable e em vários arquivos. A entrada mais nova é a certa, então uma busca vai do mais novo para
o mais velho e **para na primeira resposta**, que pode ser uma lápide.

```text
get(chave):
    se a memtable tem uma entrada da chave: devolva o valor, ou "não existe" para uma lápide
    para cada arquivo ordenado, do mais novo para o mais velho:
        se a chave vem antes da primeira ou depois da última chave do arquivo: continue
        se o filtro de Bloom do arquivo diz não: continue
        leia a página para a qual o índice esparso aponta
        se ela tem uma entrada da chave: devolva o valor, ou "não existe" para uma lápide
    devolva "não existe"
```

Sem filtros, uma chave que não existe custa uma página de cada arquivo. Um **filtro de Bloom** na memória diz "não" sem ler
nada, e nunca está errado quando diz. Ele erra com "talvez" para uma proporção $p$ das outras chaves. Então, com $f$ arquivos,
uma chave que não existe custa $f p$ páginas em média, e uma que existe custa cerca de uma página, a do arquivo que a tem, e $p$
para cada arquivo mais novo.

### Exemplo resolvido

50.000 linhas em 5 arquivos, e filtros com 10 bits para cada chave e 7 funções de hash:

```math
p = \left(1 - e^{-7/10}\right)^7 \approx 0{,}00819 \qquad f p = 5 \times 0{,}00819 \approx 0{,}041 \text{ páginas}
```

O programa leu 0,041 páginas para cada chave que não existia. Sem filtros ele leu 4,997: quase uma de cada arquivo, já que
poucas chaves estão fora da primeira e da última. Os filtros custam 61 KiB de memória.

Um **intervalo** precisa perguntar a todos os arquivos, porque um filtro conhece chaves e não intervalos. Ele abre todos na sua
primeira chave e repete: pegue a menor das chaves atuais, dê essa chave uma vez com o valor da fonte mais nova que a tem, e ande
um passo em todas as fontes que têm essa chave. As lápides participam, e não são mostradas. Aqui, de `boto` em diante:

| Fonte, da mais nova | Entradas |
|---|---|
| memtable | `capybara` = loja |
| arquivo 4 | `boto` foi apagado, `capybara` = fonte |
| arquivo 2 | `boto` = rosa, `jacana` = na água |

1. A menor chave é `boto`. A fonte mais nova que a tem é o arquivo 4, com uma lápide. Nada é mostrado, e os arquivos 4 e 2
   andam.
2. A menor é `capybara`. A memtable é a mais nova, então o resultado tem "loja", e a memtable e o arquivo 4 andam.
3. A menor é `jacana`, que só o arquivo 2 tem.

### No código

`store_get()` em `src/store.c` é o pseudocódigo acima, e `merge_next()` em `src/merge.c` é a lista. O `.trace KEY` imprime o que
cada lugar respondeu.

## Intercalar arquivos

Cada descarga faz um arquivo novo, e com mais arquivos uma busca tem mais lugares a perguntar, e mais espaço é ocupado por
valores que foram trocados. Uma **compactação** intercala alguns arquivos em um, com o mesmo iterador dos intervalos, e fica só
com a entrada mais nova de cada chave.

Os arquivos estão em **níveis**, cada um $T$ vezes maior que o de cima, em que $T$ é o **fan-out**. Com $N$ bytes de dados e uma
memtable de $M$ bytes, há cerca de $L = \log_T (N / M)$ níveis. Há duas políticas:

- **leveling**: um nível tem um arquivo. O que vem de cima é intercalado com ele, e quando o resultado é grande demais para o
  nível, o arquivo do próximo nível entra na mesma intercalação, para que nada seja escrito duas vezes no caminho;
- **tiering**: um nível tem até $T$ arquivos. Quando há $T$, eles viram um arquivo do próximo nível.

### Quando uma remoção termina

A lápide esconde os valores antigos da sua chave, então ela precisa viver mais que todos eles. Uma intercalação só pode
descartá-la quando nenhum arquivo **mais velho** que os intercalados pode ter a chave. Se a intercalação pega o arquivo mais
velho, todas as lápides vão embora.

### Exemplo resolvido

Tiering com $T = 2$, como em `tests/sessions/tombstones.txt`. Uma adaga é uma lápide. Duas descargas, de `macaw tapir` e de
`armadillo`, dão dois arquivos do nível 1, que são intercalados em um do nível 2. Mais duas, de `capybara` e de `otter`, fazem o
mesmo, e então o nível 2 tem dois arquivos, que viram um do nível 3:

```text
nível 3   armadillo capybara macaw otter tapir
```

A `macaw` já foi escrita quatro vezes: no log, e num arquivo de cada nível. Depois `macaw` e `heron` são apagadas, e a memtable
é descarregada. O filtro do arquivo diz que ele não tem `heron`, então essa lápide é descartada na hora. A outra fica:

```text
nível 1   macaw†
nível 3   armadillo capybara macaw otter tapir
```

`sloth` é escrita e descarregada, e o nível 1 tem dois arquivos de novo. Eles são intercalados em um do nível 2, e a lápide
precisa ficar, porque o arquivo do nível 3 é mais velho e tem a chave:

```text
nível 2   macaw† sloth
nível 3   armadillo capybara macaw otter tapir
```

Se ela fosse descartada aqui, a próxima busca de `macaw` iria até o nível 3 e acharia uma ave que foi apagada. Mais duas
descargas, de `toucan` e de `jacana`, enchem o nível 1, depois o 2, depois o 3, e a última intercalação pega o arquivo mais
velho. A macaw e a sua lápide vão embora juntas:

```text
nível 4   armadillo capybara jacana otter sloth tapir toucan
```

### No código

`choose()` em `src/store.c` diz quais arquivos intercalar, para as duas políticas, e `older_may_have()` é a regra das lápides. O
`store_test.c` desliga a regra e vê a chave apagada voltar.

## Os três custos

Cada estrutura paga de três jeitos, e cada um é uma razão, chamada de **amplificação**:

- **amplificação de escrita**: bytes escritos no disco para cada byte que foi mudado;
- **amplificação de leitura**: páginas lidas para cada coisa que foi pedida;
- **amplificação de espaço**: bytes dos arquivos para cada byte que está vivo.

Cada entrada desce pelos $L$ níveis. Com tiering ela é escrita uma vez em cada um. Com leveling, um arquivo que chega a um nível
é intercalado com o que já está lá, então uma entrada é escrita de novo cada vez que algo chega, até $T$ vezes antes de descer.
O número de arquivos é o outro lado da mesma escolha:

| | Leveling | Tiering |
|---|---|---|
| Amplificação de escrita das intercalações | até cerca de $T L$ | cerca de $L$ |
| Arquivos a perguntar | $L$ | até $T L$ |
| Uma chave que não existe, com filtros | $p L$ páginas | até $p T L$ páginas |
| Espaço ocupado por valores antigos | uma parte pequena, cerca de $1/T$ | até $T$ vezes os dados |

Nas duas políticas, um $T$ maior quer dizer menos níveis. Com tiering, isso são menos escritas e mais arquivos. Com leveling,
são menos arquivos, e mais escritas em cada nível.

### Exemplo resolvido

20.000 linhas de 84 bytes são 1,68 MB, 26 memtables de 64 KiB, e elas receberam 200.000 mudanças aleatórias. Isto é o que foi
medido, com o log e as descargas, que escrevem cada byte cerca de uma vez cada um, também na amplificação de escrita:

| | Escrita | Arquivos | 100 linhas em ordem, páginas | Espaço |
|---|---:|---:|---:|---:|
| Leveling, $T = 4$ | 6,71 | 2,5 | 5,4 | 1,42 |
| Leveling, $T = 10$ | 9,63 | 1,9 | 4,5 | 1,28 |
| Tiering, $T = 4$ | 4,53 | 7,1 | 14,1 | 3,51 |
| Tiering, $T = 10$ | 3,37 | 10,8 | 17,7 | 3,52 |

Nenhuma linha é a melhor em todas as colunas. Da primeira à última, a escrita cai pela metade, e um intervalo lê três vezes mais
páginas. Uma chave custa cerca de uma página em todas elas, graças aos filtros.

Os números ficam abaixo dos limites da tabela anterior, porque mudanças aleatórias trocam umas às outras: uma entrada que é
trocada antes de descer nunca é escrita nos níveis de baixo.

### No código

`measure_setting()` em `lsm_costs.c` as mede, e o [README do trabalho](../lsm-store/README.pt-BR.md#o-que-custa) tem todas as
tabelas. O `.costs` mostra as amplificações de escrita e de espaço da pasta aberta.

## Árvore B+ ou árvore LSM

As duas dão chaves ordenadas, buscas e intervalos. Elas pagam em momentos diferentes: a árvore B+ quando escreve, para ter cada
chave num lugar conhecido, e a árvore LSM depois, em intercalações, e um pouco em cada busca.

- **Muitas escritas, numa ordem misturada, e mais dados que memória**: a árvore LSM. Ela também escreve em pedaços grandes, do
  começo ao fim, o que a maioria dos discos faz mais rápido que muitas escritas pequenas em lugares diferentes.
- **Principalmente leituras, ou muitos intervalos**: a árvore B+. Ela pergunta a um lugar só, e não precisa de filtro.
- **Tudo cabe na memória**: a árvore B+ escreve cada página mudada uma vez, e não tem nada para intercalar.
- **Cada mudança precisa levar o mesmo tempo**: a árvore B+. Na árvore LSM, uma mudança em centenas espera uma descarga e
  algumas intercalações, se ninguém as faz enquanto isso.
- **Espaço**: depende. As páginas de uma árvore B+ ficam de metade a dois terços cheias depois de muitas divisões. Os arquivos
  de uma árvore LSM são cheios, com valores antigos entre os bons, e uma intercalação precisa de espaço para o resultado antes
  de devolver o das fontes.

A comparação também depende da memória. A árvore LSM do exemplo acima responde com uma página onde a árvore B+ lê quatro, mas os
seus índices e filtros ocupam 151 KiB de memória para 100.000 linhas, e a árvore B+ partiu de um cache vazio. Com as suas
páginas internas na memória, ela leria duas.

## Erros comuns

- **Descartar uma lápide porque a chave não está nos arquivos que são intercalados.** A chave pode estar num arquivo mais velho.
  O defeito aparece muito depois, como uma chave apagada que voltou.
- **Intercalar arquivos que não são vizinhos em idade.** O resultado não tem lugar na ordem: é mais novo que algum arquivo para
  uma chave e mais velho para outra.
- **Sincronizar o arquivo e não a pasta.** Depois de uma falta de luz os bytes estão no disco e o arquivo não tem nome. O
  `crash_test` acha este em só 15 de 2.592 quedas, e é por isso que ninguém o acha à mão.
- **Remover os arquivos antigos antes de o manifesto novo estar no disco.** Uma queda no meio deixa uma lista com arquivos que
  não existem.
- **Confiar no log depois de um `fsync` que falhou.** Alguns dos bytes podem ter sido jogados fora. Abra a pasta de novo, e olhe
  o que há nela.
- **Olhar no arquivo mais velho depois de um erro no mais novo.** O mais velho pode ter um valor que foi trocado. A resposta
  precisa ser o erro.
- **Comparar duas estruturas sem dizer o que está na memória.**

## Confira

1. No exemplo das lápides, o que o `scan` mostraria se o arquivo do nível 2 se perdesse? E se fosse o do nível 3?
2. Há 8 arquivos, e filtros com 6 bits para cada chave, que erram 5,6% das vezes. Quantas páginas custa uma chave que não
   existe? E com 10 bits? Compare com o `.costs` depois de algumas buscas.
3. Por que uma descarga pode descartar uma lápide, quando nada é intercalado?
4. Em `install()`, mude o laço que remove os arquivos intercalados para antes de `write_manifest()`. Qual teste percebe, e o que
   ele diz?
5. Uma tabela recebe as linhas na ordem das chaves e nunca é mudada. Qual estrutura escreve menos? Dê ao programa algumas
   centenas de linhas como `put 0001 x`, em ordem, com uma memtable pequena, e olhe a amplificação de escrita no `.costs`.
6. Com leveling, por que a intercalação de um nível cheio é feita junto com a do próximo, e não uma depois da outra?

## Referências

Os DOIs, e onde cada entrada foi conferida, estão nas [referências de bancos de dados](../../docs/references/databases.md).

- O'NEIL, P.; CHENG, E.; GAWLICK, D.; O'NEIL, E. The log-structured merge-tree (LSM-tree). Acta Informatica, 33(4), 1996. Para a
  ideia, e para a análise de por que os tamanhos dos níveis devem crescer por um fator constante.
- LUO, C.; CAREY, M. J. LSM-based storage techniques: a survey. The VLDB Journal, 29(1), 2020. Para leveling, tiering, e o custo
  de cada um, e para o que sistemas posteriores acrescentaram.
- CHANG, F. et al. Bigtable: a distributed storage system for structured data. ACM Transactions on Computer Systems, 26(2),
  2008. Para um sistema que funciona assim, com os nomes memtable e compactação.
- DAYAN, N.; ATHANASSOULIS, M.; IDREOS, S. Monkey: optimal navigable key-value store. SIGMOD, 2017. Para como repartir a memória
  entre os filtros dos níveis. O programa deste repositório dá os mesmos bits a cada chave.
- PUGH, W. Skip lists: a probabilistic alternative to balanced trees. Communications of the ACM, 33(6), 1990. Para a skip list e
  a sua análise.
- COMER, D. The ubiquitous B-tree. ACM Computing Surveys, 11(2), 1979. Para a árvore B+.
- LINUX MAN-PAGES. fsync(2), versão 6.19. Para o que está no disco quando o `fsync` volta, e para a pasta.
