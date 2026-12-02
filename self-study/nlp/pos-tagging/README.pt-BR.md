[English](README.md) · **Português**

# Etiquetagem morfossintática

Um etiquetador que dá a cada palavra de uma frase em português a sua classe gramatical, feito como um modelo
oculto de Markov: as palavras são vistas, as etiquetas estão ocultas, e o Viterbi acha a melhor sequência. Ele
aprende do treebank Bosque, adivinha as etiquetas de palavras que nunca viu pela terminação e pela forma delas, e
acerta 94,94% das palavras do arquivo de teste, contra 86,27% da etiqueta mais frequente de cada palavra. Um
prompt etiqueta e colore o que se digita.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; o decodificador do trabalho [modelos ocultos de Markov](../../bayesian-and-stochastic/hidden-markov-models/README.pt-BR.md); NLTK como referência; ruff; unittest |
| Roda em | `python` |

Python é a linguagem dos modelos ocultos de Markov que este trabalho reaproveita, e o NumPy guarda as tabelas de
probabilidades como vetores e matrizes comuns.

## O que pede

Um estudo da etiquetagem morfossintática do português com um modelo oculto de Markov.

- ler um corpus anotado público, com a licença registrada, em frases de treino e frases separadas;
- estimar as transições entre etiquetas e as emissões de palavras, com suavização;
- tratar as palavras que não estão no texto de treino pelo sufixo e pelas maiúsculas;
- decodificar com o Viterbi no espaço dos logaritmos;
- dar a acurácia em todas as palavras e nas desconhecidas, com a matriz de confusão das etiquetas;
- comparar com o etiquetador que sempre dá a uma palavra a etiqueta mais frequente dela;
- conferir o Viterbi com todas as sequências de etiquetas em frases curtas, e comparar com uma biblioteca de
  referência.

## Como rodar

### O corpus

