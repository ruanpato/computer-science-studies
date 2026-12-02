[English](README.md) · **Português**

# Quebrar a cifra de substituição por análise de frequência

Um programa que lê um texto em português cifrado com a [cifra de
substituição](../huffman-and-substitution/README.pt-BR.md) desta área, sem a chave. Ele conta letras e pares
de letras em um corpus público, faz uma primeira chave pelas frequências, e a melhora por subida de encosta
até que os pares do texto decifrado pareçam português. Com os espaços mantidos, ele leu 97 de 100 mensagens de
200 letras, cada uma em uma fração de segundo.

| | |
|---|---|
| Área | [Segurança](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.11 ou mais novo com NumPy; ruff; unittest |
| Roda em | `python` |

Ele é em Python como a cifra, que ele importa, e o NumPy avalia as 325 trocas de cada passo com dois produtos
de matrizes.

## O que pede

Um ataque que conhece só o texto cifrado e a língua da mensagem:

- tirar as frequências de letras e de bigramas de um corpus público em português, baixado por um script que
  confere o checksum, depois de conferir a licença;
- fazer uma primeira chave casando as frequências das letras;
- refiná-la por subida de encosta com uma pontuação de bigramas, com reinícios sorteados a partir de uma
  semente fixa;
- mostrar a melhor chave, o texto decifrado e a pontuação;
- medir o sucesso conforme o comprimento do texto cifrado.

## Como rodar

### O corpus

As frequências vêm do arquivo de treino do [treebank Bosque do
português](https://github.com/UniversalDependencies/UD_Portuguese-Bosque) do Universal Dependencies, versão
r2.19: 7.018 frases de texto de jornal do Brasil e de Portugal, 11.291.250 bytes, com a licença CC BY-SA 4.0.
É o corpus dos [modelos de linguagem de n-gramas](../../self-study/nlp/ngram-models/README.pt-BR.md). Ele não
está no repositório: baixe-o uma vez, da raiz, com o script que confere o SHA-256 (veja
[datasets](../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque    # ou: python3 tools/fetch_dataset.py ud-portuguese-bosque
```

O arquivo fica em `data/ud-portuguese-bosque/`, que o Git ignora. O programa lê só a linha `# text = ...` de
cada frase, e separa um bloco de 50 frases a cada dez: as frequências vêm do resto, e as medições atacam
passagens dos blocos separados.

Sem o corpus, o programa avisa e conta o [texto de bolso](samples/pocket-corpus.txt) do trabalho, uma crônica
inventada de uma vila cujo prefeito é um tamanduá, com cerca de três mil letras. `--model pocket` pede esse
texto, e os testes o usam.

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run security/breaking-substitution test                     # ruff e os 42 testes
./run security/breaking-substitution demo                     # sete cenas, cada uma conferida
./run security/breaking-substitution run tables               # frequências de letras e de pares
./run security/breaking-substitution run measure              # sucesso conforme o comprimento; leva um minuto
./run security/breaking-substitution shell                    # um shell na imagem python
```

Para cifrar uma mensagem e atacá-la, da raiz:

```sh
KEY=$(./run security/huffman-and-substitution run keygen)
./run security/huffman-and-substitution run encrypt samples/pamonha-affair.txt --accents strip --key "$KEY" > secret.txt
./run security/breaking-substitution run attack --trace < secret.txt
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O PowerShell não tem `<`, então ponha o
arquivo dentro da pasta do trabalho, em `build/`, e dê o nome dele:
`.\run.ps1 security/breaking-substitution run attack build/secret.txt`.

| Comando | O que faz |
|---|---|
| `tables [--top N]` | as frequências das letras, os N pares mais frequentes, e de quantas letras um texto cifrado precisa |
| `attack [FILE \| --text TEXT]` | acha a chave e o texto; lê a entrada padrão se não há arquivo |
| `measure [--lengths N ...] [--trials N]` | cifra passagens separadas com chaves sorteadas, ataca e conta as letras certas |
| `demo` | a sessão roteirizada |

`attack` e `measure` aceitam `--restarts` (30 por padrão) e `--seed`. O `attack` também aceita `--trace`, para
mostrar cada passo da subida; `--pairs-only`, para parar antes dos trios; `--spaces yes` ou `no`, quando a
escolha automática está errada; e `--check-key KEY`, para contar as letras certas quando a chave é conhecida.
`--no-color`, antes do comando, ou a variável `NO_COLOR` desliga as cores.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.11 ou mais novo e `pip install numpy`; ruff para conferir o formato e o lint | `python3 -m breaker attack FILE`, `python3 -m unittest discover -s tests`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o [uv](https://docs.astral.sh/uv/) | `uv run --no-project --with numpy python -m breaker attack FILE` e `uv run --no-project --with numpy python -m unittest discover -s tests` |

Os comandos foram conferidos no contêiner (Python 3.14, NumPy 2.5.5) e no Windows com o `uv` (Python 3.12,
NumPy 2.5.5), e não no macOS.

### Exemplo

Uma mensagem de 143 letras, interceptada, com os passos da subida encurtados aqui:

```text
$ python -m breaker attack build/note.txt --trace
step  exchange per       score  text
   0  start    pair     -7.282  Fivowfr, favoiv Crtrnvg: a jfhrosf mrq uqgif or mrnor cf
   1  h <> l   pair     -6.475  Aivowar, afvoiv Crtrnvg: a jahrosa mrq uqgia or mrnor ca
   5  g <> x   pair     -4.510  Avirwao, afirvi Cotonig: a jahorsa moe uegva ro monro ca
  11  b <> w   pair     -3.745  Atendao, afente Couores: a jahonga moi vista no morno ca
  16  e <> n   pair     -3.499  Atendao, afente Couores: a pamonha goi vista no gorno ca
  21  l <> n   pair     -3.270  Atencao, agente Dolores: a pamonha foi vista no forno da
  24  d <> p   triple   -2.944  Atencao, agente Dolores: a pamonha foi vista no forno da

model       the Bosque corpus, 603,604 letters
ciphertext  143 letters, read with the spaces of the words
key         hdrujnlemvxtzifkcqobgwspya
not seen    a s v y (their places are a guess)
score       -2.944 bits per triple
in clear    -2.799, the score of the text of the model
climbs      2 of 31 ended at the best pair score

Atencao, agente Dolores: a pamonha foi vista no forno da cobinha velha, atras do cluxe. Va sobinha, leve um guardanapo e nao confie no quati. Assinado: um amigo que prefere cankica.
```

A agente Dolores consegue ler. Só z, b e j, que aparecem uma ou duas vezes na mensagem, foram tomados por b, x
e k. O [relatório do trabalho da cifra](../huffman-and-substitution/samples/pamonha-affair.txt) inteiro, com
1.734 letras, sai sem nenhum erro.

## Quantas vezes funciona

`./run security/breaking-substitution run measure --trials 100 --lengths 25 50 75 100 150 200 400 800 1600`
imprimiu os números abaixo, em cerca de dois minutos. Cada linha tem 100 passagens separadas do corpus, cada
uma com a sua chave sorteada, e cada ataque tem 31 subidas: uma a partir do primeiro palpite e 30 a partir de
chaves sorteadas. "Certas" é a parte média das letras decifradas corretamente, e "lidas" é a parte das
passagens com pelo menos 95% delas certas, que uma pessoa consegue ler e consertar.

Com os espaços das palavras:

| Letras | Primeiro palpite, certas | Pares, certas | Pares, lidas | Trios, certas | Trios, lidas |
|---:|---:|---:|---:|---:|---:|
| 25 | 15,7% | 33,7% | 0% | 42,2% | 3% |
| 50 | 19,5% | 55,8% | 1% | 73,0% | 22% |
| 75 | 21,3% | 77,4% | 14% | 90,6% | 57% |
| 100 | 23,4% | 85,5% | 32% | 95,1% | 75% |
| 150 | 27,4% | 93,0% | 55% | 98,1% | 88% |
| 200 | 28,1% | 96,0% | 77% | 99,2% | 97% |
| 400 | 36,9% | 98,9% | 99% | 99,8% | 100% |
| 800 | 46,7% | 99,6% | 100% | 99,9% | 100% |
| 1.600 | 54,1% | 99,9% | 100% | 100,0% | 100% |

Sem os espaços, como em um telegrama:

| Letras | Primeiro palpite, certas | Pares, certas | Pares, lidas | Trios, certas | Trios, lidas |
|---:|---:|---:|---:|---:|---:|
| 25 | 15,7% | 24,5% | 0% | 23,4% | 1% |
| 50 | 19,5% | 36,1% | 0% | 48,0% | 2% |
| 75 | 21,3% | 54,9% | 3% | 76,0% | 31% |
| 100 | 23,4% | 69,7% | 14% | 86,7% | 53% |
| 150 | 27,4% | 86,0% | 33% | 96,7% | 77% |
| 200 | 28,1% | 92,3% | 60% | 98,8% | 96% |
| 400 | 36,9% | 97,8% | 89% | 99,6% | 100% |
| 800 | 46,7% | 99,2% | 98% | 99,8% | 100% |
| 1.600 | 54,1% | 99,7% | 100% | 99,9% | 100% |

```mermaid
xychart-beta
    title "Mensagens lidas com os trios (%), com os espaços (acima) e sem eles (abaixo)"
    x-axis "letras" [25, 50, 75, 100, 150, 200, 400, 800]
    y-axis "lidas" 0 --> 100
    line [3, 22, 57, 75, 88, 97, 100, 100]
    line [1, 2, 31, 53, 77, 96, 100, 100]
```

O que as tabelas mostram:

- As frequências das letras sozinhas nunca leem uma mensagem. Elas são só o primeiro dos lugares de onde
  começar.
- Os trios leem com cerca de metade do texto de que os pares precisam.
- Os espaços ajudam as mensagens curtas, porque mostram que letras começam e terminam palavras, e deixam de
  importar por volta de 200 letras.
- A estimativa de `tables` para uma única solução provável, 72 letras sem os espaços, cai onde o ataque começa
  a funcionar.

## Conceitos

- **Primeiro palpite.** As letras do texto cifrado e as da língua, as duas listas ordenadas por frequência,
  são casadas em ordem.
- **Pontuação dos pares.** $S(p) = \sum_{xy} N_{xy} \log_2 P(p(y) \mid p(x))$: o logaritmo da probabilidade do
  texto decifrado em um modelo de bigramas de letras. Ela só precisa da tabela $N$ dos pares do texto cifrado.
- **Subida de encosta.** Cada passo faz a melhor das $\binom{26}{2} = 325$ trocas de duas letras, até que
  nenhuma melhore a pontuação. Os ganhos de todas vêm de dois produtos de matrizes de $27 \times 27$.
- **Reinícios sorteados.** Uma subida pode terminar em um máximo local, então há muitas, a partir de chaves
  sorteadas com uma semente.
- **Trios.** Os cinco melhores fins sobem de novo com $P(c \mid ab)$, suavizada com os pares.
- **Distância de unicidade.** $`\log_2 26! \,/\, (\log_2 26 - H)`$ letras: abaixo disso, várias chaves dão
  textos prováveis.

```mermaid
flowchart LR
    C["corpus"] --> M["letras, pares, trios"]
    T["texto cifrado"] --> N["tabela de pares"]
    M --> F["primeiro palpite"]
    N --> F
    F --> H["subida nos pares"]
    R["30 chaves sorteadas"] --> H
    H --> B["5 melhores fins"] --> D["subida nos trios"] --> K["chave e texto"]
```

A explicação completa, com uma pontuação calculada à mão e o ganho de uma troca, está em [Análise de
frequência](../notes/frequency-analysis.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três verificações: `ruff format --check`, `ruff check` com as regras do `ruff.toml`,
e os 42 testes de `tests/` com o unittest, cada um com o nome do que mostra.

- `test_model.py`: como um texto vira números, as contagens comparadas com um contador simples, as
  probabilidades de "aba ab" à mão, toda distribuição somando um, e os pares comparados com os bigramas de
  letras add-$`k`$ do [trabalho de n-gramas](../../self-study/nlp/ngram-models/README.pt-BR.md), iguais até a
  12ª casa decimal;
- `test_attack.py`: o ganho de cada troca comparado com a diferença de duas pontuações, para pares e trios;
  que uma subida nunca desce e termina onde nada melhora; um texto cifrado sem letras, com duas letras e com
  os acentos mantidos; e a parte das letras certas: as 1.734 letras do relatório, com 20 chaves sorteadas, com
  e sem espaços, têm de sair acima de 97%, com o texto de bolso como modelo;
- `test_corpus.py`: o tamanho do corpus e as suas letras mais e menos frequentes; e 20 passagens separadas de
  800 letras, com e sem espaços, acima de 98% certas na média;
- `test_cli.py`: a interface de ponta a ponta: `coding encrypt`, `breaker attack` e `coding decrypt` com a
  chave achada, comparados com `tests/expected/`; um telegrama com a sua subida; os erros; e a demo.

Quatro testes de `test_corpus.py` precisam do corpus e são pulados sem ele.

```sh
./run security/breaking-substitution test
```

`UPDATE_EXPECTED=1 sh tests/run-tests.sh` escreve os arquivos de `tests/expected/` de novo.

## Limitações

- A mensagem tem de estar em português, e quanto mais parecida com o texto que foi contado, melhor. O corpus é
  texto de jornal; conversas, versos e gírias não foram testados.
- Abaixo de umas cem letras o ataque termina muitas vezes em um texto mais provável que o verdadeiro, e uma
  busca melhor não ajudaria: a última cena da demo mostra um.
- As letras que aparecem uma ou duas vezes, como z, j e x, são as últimas a ficar certas, e as que nunca
  aparecem ficam em lugares arbitrários da chave. O programa as lista.
- Um acento que o texto cifrado manteve é uma pista que o ataque ignora: ele só não conta os pares em volta. O
  alfabeto de 38 letras da cifra não é atacado.
- Um telegrama sai sem os espaços. O programa não acha as palavras de novo.
- Os espaços são ignorados quando todos os grupos têm o mesmo tamanho. Para qualquer outro disfarce dos
  espaços, é preciso dar `--spaces no`.
- Os reinícios rodam um depois do outro. Com 30 deles, um ataque ao relatório leva cerca de 0,05 s, depois de
  cerca de 0,3 s para contar o corpus.

## Além do enunciado

- **Cada passo no terminal**, com as letras que mudaram em cor: `run attack --trace`.
- **Trios depois dos pares**, comparados com os pares sozinhos nas mesmas medições: `run attack --pairs-only`
  e `run measure`.
- **Textos cifrados sem espaços**, reconhecidos pelos grupos de um tamanho só.
- **Uma estimativa de quanto texto é preciso**, pela redundância do corpus: `run tables`.
- **Um modelo sem o corpus**, de um texto inventado de três mil letras, que basta para ler o relatório do
  trabalho da cifra: `run attack --model pocket`.
- **Uma demo roteirizada** em sete cenas, cada uma conferida: `./run security/breaking-substitution demo`.

## Referências

- JAKOBSEN, T. A fast method for cryptanalysis of substitution ciphers. Cryptologia, 19(3), 265–274, 1995.
- SHANNON, C. E. Communication Theory of Secrecy Systems. Bell System Technical Journal, 28(4), 656–715, 1949.

Onde e quando cada item foi conferido está nas [referências de segurança](../../docs/references/security.md).
