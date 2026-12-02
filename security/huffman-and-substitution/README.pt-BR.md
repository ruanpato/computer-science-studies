[English](README.md) · **Português**

# Codificação de Huffman e cifra de substituição

Dois programas que trocam as letras de um texto por outra coisa, por motivos opostos. A codificação de Huffman
troca cada byte por uma sequência de bits, curta para os frequentes, para que o arquivo fique menor e qualquer
pessoa consiga restaurá-lo. A cifra de substituição troca cada letra por outra letra, para que só quem tem a
chave consiga ler o texto. A mesma lista de contagens explica a primeira e entrega a segunda.

| | |
|---|---|
| Área | [Segurança](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.11 ou mais novo com a biblioteca padrão; ruff; unittest |
| Roda em | `python` |

O Python mantém a árvore, a tabela de códigos e a cifra em poucas linhas cada uma, e deixa um ataque à cifra
importá-la e usar bibliotecas numéricas.

## O que pede

Dois exercícios sobre trocar os símbolos de um texto:

- **Codificação de Huffman.** Contar os símbolos de um arquivo, construir a árvore, tirar dela a tabela de
  códigos, codificar o arquivo com um cabeçalho que baste para decodificá-lo, e decodificá-lo de volta.
  Mostrar a tabela de códigos e a taxa de compressão de um arquivo dado.
- **Cifra de substituição.** Cifrar e decifrar um texto com uma chave que é uma permutação do alfabeto, e
  gerar chaves assim.
- As duas funcionam pela linha de comando, e as duas tratam uma entrada vazia, um texto com um único símbolo
  distinto e caracteres fora do alfabeto.

## Como rodar

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run security/huffman-and-substitution test                                       # ruff e os 60 testes
./run security/huffman-and-substitution demo                                       # oito cenas, cada uma conferida
./run security/huffman-and-substitution run report samples/pamonha-affair.txt      # tabela de códigos e taxa
./run security/huffman-and-substitution run tree --text CAPIVARA                   # a árvore no terminal
./run security/huffman-and-substitution run compress samples/pamonha-affair.txt -o build/affair.huf
./run security/huffman-and-substitution run decompress build/affair.huf -o build/affair.txt
./run security/huffman-and-substitution run keygen --table                         # uma chave sorteada
./run security/huffman-and-substitution run encrypt samples/pamonha-affair.txt --key pamonhbcdefgijklqrstuvwxyz
./run security/huffman-and-substitution shell                                      # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Os nomes de arquivo são relativos à pasta
do trabalho, e o Git ignora `build/`.

| Comando | O que faz |
|---|---|
| `compress FILE [-o OUT]` | escreve `FILE.huf`, ou `OUT` |
| `decompress FILE.huf [-o OUT]` | restaura o original, e recusa um arquivo danificado |
| `report [FILE] [--top N]` | a tabela de códigos e os tamanhos; `--top 0` mostra todos os símbolos |
| `tree [FILE]` ou `tree --text TEXT` | desenha a árvore de Huffman |
| `keygen [--seed N \| --keyword WORD] [--table]` | uma chave da fonte de aleatoriedade do sistema, de uma semente ou de uma palavra |
| `encrypt [FILE \| --text TEXT] --key KEY` | cifra um texto em UTF-8; `--accents strip`, `--others drop` ou `reject`, e `--groups` dizem o que fazer com o que está fora do alfabeto |
| `decrypt [FILE \| --text TEXT] --key KEY` | decifra o texto |

`--key-file FILE` lê a chave de um arquivo, e `--alphabet portuguese` usa 38 letras, com as acentuadas. Os
comandos com `FILE` opcional leem a entrada padrão sem ele. Um arquivo que já existe só é trocado com
`--force`. `--no-color`, antes do comando, ou a variável `NO_COLOR` desliga as cores.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.11 ou mais novo; ruff para conferir o formato e o lint | `python3 -m coding report samples/pamonha-affair.txt`, `python3 -m unittest discover -s tests`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | [uv](https://docs.astral.sh/uv/), ou Python 3.11 ou mais novo | `uv run --no-project python -m coding report samples/pamonha-affair.txt` e `uv run --no-project python -m unittest discover -s tests` |

Os comandos foram conferidos no contêiner (Python 3.14) e no Windows com o `uv` (Python 3.12), e não no macOS.

### Exemplo

```text
$ python -m coding report samples/pamonha-affair.txt --top 5
symbol     count   share  bits  canonical    from the tree
space        356   16.1%     3  000          110
'a'          259   11.7%     3  001          011
'e'          187    8.5%     4  0100         1111
'n'           96    4.3%     4  0101         0001
'o'          158    7.1%     4  0110         1010
... and 51 more symbols (--top 0)

                     bytes  of original
original             2,212       100.0%
Huffman (.huf)       1,329        60.1%
  header                78         3.5%
  payload            1,251        56.6%
gzip -9              1,171        52.9%

compression ratio   1.664 (original / compressed)
average code        4.524 bits per symbol, without the header
entropy             4.487 bits per symbol, the least a code by symbol can do
$ python -m coding encrypt --text 'A pamonha sumiu às 7h.' --key pamonhbcdefgijklqrstuvwxyz
P lpikjcp suidu às 7c.
$ python -m coding decrypt --text 'P lpikjcp suidu às 7c.' --key pamonhbcdefgijklqrstuvwxyz
A pamonha sumiu às 7h.
$ python -m coding encrypt --text 'A pamonha' --key pamonha
error: the key must have each of the 26 letters of the alphabet once; this one lacks b c d e f g i j k l q r s t u v w x y z and repeats a
```

O [exemplo](samples/pamonha-affair.txt) é um relatório inventado do serviço secreto das capivaras sobre uma
pamonha desaparecida.

## Conceitos

- **O algoritmo de Huffman.** Os dois nós mais leves viram filhos de um nó novo até sobrar um só; o caminho da
  raiz até um símbolo é o código dele. Com um heap leva $O(n \log n)$ para $n$ símbolos, e nenhum código por
  símbolo livre de prefixos é mais curto.
- **Códigos livres de prefixos.** Nenhum código é o começo de outro, então os bits não precisam de
  separadores.
- **Códigos canônicos.** Os códigos são numerados de novo em ordem, com os mesmos comprimentos; o cabeçalho
  guarda então só quantos códigos têm cada comprimento e os símbolos, e o decodificador não precisa de árvore.
- **Entropia.** $H = \sum_s p_s \log_2 (1/p_s)$ é o menor número de bits por símbolo que um código por símbolo
  alcança, e um código de Huffman fica a menos de 1 bit dela.
- **Cifra de substituição.** A chave é uma permutação $\pi$ do alfabeto; cifrar é $c_i = \pi(m_i)$, e decifrar
  é $m_i = \pi^{-1}(c_i)$. Há $26! \approx 2^{88}$ chaves.
- **O que ela conserva.** Cada letra do texto cifrado aparece tantas vezes quanto a letra que ela troca. Por
  isso um texto e o seu cifrado têm códigos de Huffman do mesmo tamanho, e é por aí que um ataque começa.

```mermaid
flowchart LR
    F["arquivo"] --> C["contagens"] --> T["árvore"] --> L["comprimentos"] --> K["códigos canônicos"]
    K --> E["bits"]
    F --> E
    L --> H["cabeçalho: tamanho, checksum,<br/>códigos por comprimento, símbolos"]
    H --> O[".huf"]
    E --> O
```

As explicações completas, com uma palavra seguida passo a passo, estão em [Codificação de
Huffman](../notes/huffman-coding.pt-BR.md) e em [A cifra de
substituição](../notes/substitution-cipher.pt-BR.md).

### O arquivo `.huf`

| Campo | Tamanho | Conteúdo |
|---|---|---|
| magic | 4 bytes | `HUF1` |
| size | varint | bytes do original |
| checksum | 4 bytes | CRC-32 do original |
| longest | varint | $L$, o comprimento do código mais longo |
| per length | $L$ varints | quantos códigos têm 1, 2, …, $L$ bits |
| symbols | 1 byte cada | por comprimento do código, depois por valor |
| payload | o resto | os códigos em sequência, e zeros até completar um byte |

Um varint guarda 7 bits em cada byte, os mais baixos primeiro. Um arquivo vazio termina depois do checksum,
então ocupa 9 bytes. Um arquivo com um único símbolo distinto dá a ele o código `0`, um bit por vez.

### Para outros trabalhos

O pacote `coding` não tem dependências e pode ser importado da sua pasta: `coding.substitution.Key` é a cifra,
com `Key.generate(seed)`, `encrypt`, `decrypt` e `inverse`, e `prepare` e `strip_accents` reduzem um texto ao
alfabeto. O trabalho [Quebrar a cifra de substituição](../breaking-substitution/README.pt-BR.md) os importa
para atacar a cifra e para medir quantas vezes o ataque funciona.

## Testes

`tests/run-tests.sh` roda três verificações: `ruff format --check`, `ruff check` com as regras do `ruff.toml`,
e os 60 testes de `tests/` com o unittest, cada um com o nome do que mostra.

- `test_huffman.py`: a árvore, os códigos e os 20 bits de CAPIVARA, calculados à mão; uma entrada vazia e um
  símbolo só; e, para contagens sorteadas, que as duas tabelas são livres de prefixos e completas, que a média
  está entre $H$ e $H + 1$, que um símbolo mais frequente nunca tem código mais longo, e que com até 7
  símbolos nenhum conjunto de comprimentos é mais barato, por busca exaustiva;
- `test_container.py`: os bytes do arquivo de CAPIVARA, à mão; 300 arquivos sorteados que voltam, também por
  um segundo decodificador que procura os códigos em um dicionário; e a recusa de todo corte e de todo bit
  trocado em um arquivo, de bytes sorteados e de tabelas que não são um código;
- `test_substitution.py`: 500 textos sorteados, com acentos, sinais e emoji, que voltam nos dois alfabetos; as
  chaves recusadas e por quê; a chave inversa; toda letra igualmente provável em uma chave sorteada; e o
  tamanho de Huffman, que a cifra não muda;
- `test_cli.py`: a interface de ponta a ponta, como programa: arquivos comprimidos, restaurados, cifrados e
  decifrados byte a byte, o relatório e a árvore comparados com `tests/expected/`, os erros, e a demo.

```sh
./run security/huffman-and-substitution test
```

`UPDATE_EXPECTED=1 sh tests/run-tests.sh` escreve os arquivos de `tests/expected/` de novo.

## Limitações

- A codificação de Huffman trabalha com bytes, então uma letra acentuada em UTF-8 conta como dois símbolos, e
  ela olha um byte de cada vez: o `gzip`, que também acha sequências repetidas, fica menor na maioria dos
  textos.
- Um arquivo pequeno, ou com pouco a economizar, cresce por causa do cabeçalho: CAPIVARA vai de 8 bytes para
  22.
- O arquivo inteiro é lido para a memória. O decodificador lê um bit de cada vez em Python: levou cerca de
  meio segundo para 1 MB de texto no contêiner, contra 0,05 s para comprimir.
- O checksum detecta acidentes. Ele não detecta quem muda o arquivo de propósito e o calcula de novo.
- A cifra é para estudo e não protege nada: as contagens das letras e dos seus pares bastam para quebrá-la, o
  que o trabalho [Quebrar a cifra de substituição](../breaking-substitution/README.pt-BR.md) faz. Uma chave
  feita de uma palavra deixa algumas letras no lugar.
- Com o alfabeto de 26 letras, uma letra acentuada fica como está e se entrega, a não ser que
  `--accents strip` tire o acento, e aí os acentos se perdem. O alfabeto de 38 letras espera caracteres
  compostos (NFC).
- O PowerShell 5.1 pode mudar a codificação de um texto enviado por pipe; lá, use arquivos quando houver
  acentos.

## Além do enunciado

- **Uma vista da árvore** no terminal, com os pesos e os bits: `run tree --text CAPIVARA`.
- **Códigos canônicos**, mostrados ao lado dos da árvore, e um cabeçalho que guarda só comprimentos e
  símbolos: `run report samples/pamonha-affair.txt --top 0`.
- **O `gzip` ao lado**, no mesmo arquivo, com a entropia como limite de um código por símbolo: o mesmo
  relatório.
- **Arquivos danificados são recusados** pelo cabeçalho, pelo checksum e pelos bits depois do fim: cena 5 da
  demo.
- **Chaves a partir de uma palavra**, um **alfabeto com as letras acentuadas** do português, e **grupos de
  cinco letras** como em telegramas: `run keygen --keyword pamonha --table`, `--alphabet portuguese` e
  `encrypt --accents strip --groups`.
- **Uma demo roteirizada** em oito cenas, cada uma conferida: `./run security/huffman-and-substitution demo`.

## Referências

- HUFFMAN, D. A. A Method for the Construction of Minimum-Redundancy Codes. Proceedings of the IRE, 40(9),
  1098–1101, 1952.
- SCHWARTZ, E. S.; KALLICK, B. Generating a canonical prefix encoding. Communications of the ACM, 7(3),
  166–169, 1964.
- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Rio de
  Janeiro: Elsevier, 2012.
- DEUTSCH, P. DEFLATE Compressed Data Format Specification version 1.3. RFC 1951, 1996.

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).
