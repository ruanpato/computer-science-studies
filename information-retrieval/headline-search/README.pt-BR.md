[English](README.md) · **Português**

# Busca em manchetes de notícias

O `headline_search` lê as manchetes que o [raspador de notícias](../../self-study/news-scraper/README.pt-BR.md) imprime,
indexa-as e responde a consultas, também enquanto elas são digitadas. Ele junta manchetes que contam a mesma notícia,
conta as manchetes de uma consulta por dia e mede as suas respostas em 18 consultas sobre 104 manchetes inventadas. O
trabalho mostra o que acontece com uma ordenação feita para documentos longos quando cada documento é uma linha.

| | |
|---|---|
| Área | [Recuperação de informação](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só a biblioteca padrão, sobre o [índice invertido](../inverted-index/README.pt-BR.md) e os [modelos de recuperação](../retrieval-models/README.pt-BR.md) desta área; Requests e Beautiful Soup para o raspador; ruff; unittest |
| Roda em | `python` |

É escrito em Python porque o índice, os modelos e o raspador também são.

## O que pede

Uma ferramenta de busca nas manchetes do raspador, com o índice e os modelos desta área.

- dizer o que o raspador imprime, e transformar isso nos documentos que o índice lê;
- montar a coleção na máquina de quem usa, e manter as manchetes coletadas fora do repositório;
- responder a consultas com resultados ordenados, na linha de comando;
- criar consultas com as manchetes relevantes marcadas à mão, e mostrar a precisão em $k$;
- dizer como montar a coleção e o índice e como buscar.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run information-retrieval/headline-search test                                  # ruff e todos os testes
./run information-retrieval/headline-search demo                                  # oito cenas, sem entrada
./run information-retrieval/headline-search run search --sample                   # busca enquanto você digita
./run information-retrieval/headline-search run search --sample greve dos pasteleiros
./run information-retrieval/headline-search run timeline --sample greve           # manchetes por dia
./run information-retrieval/headline-search run similar --sample                  # a mesma notícia duas vezes
./run information-retrieval/headline-search run measure                           # precisão em k
./run information-retrieval/headline-search run parameters                        # k1 e b em textos curtos
./run information-retrieval/headline-search run analysis                          # outras stopwords e regras
./run information-retrieval/headline-search shell                                 # um terminal na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `--sample` usa as [manchetes
inventadas](samples/headlines.csv) e não precisa de nada que tenha que ser baixado: as stopwords e as poucas regras do
stemmer são as escritas para a amostra do índice invertido. O `--rslp` usa no lugar delas todas as regras do RSLP e as
stopwords do Snowball, depois de

```sh
uv run tools/fetch_dataset.py rslp-portuguese portuguese-stopwords
```

O `--all` mostra cada manchete sozinha, o `--model tf-idf` ordena com o outro modelo, e o `--no-color` antes do nome do
comando (ou a variável `NO_COLOR`) desliga as cores. `python -m headline_search --help` lista tudo.

### Com as suas manchetes

As manchetes dos sites são dos sites. Este repositório não tem nenhuma delas, e o que você coletar fica em
`data/headlines/`, que o Git ignora. Leia os termos de uso e o `robots.txt` dos dois sites antes de coletar; cada execução
pede duas páginas.

Os containers do `./run` não têm rede, então o primeiro passo roda nativo, nesta pasta, com a preparação da seção
seguinte:

```sh
python -m headline_search collect     # roda o raspador; grava data/headlines/captures/2026-03-16-0730.txt
python -m headline_search convert     # todas as capturas, em data/headlines/headlines.csv
python -m headline_search build       # o índice, em data/headlines/index/; precisa das regras baixadas
python -m headline_search search      # e os outros comandos, sem --sample
```

O `convert`, o `build` e o `search` também rodam no container. Um `collect` em outros dias, seguido de `convert` e `build`,
faz a coleção crescer. Uma manchete que continua na página é contada, e não repetida, e as chaves das mais antigas não
mudam. O `collect --recorded` lê as páginas inventadas dos testes do raspador e não precisa de rede.

