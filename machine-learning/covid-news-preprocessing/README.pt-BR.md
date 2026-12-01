[English](README.md) · **Português**

# Pré-processamento de uma coleção de notícias sobre COVID-19

Um pipeline que transforma a coleção de notícias da CBC sobre COVID-19 em listas de lemas: lê o arquivo CSV,
descreve os seus campos, descarta o que está quebrado ou repetido e passa o título, a descrição e o texto de
cada artigo por normalização, tokenização, caixa baixa, remoção de stopwords e lematização com o WordNet. A
coleção processada é gravada num formato documentado para a
[extração de tópicos](https://github.com/ruanpato/computer-science-studies/issues/102) que vem depois, e uma
ferramenta de terminal mostra cada passo em qualquer artigo, frase ou palavra.

| | |
|---|---|
| Área | [Aprendizado de máquina](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo; a lista de stopwords do scikit-learn; o WordNet 3.0 lido do seu arquivo compactado; o NLTK 3.10 como referência da comparação; ruff; unittest |
| Roda em | `python` |

O Python deixa o trabalho ao lado dos trabalhos de
[processamento de linguagem natural](../../self-study/nlp/README.pt-BR.md) e de
[aprendizado de máquina](../../self-study/machine-learning/README.pt-BR.md) deste repositório, e ao lado do
NLTK e do scikit-learn, com os quais as stopwords e o lematizador são conferidos.

## O que pede

Um pipeline de pré-processamento para uma coleção pública de notícias em inglês sobre COVID-19.

- conferir a licença da coleção, mantê-la fora do repositório e baixá-la com um script que confere o seu
  checksum;
- carregar a coleção e descrever os seus campos e o seu tamanho;
- tokenizar o título, o texto e a descrição, remover as stopwords e lematizar o que sobra;
- gravar a coleção processada num formato documentado que os passos seguintes consigam ler;
- comparar à mão o texto bruto e o processado numa amostra de artigos, e registrar o que a comparação
  mostra;
- explicar tokenização, stopwords e lematização;
- testar o pipeline em textos curtos escritos à mão com tokens e lemas conhecidos, e manter a execução
  completa reproduzível a partir do download e do checksum.

## Como rodar

### A coleção e o WordNet

A coleção é a "COVID-19 Real News Data of CBC News" no Zenodo (DOI 10.5281/zenodo.4722470), cópia de um
dataset do Kaggle que não está mais no ar: 6.788 artigos do cbc.ca coletados nos primeiros meses da
pandemia, num arquivo CSV de 34.377.157 bytes. Os textos pertencem à CBC. O Zenodo rotula a cópia como
CC BY 4.0; o original do Kaggle era CC BY-NC-SA 4.0, e esta é a licença que o repositório registra (veja
[datasets](../../docs/datasets.md)). O lematizador lê o WordNet 3.0 da Universidade de Princeton, um arquivo
compactado de 11.537.239 bytes sob a licença do WordNet 3.0. Nenhum dos dois está no repositório: baixe os
dois uma vez, a partir da raiz, com o script que confere o SHA-256 deles:

```sh
uv run tools/fetch_dataset.py cbc-covid-news wordnet    # ou: python3 tools/fetch_dataset.py ...
```

Eles vão para `data/cbc-covid-news/` e `data/wordnet/`, que o Git ignora; o programa confere o SHA-256 de
novo antes de lê-los, e lê o WordNet sem descompactá-lo. Sem eles, `--sample` usa o
[Capybara Courier](samples/capybara-courier.csv), oito artigos inventados sobre um vale de capivaras nas
colunas do arquivo da CBC, um malformado e um repetido, e `--lexicon sample` usa um
[léxico pequeno escrito à mão](samples/mini-lexicon.txt) no formato do WordNet. Os testes e a demonstração
não precisam de nenhum dos dois arquivos; os testes que os leem rodam quando eles foram baixados.

### Em contêiner

A partir da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run machine-learning/covid-news-preprocessing test                   # ruff e todos os testes
./run machine-learning/covid-news-preprocessing demo                   # sete cenas, sem entrada
./run machine-learning/covid-news-preprocessing run describe           # os campos e o tamanho
./run machine-learning/covid-news-preprocessing run process            # grava data/cbc-covid-news-processed/
./run machine-learning/covid-news-preprocessing run stats              # tokens e tipos depois de cada passo
./run machine-learning/covid-news-preprocessing run check -n 8         # uma amostra aleatória, bruto ao lado do processado
./run machine-learning/covid-news-preprocessing run show 3165          # um artigo por todos os passos
./run machine-learning/covid-news-preprocessing run text "Ducks weren't wearing masks"
./run machine-learning/covid-news-preprocessing run lemma leaves axes better
./run machine-learning/covid-news-preprocessing shell                  # um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--no-color` (ou a
variável `NO_COLOR`), e os que leem a coleção aceitam `--sample` para os artigos inventados ou `--csv
CAMINHO` para outro arquivo com as mesmas colunas. `--lexicon wordnet|sample` escolhe o léxico; por padrão o
WordNet é usado quando foi baixado. `python -m newsprep --help` lista tudo.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install scikit-learn nltk`; ruff para as checagens de formato e lint | `python3 -m newsprep process`, `python3 -m newsprep demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou `uv` | `uv run --no-project --with scikit-learn --with nltk python -m newsprep process` e o mesmo com `-m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, scikit-learn 1.9.1, NLTK
3.10.4, ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho tem Python só pelo `uv`, sem
essas bibliotecas.

### Exemplo

Uma frase sua pelos cinco passos, com o WordNet (`run text`):

```text
Lexicon: WordNet 3.0 (117,798 nouns, 11,529 verbs, 21,479 adjectives, 4,481 adverbs)
  original
      The capybaras weren't told about the WHO's two-metre rule, so the lifeguards were wearing
      masks.
  tokens (19)
      The capybaras were n't told about the WHO 's two-metre rule , so the lifeguards were wearing
      masks .
  lower case (19)
      the capybaras were n't told about the who 's two-metre rule , so the lifeguards were wearing
      masks .
  words (17)
      the capybaras were n't told about the who 's two-metre rule so the lifeguards were wearing
      masks
  no stopwords (8)
      capybaras told who two-metre rule lifeguards wearing masks
  lemmas (8)
      capybara tell who two-metre rule lifeguard wear mask
  lemmas
      capybaras -> capybara: noun 'capybara' (by a detachment rule), 0 tagged senses
      lifeguards -> lifeguard: noun 'lifeguard' (by a detachment rule), 0 tagged senses
      masks -> mask: noun 'mask' (by a detachment rule), 2 tagged senses
      rule -> rule: noun 'rule', 5 tagged senses
      told -> tell: verb 'tell' (from the exception list), 8 tagged senses
      two-metre -> two-metre: not in WordNet 3.0; kept as it is
      wearing -> wear: verb 'wear' (by a detachment rule), 6 tagged senses; also possible: wearing
```

## A coleção

`run describe` lê o arquivo e conta, sem imprimir nenhum texto de artigo:

| | Quantidade | O quê |
|---|---:|---|
| linhas de dados | 6.788 | sob um cabeçalho de sete colunas: um número de linha sem nome, `authors`, `title`, `publish_date`, `description`, `text`, `url` |
| malformadas | 1 | linha 577: pedaços de um texto estão onde deveriam estar o número da linha e a data; descartada |
| duplicadas | 1.645 | todos os campos menos o número da linha repetem uma linha anterior; descartadas |
| mantidas | 5.142 | os artigos que o pipeline processa |
| mesmo texto | 102 | mantidas: o texto repete um artigo mantido com outro título, data ou endereço |
| sem autores | 1.715 | mantidas, com a lista de autores vazia |
| sem url | 1 | mantida, com o endereço vazio |

Palavras por campo, separadas nos espaços, nos 5.142 artigos mantidos:

| Campo | Vazios | Distintos | Mín. | Mediana | Máx. | Total |
|---|---:|---:|---:|---:|---:|---:|
| title | 0 | 4.997 | 2 | 12 | 22 | 59.457 |
| description | 2 | 4.988 | 0 | 29 | 81 | 151.011 |
| text | 0 | 5.040 | 27 | 658 | 5.275 | 3.881.193 |

As datas vão de 2012-12-11 a 2020-05-03, mas quase todo artigo é de 2020: 163 em janeiro, 306 em fevereiro,
1.782 em março, 2.674 em abril e 203 nos três primeiros dias de maio; 14 vêm de sete meses anteriores.
`authors` vem escrito como uma lista do Python com as assinaturas, `publish_date` como `YYYY-MM-DD H:MM`, e
o arquivo usa fins de linha CRLF, com quebras de linha dentro de campos entre aspas.

## A coleção processada

`run process` grava três arquivos em `data/cbc-covid-news-processed/`, em cerca de 16 segundos para a coleção
inteira. Eles são UTF-8 com fins de linha do Unix, e a mesma entrada dá os mesmos bytes.

- `documents.jsonl`: um objeto JSON por artigo mantido, na ordem do arquivo CSV:

  ```json
  {"id": 0, "row": 0, "date": "2020-03-23T09:15", "url": "https://capybara-courier.example/news/hot-springs-1.0001", "title": ["capybara", "valley", "close", "hot", "spring", "covid-19", "case", "rise"], "description": ["mayor", "ask", "resident", "soak", "home"], "text": ["capybara", "valley", "famous", "hot", "spring", "..."]}
  ```

  `id` é o número de linha que o CSV dá ao artigo, `row` a sua posição entre as linhas de dados a partir de
  0, `date` a data de publicação em ISO 8601, `url` o seu endereço, e `title`, `description` e `text` os lemas
  de cada campo, na ordem do texto. Siglas são lemas em minúsculas ("who" é a organização, já que o pronome
  é stopword).
- `vocabulary.tsv`: um cabeçalho e uma linha por lema, com o lema, o número de documentos que o têm e o seu
  número de ocorrências, os mais frequentes primeiro: 43.349 lemas, de *say* (58.733 ocorrências em 5.007
  documentos), *covid-19*, *health*, *people* e *case* para baixo.
- `manifest.json`: o nome do formato (`newsprep/1`), o SHA-256 do arquivo CSV e do WordNet, a lista de
  stopwords, os passos, as contagens de artigos mantidos e descartados, e os tokens e tipos depois de cada
  passo.

O exemplo acima é o primeiro artigo do Capybara Courier. Para ler os arquivos em Python:

```python
import json

with open("data/cbc-covid-news-processed/documents.jsonl", encoding="utf-8") as handle:
    documents = [json.loads(line) for line in handle]
tokens = [d["title"] + d["description"] + d["text"] for d in documents]
```

Para a extração de tópicos: a descrição repete a primeira frase do texto em muitos artigos, então juntar os
três campos conta a abertura duas vezes; *say*, *covid-19* e *coronavirus* aparecem em quase todo documento
e talvez fiquem melhor como stopwords desta coleção; e os 102 artigos com o mesmo texto ficam, um por
endereço.

## A conferência manual

`run check -n 8 --seed 66` sorteou oito artigos e imprimiu, para cada um, o título, a descrição e o começo do
texto brutos e processados, os tokens descartados por tipo, cada palavra que o lematizador mudou e cada
palavra que o WordNet não conhece. O que a comparação mostrou:

- **Tokens.** Contrações e possessivos se separaram como esperado, números, horários e porcentagens saíram, e
  endereços e identificadores ficaram inteiros e foram descartados. Compostos com hífen ficaram inteiros, o
  que mantém *covid-19*, *self-isolate* e *two-metre* como termos únicos.
- **Palavras coladas.** Em vários artigos duas palavras estavam juntas, sem espaço, onde um título ou um
  parágrafo terminava no texto coletado, um substantivo no plural seguido da primeira palavra do título
  seguinte; cada caso virou um token que o WordNet não conhece. O pipeline não as separa.
- **Stopwords.** Cerca de metade de cada artigo saiu como stopword. Além das palavras gramaticais, a lista
  levou palavras que carregam conteúdo em notícias, na amostra *system*, *bill*, *interest*, *serious* e
  *front*, e verbos como *call*, *find*, *keep*, *move*, *show* e *take*; depois da lematização ela levou
  também as suas formas flexionadas (*systems*, *details*, *interesting*). Títulos como "Dr." deixam *dr*.
- **Lemas.** Plurais e formas verbais voltaram certos (*cases* → *case*, *died* → *die*, *children* →
  *child*, *said* → *say*). Comparativos viraram o seu adjetivo (*best* → *good*, *earlier* → *early*). Sem
  um etiquetador, algumas palavras pegaram a classe gramatical errada: *according* → *accord*, *interesting*
  → *interest*, *parenting* → *parent*, *deserted* → *desert*; e adjetivos com hífen feitos de particípios
  perderam a terminação (*long-awaited* → *long-await*).
- **Nomes.** Nomes de pessoas e lugares que o WordNet não conhece ficaram em minúsculas; alguns colidiram com
  palavras comuns, como *Wales* → *wale*.
- **Fora do WordNet.** O WordNet 3.0 é de 2006: *coronavirus*, *covid-19*, *self-isolation* e *telehealth*
  não estão nele e ficaram como estavam.
- **A coleção.** Nem todo artigo é sobre a pandemia: a coleta tem outras notícias das mesmas semanas, e
  alguns artigos mais antigos.

## Conceitos

- **Tokenização**: uma lista ordenada de padrões tentados em cada posição do texto normalizado, cada um
  dando um token e o seu tipo (palavra, sigla, clítico, número, endereço, pontuação); uma passada, $O(n)$ no
  tamanho do texto.
- **Caixa baixa e siglas**: todo token vai para minúsculas, mas palavras em maiúsculas guardam o tipo
  *sigla*, para que "WHO" e "US" sobrevivam às stopwords que removem "who" e "us".
- **Stopwords**: as 318 palavras em inglês do scikit-learn e sete clíticos, aplicadas às palavras e de novo
  aos lemas; elas removem 47,7% dos tokens e 0,5% dos tipos da coleção.
- **Lematização**: o morphy do WordNet tenta a lista de exceções de uma classe gramatical, ou senão as suas
  regras de destacamento uma vez, e guarda os candidatos que o WordNet lista; o lematizador escolhe, entre as
  quatro classes gramaticais, o lema com mais sentidos etiquetados, o que leva os tipos de 53.261 para 43.349.

A explicação completa, com exemplos resolvidos, está em
[pré-processamento de texto](../notes/text-preprocessing.pt-BR.md).

## Testes

`tests/run-tests.sh` roda `ruff format --check`, `ruff check` e os 88 testes de `tests/` com o unittest:

- `test_text.py`: normalização e tokens em frases escritas à mão: tipos, clíticos, siglas e iniciais,
  endereços, identificadores e números;
- `test_lexicon.py`: o morphy num léxico escrito no teste (regras aplicadas uma vez e em ordem, listas de
  exceções, a própria palavra), a escolha de um lema e os seus empates, palavras com hífen, e os leitores dos
  arquivos de índice e de exceções do WordNet;
- `test_collection.py`: o leitor de CSV, a linha malformada, as duplicadas, a descrição e a lista de
  stopwords, no Capybara Courier;
- `test_pipeline.py`: os cinco passos em frases com tokens e lemas conhecidos, e os três arquivos em disco:
  as suas chaves, as suas contagens e os mesmos bytes numa segunda execução;
- `test_note.py`: os exemplos resolvidos do texto de conceitos, nos dois idiomas, contra o programa;
- `test_cli.py`: cada comando de ponta a ponta, os erros que dizem o que fazer, e a demonstração, que "roda
  sem entrada e passa em todas as suas checagens";
- `test_wordnet.py` (com o WordNet baixado): o tamanho do WordNet 3.0, e o morphy comparado com o do NLTK
  3.10 em mais de 300.000 pares de uma palavra e uma classe gramatical, com os lemas e a ordem deles iguais;
- `test_collection_cbc.py` (com os dois arquivos baixados): a coleção inteira lida, descrita e processada,
  com as contagens que este README e o texto de conceitos informam.

Uma falha imprime o teste e a diferença; `build/unit.txt` guarda a execução inteira.

```sh
./run machine-learning/covid-news-preprocessing test
```

## Limitações

- Não há etiquetador morfossintático: o lema de uma palavra é escolhido pelos sentidos que o WordNet
  etiquetou, não pela frase, então *leaves* é sempre *leave* e *according* é *accord*.
- O WordNet 3.0 não conhece as palavras da pandemia, nem a maioria dos nomes; eles ficam como estão, em
  minúsculas, e um nome que parece plural pode perder o *s*.
- Palavras com hífen que o WordNet não conhece têm só a última parte lematizada, o que transforma adjetivos
  feitos de particípios em verbos (*long-awaited* → *long-await*).
- Palavras coladas no texto coletado não são separadas.
- A lista de stopwords remove algumas palavras de conteúdo e verbos comuns e deixa *say*, o lema mais
  frequente.
- Duplicatas exatas são descartadas, mas artigos que só compartilham o texto ficam.
- Só o inglês é tratado: o tokenizador separa clíticos do inglês, e o léxico é inglês.
- O spaCy não está na imagem `python`, então os seus tokens e lemas não são comparados com estes.

## Além do enunciado

- **O morphy a partir dos próprios arquivos do WordNet**, comparado com o do NLTK em mais de 300.000 pares:
  `./run machine-learning/covid-news-preprocessing test` (`test_wordnet.py`).
- **Uma classe gramatical escolhida pelos sentidos etiquetados** em vez do substantivo que os lematizadores
  usam por padrão: `run lemma leaves testing better` lista cada candidato e marca o escolhido.
- **Siglas separadas das stopwords**, para que a organização fique enquanto o pronome sai: `run text "WHO
  told us"`.
- **Estatísticas do vocabulário depois de cada passo**, e as palavras mais frequentes antes e depois:
  `run stats`.
- **Uma ferramenta de terminal para olhar por dentro**: `run show <id>` segue um artigo por todos os passos,
  `run check` prepara a conferência manual, `run text` e `run lemma` explicam qualquer frase ou palavra.
- **Uma saída reproduzível**: os mesmos bytes a partir da mesma entrada, com um manifesto que registra os
  checksums da coleção e do WordNet.
- **Uma demonstração em sete cenas**, cada uma com a sua checagem:
  `./run machine-learning/covid-news-preprocessing demo`.

## Referências

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- MANNING, C. D.; RAGHAVAN, P.; SCHÜTZE, H. Introduction to Information Retrieval. Cambridge University
  Press, 2008.
- BIRD, S.; KLEIN, E.; LOPER, E. Natural Language Processing with Python. O'Reilly, 2009.
- FELLBAUM, C. (org.). WordNet: An Electronic Lexical Database. MIT Press, 1998.
- MILLER, G. A. WordNet: a lexical database for English. Communications of the ACM, 38(11), 1995.
- PORTER, M. F. An algorithm for suffix stripping. Program, 14(3), 1980.
- NOTHMAN, J.; QIN, H.; YURCHAK, R. Stop Word Lists in Free Open-source Software Packages. NLP-OSS, 2018.
- Universidade de Princeton, morphy(7WN); scikit-learn 1.9, Using stop words; NLTK 3.10.4, o leitor do
  WordNet.

Veja as [referências de aprendizado de máquina](../../docs/references/machine-learning.md) para os ISBNs,
DOIs e links.
