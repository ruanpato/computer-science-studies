[English](README.md) · **Português**

# Índice invertido para o português

O `ptindex` transforma textos em português em termos e constrói com eles um índice invertido posicional. A
análise conhece os pronomes ligados aos verbos, as stopwords e o stemmer RSLP. O índice responde a palavras e
frases em milissegundos, é salvo em um formato documentado e é um pacote que outros trabalhos importam, como
fazem os [modelos de recuperação](../retrieval-models/README.pt-BR.md).

| | |
|---|---|
| Área | [Recuperação de informação](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só a biblioteca padrão; NLTK 3.10 como referência do stemmer; ruff; unittest |
| Roda em | `python` |

O Python mantém o índice ao lado do
[pré-processamento de texto](../../machine-learning/covid-news-preprocessing/README.pt-BR.md) e dos trabalhos de
[processamento de linguagem natural](../../self-study/nlp/README.pt-BR.md) deste repositório, e ao lado do
NLTK, com o qual o stemmer é conferido.

## O que é pedido

Um pipeline de texto e um índice para uma coleção pública em português.

- conferir a licença da coleção, mantê-la fora do repositório e baixá-la com um script que confere o
  checksum;
- cortar o texto em tokens e normalizá-los, com os acentos e as maiúsculas do português;
- remover as stopwords e reduzir as outras palavras ao radical com o algoritmo RSLP;
- construir um índice invertido em que a lista de cada termo tem os documentos e as posições;
- salvar o índice e carregá-lo de novo, em um formato descrito;
- responder a consultas de uma palavra e a frases, estas a partir das posições;
- testar os tokens e os radicais em frases escritas à mão, e o índice contra uma varredura linear da
  coleção, em consultas aleatórias.

## Como rodar

### Os dados

Três arquivos são baixados uma vez, a partir da raiz do repositório, com o script que confere o SHA-256:

```sh
uv run tools/fetch_dataset.py juristcu-documents rslp-portuguese portuguese-stopwords
```

| Nome | O que é | Bytes | Licença |
|---|---|---:|---|
| `juristcu-documents` | `doc.csv` da JurisTCU: 16.045 enunciados da jurisprudência do Tribunal de Contas da União, cada um com o excerto da decisão de onde veio | 94.482.415 | CC BY 4.0 |
| `rslp-portuguese` | as 242 regras do RSLP, como o Apache Lucene 10.5.2 as distribui | 12.300 | Apache-2.0 |
| `portuguese-stopwords` | as 203 stopwords do projeto Snowball, como o Lucene as distribui | 4.589 | BSD-3-Clause |

Eles ficam em `data/`, que o Git ignora, e o programa confere o SHA-256 de novo antes de ler. Em
[datasets](../../docs/datasets.md) estão as fontes e os termos de uso. As decisões são públicas e citam pessoas
reais. Por isso, este repositório mostra só identificadores e contagens delas, nunca o texto.

Sem os arquivos, `--sample` usa a [gazeta de Brejo](samples/brejo-gazette.csv), catorze atos inventados de uma
cidade governada por capivaras, com [algumas regras](samples/mini-rules.rslp) e
[stopwords](samples/mini-stopwords.txt) escritas à mão. Os testes e a demonstração não precisam de mais nada.

### Em um contêiner

A partir da raiz do repositório (veja o [guia de execução](../../docs/running.md) para a primeira vez):

```sh
./run information-retrieval/inverted-index test                        # ruff e todos os testes
./run information-retrieval/inverted-index demo                        # sete cenas, sem entrada
./run information-retrieval/inverted-index run build                   # grava data/juristcu-index/
./run information-retrieval/inverted-index run lookup licitacao        # uma palavra
./run information-retrieval/inverted-index run lookup "restos a pagar" --show 2   # uma frase, com trechos
./run information-retrieval/inverted-index run postings acórdão        # uma lista de postagens
./run information-retrieval/inverted-index run stem licitações         # as regras que o RSLP aplica
./run information-retrieval/inverted-index run analyse "Comprá-los-ão sem licitação?"
./run information-retrieval/inverted-index run describe                # o vocabulário e a lei de Zipf
./run information-retrieval/inverted-index run stats                   # tamanho das listas e os três códigos
./run information-retrieval/inverted-index run compare                 # o stemmer contra o NLTK
./run information-retrieval/inverted-index run check                   # consultas contra uma varredura linear
./run information-retrieval/inverted-index shell                       # um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--sample`, e `--no-color`
antes do nome do comando (ou a variável `NO_COLOR`) desliga as cores. `python -m ptindex --help` lista tudo.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install nltk` para o `compare` e ruff para as verificações de formato e lint | `python3 -m ptindex build`, `python3 -m ptindex demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project python -m ptindex build` e o mesmo com `-m unittest discover -s tests -v` |

Todos os comandos deste README rodaram no contêiner (Python 3.14.10, NLTK 3.10.4, ruff 0.17.6). No Windows, os
testes também rodaram nativamente com `uv` e Python 3.12, sem o NLTK, e por isso as três comparações com ele
foram puladas. Linux e macOS não foram testados nativamente.

### Exemplo

Uma frase na coleção inteira, digitada sem acentos (`run lookup "fiscalizacao de contratos" --limit 3`):

```text
phrase: fiscal +2:contrat; "fiscalizacao" read as "fiscalização"; not indexed: de
229 documents, 390 occurrences, in 16.0 ms
document  times  positions
--------  -----  ---------
50096         1  960
54815         1  473
54797         1  598
... 226 more; --limit N shows more of them
```

Uma frase na gazeta, com o trecho (`run lookup --sample "restos a pagar" --show 1`):

```text
phrase: rest +2:pag; not indexed: a
1 document, 1 occurrence
document  times  positions
--------  -----  ---------
B-06          1  1

B-06
  Os [restos] a [pagar] do baile da terceira idade serão pagos em bolo de...
```

## O pipeline

```mermaid
flowchart LR
    CSV[(doc.csv)] -->|collection.py| T[texto sem HTML]
    T -->|text.py| K[tokens em posições]
    K -->|stopwords.py| S[palavras com conteúdo]
    S -->|rslp.py| R[radicais]
    R -->|analysis.py| M[termos sem acentos]
    M -->|index.py, codes.py| I[listas de postagens]
    I -->|storage.py| D[(pasta do índice)]
    D --> Q[query.py: palavras e frases]
```

| Passo | O que faz | Tokens | Distintos |
|---|---|---:|---:|
| pedaços como escritos | o texto cortado em espaços e pontuação | 11.780.315 | 102.364 |
| tokens em minúsculas | hifens, clíticos, elisões e números resolvidos | 11.876.183 | 77.161 |
| sem stopwords e clíticos | o que é indexado | 7.353.795 | 76.989 |
| acentos removidos, sem stemmer | para comparação | 7.353.795 | 76.102 |
| radicais, depois sem acentos: os termos | o que o índice tem | 7.353.795 | 44.303 |

Os números são dos dois campos da JurisTCU e vêm de `run describe`. As stopwords levam 38% dos tokens e quase
nada do vocabulário; o stemmer leva 42% do vocabulário e nenhum token.

O tokenizador tem cinco decisões próprias para o português: "comprá-los" é o verbo "comprar" e o pronome "los";
"far-se-á" é "fará" e "se"; "caixa d'água" é a mesma frase que "caixa de água"; "guarda-chuva" são dois tokens;
e "8.666/93" são os números 8666 e 93. Todo token ocupa uma posição, mesmo os que não são indexados.

## O índice em disco

Um índice é uma pasta com oito arquivos. Os de texto são UTF-8, não têm cabeçalho e separam as colunas com
tabulações.

| Arquivo | O que guarda |
|---|---|
| `manifest.json` | o formato e a sua versão, o código das listas, o campo e a coleção indexados, as contagens, e o tamanho e o SHA-256 de cada outro arquivo; é gravado por último |
| `documents.tsv` | uma linha por documento, na ordem dos números, a partir de 0: a chave e o número de tokens indexados |
| `terms.tsv` | uma linha por termo, em ordem alfabética: o termo, os documentos que o têm, as suas ocorrências, e o lugar e o tamanho em bytes da sua lista em `postings.bin` e da sua lista em `positions.bin` |
| `postings.bin` | para cada documento de um termo, dois números: a lacuna até o documento anterior e as ocorrências |
| `positions.bin` | para cada um desses documentos, as lacunas entre as posições do termo |
| `accents.tsv` | uma palavra sem acentos e a forma acentuada que a coleção usa para ela |
| `rules.rslp`, `stopwords.txt` | cópias dos arquivos da análise, para que as consultas sejam analisadas como os documentos foram |

As lacunas começam em 1: a do primeiro documento é o número dele mais 1, e a da primeira posição em cada
documento é a posição mais 1. Os números estão em um de três códigos (`--codec`):

- `vbyte`, o padrão: sete bits por byte, os mais significativos primeiro, e o bit alto ligado no último byte de
  cada número;
- `gamma`: o código gama de Elias, com zeros no fim de cada lista até completar um byte;
- `raw`: 32 bits cada, little-endian.

O primeiro token do segundo campo de um documento vem 100 posições depois do último do primeiro campo. A
leitura de uma pasta confere cada arquivo com o manifesto e recusa uma pasta que mudou ou não foi terminada.

### A partir de outro programa

Com esta pasta em `PYTHONPATH`:

```python
from pathlib import Path

from ptindex.analysis import read_analyzer
from ptindex.index import IndexBuilder
from ptindex.query import lookup
from ptindex.storage import load

index = load(Path("data/juristcu-index"))
postings = index.postings("licit")  # postings.docs e postings.tfs, na mesma ordem
index.lengths, index.keys, index.df("licit")
query, matches = lookup(index, "restos a pagar")

analyzer = read_analyzer(Path("portuguese.rslp"), Path("portuguese_stop.txt"))
builder = IndexBuilder(analyzer)
builder.add("uma-chave", ["Um título", "Um texto"])
other = builder.finish()
```

## Conceitos

- **Análise**: a função que leva de um texto a termos, a mesma para documentos e consultas.
- **RSLP**: um removedor de sufixos com 242 regras em sete passos; cada passo aplica a primeira regra que
  serve.
- **Índice invertido posicional**: para cada termo, os documentos que o contêm e as posições. Uma palavra é
  respondida em tempo proporcional à sua lista, e não à coleção.
- **Consulta de frase**: uma interseção das listas, a mais curta primeiro, e depois das posições recuadas pela
  distância de cada palavra.
- **Códigos de lacunas**: listas ordenadas são guardadas como diferenças, que são pequenas e ocupam um byte ou
  poucos bits.

A explicação completa está em
[Análise de texto e índice invertido](../notes/inverted-index.pt-BR.md), com exemplos resolvidos que um teste
confere.

## Resultados

Medidos nos dois campos da JurisTCU, no contêiner, em um núcleo.

**Construção.** 16.045 documentos, 44.303 termos, 3.712.591 postagens e 7.353.795 posições em cerca de 27 s, com
no máximo 190 MB de memória. A pasta tem 21,8 MB, para 75,5 milhões de caracteres de texto. Só os enunciados
levam cerca de 8 s, a maior parte para ler o arquivo CSV.

**Os códigos** (`run stats`), em bytes:

| Código | Postagens | Posições | Ambas | Do bruto |
|---|---:|---:|---:|---:|
| `raw` | 29.700.728 | 29.415.180 | 59.115.908 | 100,0% |
| `vbyte` | 7.650.668 | 12.375.660 | 20.026.328 | 33,9% |
| `gamma` | 3.438.945 | 13.876.697 | 17.315.642 | 29,3% |

O gama corta as postagens, cujos números são quase todos pequenos, a menos da metade, e perde nas posições,
cujas lacunas são maiores.

**O stemmer contra o NLTK** (`run compare`), nas 51.249 palavras distintas da coleção formadas só por letras. O
NLTK lê as mesmas regras em arquivos que o programa grava para ele.

- Com as regras lidas como o NLTK as lê, não há diferenças: os dois programas dão o mesmo radical para todas as
  palavras.
- Com as regras lidas como o arquivo delas diz, 616 palavras (1,2%) têm outro radical, acentos à parte. O NLTK
  roda o feminino e o aumentativo antes do advérbio e toma toda exceção como palavra inteira, enquanto o
  arquivo diz que em alguns passos uma exceção é uma terminação, que protege toda palavra que a tem. Por
  exemplo, "devidamente" dá `dev` aqui e `devid` lá, e "política" dá `politic` aqui e `polit` lá.

**O índice contra uma varredura linear** (`run check`): 100 consultas aleatórias nos dois campos e 400 nos
enunciados, metade delas frases, dão os mesmos documentos e posições que ler tudo.

**Lei de Zipf** (`run describe`): a frequência da palavra na posição $r$ fica perto de
$`2\,533\,888 / r^{1{,}19}`$. Metade dos termos (22.526) está em um único documento.

## Testes

`run test` roda o ruff e os testes de `tests/` com unittest:

- `test_text.py`: tokens de frases escritas à mão, com os seus lugares no texto;
- `test_rslp.py`: o arquivo de regras e os seus erros, radicais conhecidos, e a comparação com o NLTK em 20.000
  palavras aleatórias e, quando os dados foram baixados, em todas as palavras dos enunciados;
- `test_codes.py`: bytes conhecidos, ida e volta de listas aleatórias e dados danificados;
- `test_index.py`: listas e frases que dá para ler, e consultas aleatórias em 60 coleções aleatórias, na gazeta
  e, quando os dados foram baixados, nos 16.045 enunciados, sempre comparadas com a varredura linear;
- `test_storage.py`: um índice salvo volta igual em todos os códigos, e uma pasta alterada é recusada;
- `test_note.py`: os exemplos resolvidos do texto de conceitos, nas duas línguas;
- `test_cli.py`: os comandos de ponta a ponta e a demonstração inteira.

Sem os arquivos baixados, os quatro testes que os leem são pulados e o resto passa.

```sh
./run information-retrieval/inverted-index test
```

Uma falha mostra a saída da verificação que falhou; `build/unit.txt` guarda a última execução dos testes.

## Limitações

- O índice é construído na memória e nunca é atualizado: um documento novo pede um índice novo.
- Uma stopword em uma frase casa com qualquer palavra naquele lugar: "restos a pagar" também encontra "restos
  não pagar".
- "não" é stopword, e por isso uma negação não pode ser buscada.
- Uma vírgula entre algarismos é sempre decimal: "artigos 1,2" tem o número 1,2.
- O pronome depois de um hífen é reconhecido pela forma, e "mão-a-mão" perde o "a" como se fosse um pronome. O
  infinitivo restaurado é um palpite a partir da última vogal.
- O RSLP é grosseiro: "livro" e "livre" têm o mesmo radical, e "ação" e "ações" não têm.
- Os acentos são restaurados palavra por palavra, pelas frequências da coleção, sem olhar o contexto.
- Os excertos são o texto das decisões como foi publicado, com títulos como "Voto:", que viram termos presentes
  na maioria dos documentos.
- As regras do RSLP vêm do arquivo do Lucene. O artigo não foi lido, e por isso não se sabe se há diferenças
  entre os dois.

## Além do que foi pedido

- O índice comprimido com os códigos de byte variável e gama de Elias, e o espaço economizado: `run stats`,
  `run build --codec gamma`.
- Estatísticas do índice e do vocabulário, com um gráfico de Zipf no terminal: `run stats`, `run describe`.
- O stemmer comparado com o do NLTK em todas as palavras da coleção: `run compare`.
- O caminho de uma palavra pelas regras, e uma lista de postagens com as suas lacunas e bytes: `run stem`,
  `run postings`.
- Acentos restaurados nas consultas: `run lookup licitacao`.
- Pronomes ligados aos verbos e dentro deles: `run analyse "Comprá-los-ão"`.

## Referências

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008.
- BAEZA-YATES, Ricardo; RIBEIRO-NETO, Berthier. Modern Information Retrieval: the concepts and technology behind
  search. 2. ed. New York: Addison Wesley, 2011.
- ORENGO, V. M.; HUYCK, C. A stemming algorithm for the Portuguese language. In: Proceedings Eighth Symposium on
  String Processing and Information Retrieval, 186–193. IEEE, 2001.
- ELIAS, P. Universal codeword sets and representations of the integers. IEEE Transactions on Information Theory,
  21(2), 194–203, 1975.
- FERNANDES, Leandro Carísio et al. JurisTCU: a Brazilian Portuguese information retrieval dataset with query
  relevance judgments. Language Resources and Evaluation, 60(1), 2026.

O ISBN, os DOIs e o que foi conferido estão nas
[referências da área](../../docs/references/information-retrieval.md).