Em 30 de novembro de 2026 o raspador já não achava manchetes na página da BBC, como diz o [README
dele](../../self-study/news-scraper/README.pt-BR.md#limitações). O `collect` imprime quantas cada site deu e avisa quando um
não deu nenhuma.

### Nativo

O trabalho importa o `ptindex` e o `retrieval`, então as duas pastas têm que estar no `PYTHONPATH`; o `work.toml` faz o
mesmo no container.

| Sistema | Requisitos | Comandos, nesta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `python3 -m pip install requests beautifulsoup4` num ambiente virtual, para o `collect` e o `demo`; ruff para as conferências de formato e de lint | `export PYTHONPATH=../inverted-index:../retrieval-models`, e depois `python3 -m headline_search search --sample`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o `uv` | `$env:PYTHONPATH = "..\inverted-index;..\retrieval-models"`, e depois `uv run --no-project python -m headline_search search --sample` e o mesmo com `-m unittest discover -s tests -v` |

Todos os comandos deste README rodaram no container (Python 3.14.10, ruff 0.17.6), menos o `collect` sem `--recorded`, que
não foi rodado: nenhuma página dos sites foi baixada para este trabalho. No Windows, os testes também rodaram nativos, com
o `uv` e o Python 3.12, sem o Requests e o Beautiful Soup, então os que rodam o raspador foram pulados, e também o que
precisa de um terminal Unix. O Linux e o macOS não foram experimentados nativamente.

### Exemplo

Uma consulta. O segundo relato do mesmo granizo fica embaixo do primeiro:

```text
$ python -m headline_search search --sample granizo carros
3 headlines, bm25
  1.  7.094  M-008  Chuva de [granizo] amassa 42 [carros] em Brejo Alto
             2026-03-02, JORNAL DA POÇA
              similar:  M-009  [Granizo] amassa 42 [carros] em Brejo Alto, e funilaria faz fila
  2.  3.592  M-050  [Granizo] do tamanho de uma jabuticaba cai em Lagoa Torta
             2026-03-09, JORNAL DA POÇA
```

A busca enquanto se digita, depois de `capivara mul` e Tab. "mul" não terminou e está no lugar de "multa" e "multas":

```text
search> capivara mul
6 headlines; the last word so far: multa, multas

>  1.  6.885  2026-03-09  [Capivara] é nomeada fiscal do lago e [multa] pedalinhos  +1 similar
              capivar: in 6 headlines, idf 2.78, 1 time here: 2.938
              mult: in 2 headlines, idf 3.74, 1 time here: 3.947
              O BERRANTE, M-051
              similar:  [Capivara] vira fiscal do lago e aplica 12 [multas] a pedalinhos
...
```

Uma história ao longo dos dias:

```text
$ python -m headline_search timeline --sample greve
5 headlines with every word of the query, by the day of the first capture
day         matches  of
----------  -------  --  ----------------
2026-03-02        2   8  ########
2026-03-03        0   8
2026-03-04        0   8
2026-03-05        1   8  ####
2026-03-06        0   8
2026-03-07        2   8  ########
2026-03-08        -   0  no new headlines
...
```

## O que o raspador imprime

O `headlines.py` escreve para pessoas. Depois da resposta `br`, o texto tem, para cada site:

| Linha | O que é |
|---|---|
| `ESC[31m` | o começo da cor vermelha, numa linha só dela |
| `HEADLINES: G1.GLOBO` e `ESC[m` | o nome do site, em maiúsculas e sem `.com`, centrado em 110 colunas |
| `____...` e um espaço | um traço de 110 caracteres, seguido de uma linha vazia |
| `-> Uma manchete` | uma linha para cada manchete: a primeira linha do texto do elemento |
| `-> ` | uma manchete que começava com uma quebra de linha, e por isso ficou com a primeira linha vazia |
| `____...` e um espaço | o traço que encerra o site |

Não há data, nem endereço, nem o texto da notícia. A mesma manchete pode vir mais de uma vez, porque uma página a mostra
em mais de um lugar. Antes do primeiro site vem a pergunta e, quando a resposta foi `help`, linhas que também começam com
`->` e não são manchetes.

O raspador não é mudado por este trabalho. O `collect` o roda como um programa, dá a resposta a ele e guarda tudo o que ele
imprime num arquivo, a *captura*, cujo nome começa com a data. O `convert` lê capturas, também as feitas à mão com `>` num
terminal. Ele

- toma como manchetes as linhas com uma seta depois do primeiro nome de um site;
- tira as cores e todos os outros caracteres de controle, para que uma manchete não faça nada no terminal que a mostra;
- descarta as manchetes vazias, e guarda cada manchete uma vez por site;
- diz quantas linhas descartou, quais linhas não entendeu e se o arquivo termina no meio.

## A coleção

O `headlines.csv` tem uma manchete em cada linha e é uma coleção que o `ptindex` e o `retrieval` também leem:

| Coluna | O que guarda |
|---|---|
| `KEY` | a data e um número, como `20260316-001` |
| `ENUNCIADO` | a manchete, com `&` e `<` como entidades HTML, porque o `ptindex` tira o HTML |
| `EXCERTO` | nada: é a coluna do texto, que o raspador não imprime |
| `DATE` | o dia da primeira captura com a manchete |
| `SITE` | o nome do site, como o raspador o imprime |
| `SEEN` | em quantas capturas ela estava |

```mermaid
flowchart LR
    S[news-scraper] -->|collect| C[(capturas)]
    C -->|convert| H[(headlines.csv)]
    H -->|build, com o ptindex| I[(índice)]
    I --> E[engine.py: BM25 do retrieval]
    H --> E
    E --> Q[busca]
    E --> L[busca enquanto se digita]
    E --> T[linha do tempo]
```

## Resultados

Todos os números são das manchetes inventadas, com as regras pequenas, e são os mesmos em toda execução. Não há aqui
nenhum número de uma coleção real.

### As consultas e as marcas

A pasta [samples/](samples/) tem 104 manchetes de dois jornais que não existem, ao longo de duas semanas, com palavras
difíceis de propósito: acentos que separam palavras (avó, avô), uma sigla que também é uma palavra (SOPA), palavras com
dois sentidos (manga, banco), plurais irregulares (pães, cães), números, e a mesma notícia escrita duas vezes. O
[queries.csv](samples/queries.csv) tem 18 consultas com o que a pessoa quer saber, e o
[judgements.csv](samples/judgements.csv), as manchetes relevantes de cada uma, com graus de 1 a 3. Qualquer grau conta
como relevante.

As marcas foram feitas lendo as manchetes, antes de o programa existir, e não mudaram depois. Todas as 104 manchetes foram
consideradas em todas as consultas, então uma manchete sem marca é irrelevante, e não desconhecida.

Quem escreveu as manchetes também escreveu as consultas e as marcas. A coleção tem as dificuldades em que quem a escreveu
pensou, na quantidade que foi posta ali. Com 18 consultas, uma que vai de ruim a boa muda uma média em 0,05. Os números
mostram como o programa se comporta e quanto custa cada dificuldade. Eles não dizem como ele se sairia nas páginas iniciais
de sites reais.

### Precisão em k

O `run measure`, com o BM25, em algumas das consultas. Cada precisão tem ao lado o maior valor que ela pode ter:

| Consulta | Relevantes | P@1 | P@3 | P@5 | P@10 | AP |
|---|---:|---:|---:|---:|---:|---:|
| greve dos pasteleiros | 7 | 1,00 / 1,00 | 1,00 / 1,00 | 1,00 / 1,00 | 0,70 / 0,70 | 1,000 |
| banco da praça | 3 | 1,00 / 1,00 | 1,00 / 1,00 | 0,60 / 0,60 | 0,30 / 0,30 | 1,000 |
| manga | 4 | 1,00 / 1,00 | 0,67 / 1,00 | 0,60 / 0,80 | 0,40 / 0,40 | 0,793 |
| SOPA | 2 | 0,00 / 1,00 | 0,33 / 0,67 | 0,40 / 0,40 | 0,20 / 0,20 | 0,500 |
| onibus atrasado | 6 | 0,00 / 1,00 | 0,33 / 1,00 | 0,60 / 1,00 | 0,50 / 0,60 | 0,469 |
| temperatura recorde | 5 | 0,00 / 1,00 | 0,67 / 1,00 | 0,40 / 1,00 | 0,20 / 0,50 | 0,233 |
| cães perdidos | 3 | 0,00 / 1,00 | 0,33 / 1,00 | 0,20 / 0,60 | 0,10 / 0,30 | 0,167 |

Uma consulta com três manchetes relevantes não pode ter uma P@10 acima de 0,3: os outros sete lugares estão errados em
qualquer ordem. Então uma P@10 baixa, sozinha, diz pouco. O *found@k* são as manchetes relevantes entre as $k$ primeiras,
divididas pelo máximo que cabe ali, e vai até 1 em toda consulta. As médias das 18 consultas:

| Modelo | P@1 | P@3 | P@5 | P@10 | Found@5 | Found@10 | MAP | nDCG@10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Booleano, todas as palavras | 0,722 | 0,556 | 0,422 | 0,222 | 0,560 | 0,549 | 0,492 | 0,593 |
| TF-IDF, cosseno | 0,722 | 0,796 | 0,667 | 0,378 | 0,855 | 0,893 | 0,767 | 0,820 |
| BM25 | 0,722 | 0,796 | 0,656 | 0,378 | 0,841 | 0,893 | 0,773 | 0,828 |
| Maior possível | 1,000 | 0,944 | 0,789 | 0,422 | 1,000 | 1,000 | 1,000 | 1,000 |

- Pedir todas as palavras perde quase metade das manchetes relevantes: com sete palavras em cada uma, a que diz o mesmo com
  outras palavras não entra.
- Não dá para distinguir o BM25 do TF-IDF ($p = 0{,}51$ no teste de aleatorização dos [modelos de
  recuperação](../retrieval-models/README.pt-BR.md)). Eles diferem em como contam as repetições e o tamanho, e aqui quase
  não há nem uma coisa nem outra.
- O que se perde, perde-se nas palavras. "cães perdidos" não acha "cachorros sumidos", "temperatura recorde" acha primeiro
  um recorde de venda de água de coco, e a SOPA, a sociedade dos pasteleiros anônimos, é o mesmo termo que uma sopa.

### O que sobra do BM25

As manchetes têm 6,89 palavras indexadas em média, de 5 a 10, e 99,4% das postagens (709 de 713) têm frequência de termo 1.
A parte do BM25 que trata de repetições não tem o que fazer, e uma palavra vale o seu idf vezes um fator que só depende do
tamanho (`run parameters`, com $k_1 = 1{,}2$):

| Manchete | $b = 0$ | $b = 0{,}75$ | $b = 1$ |
|---|---:|---:|---:|
| 5 palavras, uma vez | 1,000 | 1,127 | 1,176 |
| 7 palavras, uma vez | 1,000 | 0,994 | 0,992 |
| 10 palavras, uma vez | 1,000 | 0,844 | 0,803 |
| 5 palavras, duas vezes | 1,375 | 1,490 | 1,533 |

Com $b = 0$, o $k_1$ não muda nada além daquelas quatro postagens. Com outro $b$, tudo o que o $k_1$ faz é dizer quanto o
tamanho conta. O nDCG@10 nas 18 consultas:

| | $k_1 = 0$ | 0,3 | 0,6 | 1,2 | 2 | 3 |
|---|---:|---:|---:|---:|---:|---:|
| $b = 1$ | 0,864 | 0,829 | 0,828 | 0,828 | 0,828 | 0,828 |
| $b = 0{,}75$ | 0,864 | 0,830 | 0,828 | 0,828 | 0,828 | 0,828 |
| $b = 0{,}5$ | 0,864 | 0,830 | 0,829 | 0,829 | 0,828 | 0,828 |
| $b = 0{,}25$ | 0,864 | 0,830 | 0,830 | 0,830 | 0,830 | 0,829 |
| $b = 0$ | 0,864 | 0,859 | 0,859 | 0,859 | 0,859 | 0,859 |

O tamanho não faz por merecer o seu lugar aqui: uma manchete mais longa não trata de mais coisas, ela diz mais sobre uma.
Mas, sem ele, a maioria das pontuações é igual, e pontuações iguais ficam na ordem da coleção, que é a ordem dos dias. Parte
da diferença poderia ser essa ordem, então os empates também foram postos na ordem inversa e em 200 ordens ao acaso:

| Parâmetros | Dez primeiros empatados com outro | Mais antigas antes | Mais novas antes | Ao acaso |
|---|---:|---:|---:|---:|
| $k_1 = 0$ | 94% | 0,864 | 0,850 | 0,861 |
| $k_1 = 1{,}2$, $b = 0$ | 91% | 0,859 | 0,847 | 0,857 |
| $k_1 = 1{,}2$, $b = 0{,}25$ | 39% | 0,830 | 0,825 | 0,829 |
| $k_1 = 1{,}2$, $b = 0{,}75$ | 39% | 0,828 | 0,823 | 0,827 |

A vantagem de ignorar o tamanho é maior do que o que os empates fazem, e é pequena: 0,03 em 18 consultas. O programa fica
com os usuais $k_1 = 1{,}2$ e $b = 0{,}75$. Escolher outros nas mesmas consultas que os medem só ajustaria o programa à
amostra.

### Os passos da análise

O BM25 com outras análises do texto (`run analysis`; as duas últimas linhas precisam dos arquivos baixados):

| Análise | Termos | P@5 | Found@10 | MAP | nDCG@10 |
|---|---:|---:|---:|---:|---:|
| só minúsculas, sem acentos | 454 | 0,656 | 0,828 | 0,763 | 0,815 |
| algumas stopwords | 433 | 0,622 | 0,828 | 0,721 | 0,786 |
| algumas stopwords e regras | 405 | 0,656 | 0,893 | 0,773 | 0,828 |
| as stopwords do Snowball | 425 | 0,633 | 0,828 | 0,716 | 0,778 |
| as stopwords do Snowball e o RSLP | 371 | 0,656 | 0,911 | 0,781 | 0,850 |

O stemmer traz manchetes que nenhum outro passo acha, porque numa linha de sete palavras não há segunda chance de ter a
palavra na forma da consulta. Tirar só as stopwords piora, e não pelo que elas casam. A consulta SOPA não tem stopword, e o
nDCG@10 dela vai de 0,920 a 0,651: todas as manchetes com a palavra têm o mesmo idf, e tirar um "de" aqui e dois ali muda
qual delas é a mais curta.

### A mesma notícia duas vezes

Os dois jornais contam a mesma notícia 12 vezes, e esses pares estão marcados em [same-news.csv](samples/same-news.csv).
Duas manchetes são juntadas quando o índice de Jaccard dos termos delas é 0,5 ou mais, um valor escolhido antes de a
tabela ser vista (`run similar --sample`):

| Limiar | Pares | Certos | Precisão | Revocação |
|---:|---:|---:|---:|---:|
| 0,3 | 16 | 10 | 0,625 | 0,833 |
| 0,4 | 9 | 7 | 0,778 | 0,583 |
| 0,5 | 6 | 5 | 0,833 | 0,417 |
| 0,6 | 3 | 3 | 1,000 | 0,250 |

Ele acha menos da metade dos pares, e o que ele erra é o pior erro que há. "Pasteleiros de Vila Sossego entram em greve por
óleo novo" e "Acaba a greve dos pasteleiros em Vila Sossego" têm metade dos termos em comum, e são o começo e o fim da
greve. É por isso que um resultado que foi posto embaixo de outro continua à vista, com a chave dele, e não escondido.

## Conceitos

- **Textos curtos**: com uma ocorrência de cada palavra, o BM25 é uma soma de idf com um desconto pelo tamanho, e a maioria
  das pontuações é igual.
- **Precisão em k com poucos documentos relevantes**: o maior valor dela é $\min(R, k) / k$, e tem que aparecer ao lado.
- **Palavras inacabadas**: as palavras que começam com certas letras são vizinhas na ordem alfabética; as listas de
  postagens delas são lidas como a lista de um termo só.
- **Índice de Jaccard**: o que dois conjuntos têm em comum, dividido por tudo o que eles têm.

A explicação completa está em [Busca em textos curtos](../notes/short-texts.pt-BR.md), com exemplos resolvidos que um teste
confere.

## Testes

O `run test` roda o ruff e os testes de `tests/` com o unittest:

- `test_capture.py`: a saída do raspador, também do próprio raspador nas páginas gravadas dele, com cores, ajuda, manchetes
  vazias, arquivos cortados, caracteres de controle e as codificações do Windows;
- `test_collection.py`: manchetes repetidas, datas e chaves quando entram capturas, e o arquivo lido de volta pelo
  `ptindex`;
- `test_engine.py`: a ordem dos resultados de consultas fixas, do arquivo de manchetes até a resposta; todos os começos de
  todas as palavras comparados com uma varredura linear; o grupo de termos comparado com o BM25; e os pares comparados com
  todos contra todos;
- `test_measure.py`: a precisão com mais lugares do que manchetes relevantes, as marcas e os empates, calculados à mão;
- `test_live.py`: teclas uma a uma, 800 teclas ao acaso em cinco tamanhos de terminal, e uma sessão num pseudoterminal do
  sistema;
- `test_docs.py`: os exemplos e as tabelas dos dois READMEs e dos dois textos de conceitos;
- `test_cli.py`: do raspador até uma resposta, o que cada comando diz quando falta um passo, e a demonstração inteira.

Sem os arquivos baixados, os testes que os leem são pulados e o resto passa.

```sh
./run information-retrieval/headline-search test
```

Uma falha imprime a saída da conferência que falhou; `build/unit.txt` guarda a última execução dos testes.

## Limitações

- Nenhuma manchete real foi coletada para este trabalho. O conversor foi conferido na saída do raspador para as páginas
  gravadas dele e em textos escritos para os testes, e os números vêm de manchetes inventadas.
- O raspador não dá o endereço nem o texto da notícia, então um resultado não pode ser aberto, e só as palavras da manchete
  podem ser achadas.
- O dia de uma manchete é o da primeira captura com ela. A página inicial de um dia sem capturas se perdeu, e o `timeline`
  não distingue um dia sem notícias de um dia sem capturas.
- Uma manchete que um site corrige é outra manchete.
- Palavras de mesmo sentido não se encontram, e as de mesma escrita, sim: SOPA e sopa, a fruta e a manga da camisa, avó e
  avô.
- O índice é montado de novo do começo a cada vez, o que leva um instante com alguns milhares de manchetes.
- A busca enquanto se digita completa só a última palavra, não corrige uma letra digitada errado e só ordena com o BM25. Ela
  foi experimentada num pseudoterminal do Linux; as teclas do console do Windows têm um teste com um substituto do console,
  e nada mais.
- Caracteres que ocupam duas colunas, como os emojis, podem empurrar uma linha dessa busca para além da borda do terminal,
  onde ela é cortada.
- O teste de aleatorização e a escolha em metade das consultas precisam de mais de 18 consultas para dizer alguma coisa.

## Além do enunciado

- Uma busca no terminal que responde a cada tecla, com as partes de cada pontuação: `run search --sample`.
- Manchetes que contam a mesma notícia juntas nos resultados, e medidas: `run similar --sample`.
- As manchetes de uma consulta por dia: `run timeline --sample greve`.
- O que o $k_1$ e o $b$ fazem quando nenhuma palavra se repete, e quanto da diferença vem dos empates: `run parameters`.
- O efeito das stopwords e do stemmer numa linha de texto: `run analysis`.

## Referências

- MANNING, Christopher D.; RAGHAVAN, Prabhakar; SCHÜTZE, Hinrich. Introduction to Information Retrieval. New York:
  Cambridge University Press, 2008.
- SPARCK JONES, K.; WALKER, S.; ROBERTSON, S. E. A probabilistic model of information retrieval: development and
  comparative experiments. Parts 1 and 2. Information Processing & Management, 36(6), 779–808 e 809–840, 2000.
- BRODER, A. Z. On the resemblance and containment of documents. In: Proceedings. Compression and Complexity of
  SEQUENCES 1997, 21–29. IEEE Computer Society.

O ISBN, o DOI e o que foi conferido estão nas [referências da área](../../docs/references/information-retrieval.md).