O corpus é o [treebank português Bosque](https://github.com/UniversalDependencies/UD_Portuguese-Bosque) do
Universal Dependencies, release r2.19, com a licença CC BY-SA 4.0: texto de jornais do Brasil e de Portugal,
separado em palavras sintáticas, cada uma com uma das 17 etiquetas universais. Os três arquivos são usados como
o treebank os divide: 7.018 frases para contar, 1.172 para escolher os parâmetros e 1.167 para medir. Eles não
estão no repositório: baixe-os uma vez, da raiz, com o script que confere o SHA-256 (veja
[datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque ud-portuguese-bosque-dev ud-portuguese-bosque-test
```

Com Python 3.11 ou mais novo, `python3 tools/fetch_dataset.py` funciona do mesmo jeito. Os arquivos ficam em
`data/`, que o Git ignora. Sem eles, `--sample` usa o texto de exemplo do trabalho: 45 frases inventadas e
etiquetadas à mão sobre uma vila de patos, [de que aprender](samples/vila-marreca-train.txt), e
[12 em que medir](samples/vila-marreca-test.txt). O demo usa só esse texto, e os dois testes que leem o
treebank são pulados quando ele não está lá.

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/nlp/pos-tagging test                                # ruff e os 54 testes
./run self-study/nlp/pos-tagging run                                 # um prompt que etiqueta cada frase
./run self-study/nlp/pos-tagging run tag "O canto do sapo é horrível, mas eu canto."   # uma frase, palavra por palavra
./run self-study/nlp/pos-tagging run evaluate                        # acurácia, matriz de confusão e erros
./run self-study/nlp/pos-tagging run compare --nltk                  # cada acréscimo ao modelo, e o NLTK
./run self-study/nlp/pos-tagging run tune                            # outros parâmetros no arquivo de desenvolvimento
./run self-study/nlp/pos-tagging demo                                # seis cenas, cada uma conferida
./run self-study/nlp/pos-tagging shell                               # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--sample` para o texto
de exemplo; `tag`, `evaluate` e `tune` aceitam `--order 2` para bigramas de etiquetas no lugar de trigramas, e
`evaluate` e `compare` aceitam `--part dev` para medir no arquivo de desenvolvimento. `--no-color` (antes do
comando) ou a variável `NO_COLOR` desliga as cores, e `python -m postag --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install nltk` para a comparação; ruff para as conferências de formato e lint; o repositório inteiro, porque o decodificador está em outra pasta | `python3 -m postag`, `python3 -m postag evaluate`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou o `uv` | `uv run --no-project --with numpy python -m postag` e `uv run --no-project --with numpy --with nltk python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, NLTK 3.10.4, ruff
0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho tem Python só pelo `uv`, sem NumPy.

### Exemplo

Uma frase com palavras inventadas, etiquetada pelo modelo de trigramas treinado no treebank. *Na* e *da* viram
*em a* e *de a*, como no corpus, e a última coluna de números é a probabilidade da etiqueta dada a frase
inteira:

```text
$ ./run self-study/nlp/pos-tagging run tag "O marrecólogo Anacleto quaquejou calmamente na inauguração da patolândia."
O/DET marrecólogo/NOUN Anacleto/PROPN quaquejou/VERB calmamente/ADV em/ADP a/DET inauguração/NOUN de/ADP a/DET patolândia/NOUN ./PUNCT

word         tag    meaning                     P(tag)
O            DET    determiner or article        1.000
marrecólogo  NOUN   noun                         0.963  new word
Anacleto     PROPN  proper noun                  0.877  new word
quaquejou    VERB   verb                         0.998  new word
calmamente   ADV    adverb                       1.000
em           ADP    preposition                  0.991
a            DET    determiner or article        1.000
inauguração  NOUN   noun                         1.000
de           ADP    preposition                  0.994
a            DET    determiner or article        0.997
patolândia   NOUN   noun                         0.984  new word
.            PUNCT  punctuation                  1.000
```

A comparação no arquivo de teste, com cada acréscimo ao modelo numa linha própria:

```text
$ ./run self-study/nlp/pos-tagging run compare --nltk
Text: the Bosque treebank
  training  7,018 sentences  171,776 words
  test      1,167 sentences   27,604 words

tagger                      all words      known    unknown  sentences
most frequent tag              86.27%     92.08%     27.82%     11.91%
bigram, rare words only        92.08%     95.08%     61.92%     27.93%
bigram, with the shape         93.49%     95.10%     77.35%     34.36%
bigram, with the suffix        93.71%     95.23%     78.44%     35.48%
bigram, with both              94.55%     95.34%     86.57%     39.59%
trigram, with both             94.94%     95.55%     88.78%     43.19%
NLTK, bigram HMM               89.66%     94.21%     43.85%     18.17%
NLTK, TnT trigrams             93.90%     94.97%     83.05%     34.62%
```

O `evaluate` imprime a matriz de confusão das 16 etiquetas do arquivo de teste, a precisão, a revocação e o F1 de
cada etiqueta, e os erros com as palavras em que eles acontecem:

```text
Most frequent mistakes:
real   given   times  seen most in
SCONJ  PRON      107  que, se, a
PRON   SCONJ      92  que, se, a, uns
NOUN   PROPN      75  união, e-mail, justiça, prioridade
NOUN   ADJ        74  alvo, antitruste, cliente, palestinianos
ADJ    VERB       72  feito, previsto, rápidas, abertos
```

## Conceitos

- **O modelo.** $`P(w, t) = \prod_i P(t_i \mid t_{i-1})\, P(w_i \mid t_i) \cdot P(\text{fim} \mid t_n)`$: as
  etiquetas são os estados e as palavras os símbolos. As frases de treino têm as etiquetas, então aprender é
  contar.
- **Uma suavização para tudo.** $`\hat p_k = (n_k + s\,p_k)/(n + s)`$, contagens mais uma priori que vale $s$
  observações imaginadas. A priori de um trigrama é o bigrama, a de um bigrama a parte de cada etiqueta, e a de
  uma palavra a forma dela.
- **Palavras pela regra de Bayes.** $P(w \mid t) \propto P(t \mid w)/P(t)$, então uma palavra nunca vista só
  precisa de $P(t \mid w)$.
- **Palavras desconhecidas.** $P(t \mid w)$ vem das palavras raras do texto de treino com a mesma forma
  (maiúscula, algarismos, primeira palavra) e a mesma terminação, de nenhuma letra até oito.
- **Trigramas como pares.** Um estado é um par de etiquetas, 306 ao todo, e o mesmo Viterbi roda neles.
- **Confiança.** O forward e o backward dão a probabilidade de cada etiqueta dada a frase inteira.

A explicação completa, com três frases resolvidas à mão, está em
[etiquetagem morfossintática](../../notes/part-of-speech-tagging.pt-BR.md), e os algoritmos estão em
[modelos ocultos de Markov](../../notes/hidden-markov-models.pt-BR.md).

## Testes

O `tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras do
`ruff.toml`, e os 54 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_tagger.py`: as etiquetas do Viterbi e as probabilidades delas contra a pontuação de todas as sequências
  de etiquetas, pela definição, para bigramas e trigramas: 2.197 sequências para as três primeiras palavras de
  cada uma de 12 frases e 28.561 para *Eu canto o canto*; e o que as tabelas de transição somam;
- `test_reference.py`: as mesmas tabelas dadas ao `nltk.tag.hmm` dão as mesmas etiquetas e a mesma pontuação
  para todas as frases separadas do texto de exemplo, e as estimativas sem suavização são as do treino
  supervisionado dele;
- `test_lexicon.py`: a estimativa com uma priori, também contra a posteriori Beta-Binomial, as formas, e os
  palpites para palavras nunca vistas;
- `test_evaluate.py`: as medidas em quatro palavras contadas à mão, e todos os modelos acima da linha de base no
  texto de exemplo;
- `test_corpus.py` e `test_text.py`: os dois leitores, com as contrações, e as frases digitadas;
- `test_note.py`: todos os números do exemplo resolvido do texto de conceito;
- `test_cli.py`: a interface de ponta a ponta, contra `tests/expected/`, o prompt com linhas por um pipe, a
  mensagem para um corpus que falta, e o demo;
- `test_treebank.py`: os tamanhos dos três arquivos e as acurácias deste README, até quatro casas decimais.
  Estes dois testes só rodam quando o corpus foi baixado.

```sh
./run self-study/nlp/pos-tagging test
```

## Limitações

- As palavras já vêm separadas no treebank, e as acurácias são medidas nessa separação. Numa frase digitada, as
  contrações são desfeitas por uma tabela do que o texto de treino mais faz, então *nos* é sempre *em os*, e a
  separação das palavras é uma expressão regular.
- O contexto é de uma ou duas etiquetas. *Que* como conjunção ou como pronome pede a estrutura da frase, e é o
  maior grupo de erros.
- O treebank é texto de jornal, com 3.855 das 7.018 frases de treino de Portugal e as outras do Brasil. O
  arquivo de treino nunca tem *nada* como verbo, então *O pato não nada nada* sai errado com ele, e certo com o
  texto de exemplo.
- $P(w \mid t)$ é usada sem o fator $P(w)$, que não muda as melhores etiquetas. Por isso a pontuação de uma
  frase não é a probabilidade dela, e não pode ser comparada entre frases.
- O texto de exemplo é pequeno, e as suas 12 frases separadas foram escritas pela mesma mão que as outras 45: as
  acurácias nele mostram que o programa funciona e não dizem nada sobre o português.
- O decodificador de trigramas passa por todos os pares de estados, possíveis ou não: o arquivo de teste leva
  cerca de três segundos.
- Os parâmetros foram escolhidos um de cada vez no arquivo de desenvolvimento, e não por uma busca completa.

## Além do enunciado

- **Trigramas ao lado de bigramas**, com o mesmo decodificador: `run evaluate --order 2` e `run evaluate`.
- **Um prompt que etiqueta e colore** cada frase digitada, com as contrações desfeitas: `run`.
- **A probabilidade de cada etiqueta**, em vermelho abaixo de 0,9, e uma marca em cada palavra nova:
  `run tag "..."`.
- **Quanto vale cada acréscimo**, forma, sufixo e contexto, e dois etiquetadores do NLTK nos mesmos arquivos:
  `run compare --nltk`.
- **A busca dos parâmetros** no arquivo de desenvolvimento: `run tune`.
- **Um demo roteirizado** em seis cenas, cada uma conferida, sem o corpus: `demo`.

## Referências

- BRANTS, T. TnT: a statistical part-of-speech tagger. Proceedings of the Sixth Conference on Applied Natural
  Language Processing, 224–231, 2000.
- DE MARNEFFE, M.-C. et al. Universal Dependencies. Computational Linguistics, 47(2), 255–308, 2021.
- RADEMAKER, A. et al. Universal Dependencies for Portuguese. Depling 2017, 197–206, 2017.
- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
- NLTK 3.10, `nltk.tag.hmm` e `nltk.tag.tnt`.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
