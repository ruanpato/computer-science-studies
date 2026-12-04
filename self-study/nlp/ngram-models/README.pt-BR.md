[English](README.md) · **Português**

# Modelos de linguagem de n-gramas

Modelos de linguagem que dão a probabilidade da próxima palavra a partir das $n - 1$ palavras anteriores,
contados num corpus em português com marcadores de início e de fim de frase, suavizados por Laplace (soma
um), soma $k$ e Kneser-Ney, medidos pela perplexidade num texto separado, e usados para escrever frases a
partir de uma semente e para sugerir a próxima palavra. Os mesmos modelos também rodam sobre letras em vez
de palavras.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo com a biblioteca padrão e NumPy; NLTK como referência dos testes; ruff; unittest |
| Roda em | `python` |

Python e NumPy deixam cada fórmula visível em poucas linhas de código, e o NumPy guarda a distribuição sobre
o vocabulário inteiro quando o programa sorteia ou ordena palavras.

## O que pede

Um estudo de modelos de linguagem de n-gramas num corpus público em português.

- tokenizar um corpus, dividi-lo em partes de treino, validação e teste, e registrar a licença dele;
- contar unigramas, bigramas e trigramas com marcadores de início e de fim de cada frase;
- suavizar as contagens com Laplace e com Kneser-Ney interpolado;
- calcular a perplexidade da parte de teste para cada ordem e cada método de suavização;
- gerar texto sorteando do modelo com uma semente;
- explicar os modelos e os dois métodos de suavização com fórmulas;
- conferir as probabilidades com valores calculados à mão num corpus minúsculo, conferir que somam um em
  todo contexto, e comparar a implementação com uma biblioteca de referência nos mesmos dados.

## Como rodar

### O corpus

O corpus é o arquivo de treino do [treebank Bosque do português](https://github.com/UniversalDependencies/UD_Portuguese-Bosque)
do Universal Dependencies, versão r2.19: 7.018 frases de textos de jornal do Brasil e de Portugal,
11.291.250 bytes, sob a licença CC BY-SA 4.0. Ele não está no repositório: baixe-o uma vez, da raiz, com o
script que confere o SHA-256 (veja [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque    # ou: python3 tools/fetch_dataset.py ud-portuguese-bosque
```

O arquivo fica em `data/ud-portuguese-bosque/`, que o Git ignora. O programa lê só a linha `# text = ...` de
cada frase e faz a tokenização por conta própria. Sem o corpus, `--sample` usa o
[texto de exemplo](samples/vila-marreca.txt) do trabalho, 30 frases inventadas sobre uma vila de patos; os
testes leem só esse texto e o corpus minúsculo escrito neles.

### Em contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/nlp/ngram-models test                                  # ruff e os 63 testes
./run self-study/nlp/ngram-models run compare                           # perplexidade por ordem e método
./run self-study/nlp/ngram-models run generate --order 3 --seed 2026    # três frases de um modelo de trigramas
./run self-study/nlp/ngram-models run suggest não há                    # as palavras mais prováveis depois de "não há"
./run self-study/nlp/ngram-models run                                   # um prompt que sugere a próxima palavra
./run self-study/nlp/ngram-models run counts --order 3 --top 15         # os trigramas mais frequentes
./run self-study/nlp/ngram-models demo                                  # sete cenas, cada uma conferida
./run self-study/nlp/ngram-models shell                                 # um shell na imagem python
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--sample` para o texto
de exemplo, `--corpus ARQUIVO` para outro arquivo `.conllu` ou de texto puro (a variável `NGRAM_CORPUS` faz o
mesmo), `--unit letters` para modelos de letras, `--seed` para a divisão e `--min-count` para a palavra mais
rara mantida (2 por padrão). `generate` e `suggest` aceitam `--order`, `--method` (`mle`, `laplace`, `add-k`,
`kn`, `kn-backoff`) e `--parameter` ($k$ ou $d$). `--no-color` (antes do comando) ou a variável `NO_COLOR`
desliga as cores, e `python -m ngram --help` lista as opções.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install nltk` para os testes de comparação; ruff para as verificações de formato e lint | `python3 -m ngram compare`, `python3 -m ngram demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m ngram compare` e `uv run --no-project --with numpy --with nltk python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, ruff 0.17.6).
Nada rodou direto na máquina: a máquina Windows deste trabalho tem Python só pelo `uv`, sem NumPy.

### Exemplo

A comparação no corpus, como `./run self-study/nlp/ngram-models run compare` a imprimiu, com a menor
perplexidade de teste de cada ordem em verde:

```text
Text: the corpus pt_bosque-ud-train.conllu
  training      5,614 sentences   133,191 tokens
  validation      702 sentences    17,657 tokens
  test            702 sentences    16,845 tokens
  vocabulary    8,000 targets (with </s> and <unk>)

order  method          chosen       validation        test
    1  MLE                               308.8       321.6
    1  Laplace         k = 1             314.2       326.8
    1  add-k           k = 0.001         308.8       321.6
    1  KN interpolated d = 0.5           308.8       321.6
    1  KN backoff      d = 0.5           308.8       321.6
    2  MLE                                 inf         inf
    2  Laplace         k = 1             848.2       892.8
    2  add-k           k = 0.005         282.1       307.8
    2  KN interpolated d = 0.75          137.6       146.5
    2  KN backoff      d = 0.6           140.0       149.1
    3  MLE                                 inf         inf
    3  Laplace         k = 1           3,570.6     3,634.2
    3  add-k           k = 0.002       1,241.4     1,300.7
    3  KN interpolated d = 0.85          129.5       136.4
    3  KN backoff      d = 0.7           137.6       144.4

Perplexity per token; k and d were chosen on the validation part. Lower is better.
```

O que a tabela mostra:

- Sem suavização, um único bigrama da parte de teste que o treino nunca viu dá probabilidade zero ao texto
  inteiro, e a perplexidade é infinita.
- Laplace piora quando a ordem cresce: somar um a cada um dos $|V| = 8.000$ seguidores de um contexto visto
  poucas vezes entrega quase toda a probabilidade a palavras que nunca vieram depois dele. Um $k$ pequeno,
  escolhido na parte de validação, ajuda, mas não o bastante.
- Kneser-Ney melhora de bigramas para trigramas (146,5 para 136,4), e a interpolação ganha do backoff em
  todas as ordens. Com `--orders 1 2 3 4`, o modelo de 4-gramas dá 137,2: em 133 mil tokens, três palavras
  de contexto já são raras demais para ajudar.

O prompt no texto de exemplo, com duas linhas enviadas pela entrada:

```text
$ printf 'O pato\nA pata Gertrudes\n\n' | ./run self-study/nlp/ngram-models run --sample
> O pato
  quincas 0.969   . 0.003   e 0.002   o 0.002   da 0.001
> A pata Gertrudes
  nada 0.095   reclama 0.093   . 0.030   e 0.023   o 0.018
```

## Conceitos

- **Modelo de n-gramas.** A regra da cadeia escreve $P(w_1 \dots w_m)$ como o produto de
  $P(w_i \mid w_1 \dots w_{i-1})$; um modelo de n-gramas guarda só as últimas $n - 1$ palavras de cada
  histórico. Cada frase recebe $n - 1$ marcadores de início `<s>` e um marcador de fim `</s>`, que é previsto
  como uma palavra.
- **Vocabulário.** As palavras vistas pelo menos `--min-count` vezes, mais `</s>` e `<unk>`, que representa
  todas as outras, para que o texto de teste nunca encontre uma palavra que o modelo não sabe pontuar.
  O [tokenizador por codificação de pares de bytes](../bpe-tokenizer/README.pt-BR.md) corta as palavras raras em partes e
  dispensa o `<unk>`.
- **Máxima verossimilhança.** $`P(w \mid h) = c(h\,w)/c(h)`$: todo n-grama não visto recebe zero.
- **Laplace e soma $k$.** $`P(w \mid h) = (c(h\,w) + k)/(c(h) + k|V|)`$; Laplace é $k = 1$.
- **Kneser-Ney.** Subtrai um desconto $d$ de cada contagem e dá a massa retirada a uma ordem mais baixa,
  cujas contagens são *contagens de continuação*: em quantos contextos diferentes uma palavra aparece, não
  quantas vezes. A forma interpolada sempre mistura a ordem mais baixa; a forma de backoff usa-a só para os
  n-gramas não vistos.
- **Perplexidade.** $`\mathrm{PP} = \exp\!\big(-\frac{1}{N}\sum_i \ln P(w_i \mid h_i)\big)`$ sobre os $N$ tokens
  do texto de teste: o número de palavras igualmente prováveis entre as quais o modelo escolhe, em média.
- **Geração.** Cada palavra é sorteada de $P(\cdot \mid h)$ com `numpy.random.default_rng(seed)`, até `</s>`.

A explicação completa, com as fórmulas em LaTeX e um corpus de três frases resolvido à mão, está em
[Modelos de linguagem de n-gramas](../../notes/ngram-language-models.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três verificações: `ruff format --check`, `ruff check` com as regras de
`ruff.toml`, e os 63 testes de `tests/` com unittest, cada um com o nome do que mostra. Nenhum deles precisa
do corpus.

- `test_text.py`: tokens para clíticos, números e pontuação, o divisor de frases, os leitores de texto puro
  e de CoNLL-U, e as letras;
- `test_counts.py`: o vocabulário, o preenchimento e as contagens brutas e de continuação do corpus
  'o gato come', 'o pato come', 'o gato dorme', conferidas à mão;
- `test_models.py`: nesse corpus, as probabilidades de MLE, Laplace, soma $k$ e Kneser-Ney (interpolado, com
  backoff, e com o nível de unigramas que o NLTK usa) e a perplexidade de 'o pato dorme', contra frações
  calculadas à mão;
- `test_properties.py`: no texto de exemplo e em 25 corpora sorteados, toda distribuição de todo modelo
  suavizado das ordens 1 a 4 soma um e não tem zero, em contextos vistos e não vistos; um $k$ enorme dá a
  perplexidade $|V|$ do modelo uniforme; a divisão e a perplexidade se reproduzem; a mesma semente dá as
  mesmas frases; o MLE só escreve trigramas que viu; e as frequências sorteadas seguem a distribuição;
- `test_reference.py`: a comparação com o `nltk.lm` do NLTK (`MLE`, `Laplace`, `KneserNeyInterpolated`) nos
  mesmos n-gramas do texto de exemplo: toda probabilidade, em contextos vistos e não vistos, das ordens 1 a
  3 para MLE e Laplace e 2 a 4 para Kneser-Ney, e a perplexidade de frases separadas, com 12 casas decimais;
- `test_cli.py`: a interface de ponta a ponta, a tabela de comparação e as frases geradas contra
  `tests/expected/`, o prompt com linhas enviadas pela entrada, a mensagem para o corpus ausente, e a demo.

A comparação com o NLTK 3.10.4 ajusta duas definições às do NLTK: o $|V|$ dele também conta `<s>` e
`<UNK>`, e o `KneserNeyInterpolated` dele termina na própria distribuição de continuação dos unigramas,
$`N_{1+}(\cdot\,w)/N_{1+}(\cdot\,\cdot)`$, sem desconto e sem a distribuição uniforme por baixo, então uma palavra
nunca vista depois de outra recebe probabilidade 0. As duas são opções dos modelos daqui (`vocab_size` e
`lowest="plain"`).

```sh
./run self-study/nlp/ngram-models test
```

## Limitações

- As palavras são passadas para minúsculas, então o texto gerado não tem nomes próprios com maiúscula, e o
  tokenizador é uma expressão regular: ele não separa contrações como "do" em "de o", como o treebank faz.
- O divisor de frases de texto puro só corta em `.`, `!` ou `?` antes de letra maiúscula; abreviações como
  "Sr. Quincas" são cortadas em duas. O corpus já vem dividido em frases.
- Só o arquivo de treino do Bosque é baixado, e o programa o divide nas suas próprias três partes; os
  arquivos de desenvolvimento e de teste do treebank não são usados.
- As contagens ficam em dicionários do Python: o modelo de trigramas do corpus leva alguns segundos para ser
  montado, e a comparação inteira cerca de 25 segundos. Um corpus de milhões de frases pediria vetores ou
  uma trie.
- O desconto $d$ é um número só para toda ordem e contagem; o Kneser-Ney modificado, com três descontos por
  ordem, não está implementado.
- `<unk>` não é sugerido, e só é gerado por um modelo sem suavização que não viu outra coisa depois de um
  contexto; as frases geradas mostram o pouco que um modelo de trigramas lembra, e
  muitas vezes param no meio de uma ideia. O [transformer](../transformer/README.pt-BR.md) olha mais para trás, e é
  comparado com estes modelos nos mesmos tokens.

## Além do enunciado

- **Uma tabela de comparação** de toda ordem e método, com $k$ e $d$ escolhidos na parte de validação:
  `./run self-study/nlp/ngram-models run compare --orders 1 2 3 4`.
- **Backoff ao lado da interpolação**: Kneser-Ney nas duas formas, com o peso de backoff $\alpha(h)$
  calculado para que toda distribuição some um.
- **Um prompt que sugere a próxima palavra**: `./run self-study/nlp/ngram-models run`, ou
  `run suggest não é`.
- **Modelos de letras** com `--unit letters`: as mesmas contagens e suavizações sobre caracteres, com `_`
  entre as palavras. As frequências de letras e de pares de letras são o caso mais simples destes modelos, e
  a pontuação que o trabalho de
  [quebrar uma cifra de substituição](../../../security/breaking-substitution/README.pt-BR.md) usa.
- **Uma demo roteirizada** em sete cenas, cada uma conferida: `./run self-study/nlp/ngram-models demo`.

## Referências

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009.
- MANNING, C. D.; SCHÜTZE, H. Foundations of Statistical Natural Language Processing. MIT Press, 1999.
- KNESER, R.; NEY, H. Improved backing-off for M-gram language modeling. ICASSP 1995, vol. 1, 181–184.
- CHEN, S. F.; GOODMAN, J. An empirical study of smoothing techniques for language modeling. Computer
  Speech & Language, 13(4), 359–393, 1999.
- NLTK 3.10, `nltk.lm`.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
