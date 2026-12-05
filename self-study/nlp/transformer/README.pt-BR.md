[English](README.md) · **Português**

# Atenção e um transformer pequeno do zero

Um modelo de linguagem no formato do GPT, pequeno o bastante para treinar num notebook e para ler de uma vez. A atenção é escrita
primeiro em NumPy e depois em PyTorch, sem nenhuma camada da biblioteca além das lineares, e um modelo de 2,2 milhões de
parâmetros aprende com oito romances de Machado de Assis. Ele continua um texto, mostra para onde cada cabeça olha e é medido ao
lado dos n-gramas desta área: num romance que ele não leu, gasta 1,88 bit por caractere, e o melhor 4-grama, 1,94.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy e PyTorch; matplotlib para os gráficos; as subpalavras do [tokenizador](../bpe-tokenizer/README.pt-BR.md) e os modelos de Kneser-Ney dos [n-gramas](../ngram-models/README.pt-BR.md); ruff; unittest |
| Roda em | `python` |

Está escrito em Python porque o tokenizador e os modelos de n-gramas que ele reaproveita são pacotes em Python, e o PyTorch
calcula as derivadas.

## O que pede

Um estudo do que há dentro de um modelo de linguagem, com a atenção escrita à mão.

- escolher um texto curto com licença clara e baixá-lo com um script que confere a soma de verificação;
- escrever a atenção por produto escalar com escala e a atenção com várias cabeças e máscara causal, em NumPy e em PyTorch, sem o
  transformer da biblioteca;
- montar o bloco de um decodificador com atenção, uma rede densa, somas residuais e normalização de camada, com embeddings de
  tokens e de posições, para subpalavras e para caracteres;
- treinar no texto e desenhar as perdas do treino e da validação;
- gerar texto com uma temperatura e com top-k;
- mostrar que nenhuma posição vê uma posterior, que a atenção é a da biblioteca e que a perda cai com uma semente fixa;
- explicar cada parte com a sua fórmula, e o que separa este modelo dos grandes.

## Como rodar

### O texto

O texto são os dez romances de Joaquim Maria Machado de Assis (1839–1908), no corpus `machado` dos [dados do
NLTK](https://www.nltk.org/nltk_data/), cujo registro dá a licença "Public Domain". Ele não está no repositório: baixe uma vez, a
partir da raiz, com o script que confere o SHA-256 (veja [datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py machado
```

Com o Python 3.11 ou mais novo, `python3 tools/fetch_dataset.py` funciona do mesmo jeito. Oito romances ensinam, um escolhe os
pesos que ficam (*Casa Velha*) e um mede no fim (*Memorial de Aires*). A grafia é a da edição. O outro texto, `--corpus village`,
é inventado pelo [village.py](transformer/village.py) e não precisa de arquivo: são os achados e perdidos da rádio de Vila
Marreca, onde o fim de cada aviso repete a coisa e o dono do começo. A demo e os testes o usam.

### Num contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a preparação da primeira vez):

```sh
./run self-study/nlp/transformer test                                    # o ruff e os 72 testes
./run self-study/nlp/transformer demo                                    # sete cenas, cada uma conferida, sem o dataset
./run self-study/nlp/transformer run train                               # subpalavras dos romances, cerca de uma hora
./run self-study/nlp/transformer run train --tokens characters           # caracteres, cerca de 25 minutos
./run self-study/nlp/transformer run                                     # um prompt que continua o que se digita
./run self-study/nlp/transformer run generate --top-k 40 "Capitu"        # um texto
./run self-study/nlp/transformer run attention --layer 1 --head 4 "— Capitu, disse Bentinho"   # um mapa
./run self-study/nlp/transformer run compare                             # os dois modelos ao lado dos n-gramas
./run self-study/nlp/transformer run time                                # com o cache e sem ele
./run self-study/nlp/transformer run plot                                # as perdas e os mapas, em build/plots/
./run self-study/nlp/transformer shell                                   # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Todo comando menos o `demo` aceita `--corpus village`, que
treina o modelo dele na hora em menos de um minuto, e todos menos o `compare` aceitam `--tokens characters`. O `generate` e o
prompt aceitam `--temperature`, `--top-k`, `--length` e `--seed`, e o `train` aceita os ajustes: `--steps`, `--batch`,
`--context`, `--width`, `--heads`, `--layers`, `--vocabulary`, `--dropout`, `--rate` e `--seed`. `--no-color` (antes do comando)
ou a variável `NO_COLOR` desliga as cores, e `python -m transformer --help` lista os comandos.

### Nativamente

| Sistema | O que precisa | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy torch`; `pip install matplotlib` para os gráficos e os testes; o ruff para as conferências de formato e de lint; o repositório inteiro, porque o tokenizador e os n-gramas estão em outras pastas | `python3 -m transformer`, `python3 -m transformer demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | os mesmos |
| Windows | o mesmo, no PowerShell, ou o `uv` | `uv run --no-project --with numpy --with torch python -m transformer demo` e `uv run --no-project --with numpy --with torch --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, PyTorch 2.15.0 para o processador,
ruff 0.17.6). Nada rodou nativamente: a máquina com Windows deste trabalho só tem Python pelo `uv`, sem o PyTorch.

### Exemplo

O prompt e o `generate` continuam o que recebem. `■` é o fim de um texto, que o modelo também vê antes do primeiro token, e `␣` é
um espaço. No mapa, uma cabeça da primeira camada que junta os pedaços de uma palavra: `inho` olha para `ent`, e `ent` para `␣B`.

```text
$ ./run self-study/nlp/transformer run generate --top-k 10 --temperature 0.5 --length 60 --seed 3 "— Não me diga isso"
— Não me diga isso?
— Queres?
— Não é preciso. E querer?
— Não, não!
— Não sei.
— Amanhã, eu, que me peço de mim, e não quero ver que me não.
— Pois não.
— Porque

$ ./run self-study/nlp/transformer run attention --layer 1 --head 4 "— Capitu, disse Bentinho"
Each row shares 100% among the columns: ░ from 5%, ▒ from 20%, ▓ from 40%, █ from 70%.

layer 1, head 4
           0         5
  0       ■██
  1       —▒▒██
  2 ␣Capitu░░██░░
  3       ,░░▒▒▓▓░░
  4  ␣disse  ▒▒▒▒▒▒░░
  5      ␣B  ▒▒▒▒▒▒░░░░
  6     ent░░  ░░    ▓▓░░
  7    inho    ░░  ░░░░▓▓
the last position looks at 60% on 'ent' (6), 14% on '␣B' (5), 6% on '␣disse' (4)
```

## Resultados

Tudo com a semente 0, em quatro threads de um notebook com um Intel i7 de 13ª geração que também fazia outras coisas, e por isso
os tempos são só uma ordem de grandeza.

### Nos romances de Machado de Assis

| | subpalavras | caracteres |
|---|---:|---:|
| vocabulário | 2.048 | 124 |
| contexto | 128 tokens | 128 caracteres |
| camadas, cabeças, largura | 4, 6, 192 | 4, 6, 192 |
| parâmetros | 2.194.560 | 1.825.152 |
| dropout | 0,2 | 0,1 |
| tokens do texto de treino | 860.325 | 2.646.097 |
| tokens lidos em 4.000 passos de 32 janelas | 16,4 milhões | 16,4 milhões |
| tempo | 61 minutos | 25 minutos |
| menor perda de validação | 3,684 | 1,241 |
| perda no romance de teste | 4,018 | 1,323 |
| **bits por caractere no romance de teste** | **1,882** | **1,908** |

A máquina estava mais ocupada durante o treino das subpalavras, e por isso os dois tempos não comparam os modelos. O `run train`
mostra as duas curvas, aqui as das subpalavras:

```text
  training    █▆▅▄▄▃▃▃▂▂▂▂▂▂▁▁▁▁▁▁
  validation  ▆▅▄▄▃▃▃▂▂▂▂▂▂▂▂▂▂▂▂▂
  step    200   training 5.5817   validation 4.8698
  step  3,800   training 3.5624   validation 3.6836   kept
  step  4,000   training 3.5471   validation 3.6844
  test: 4.0183 nats per token, 1.882 bits per character
```

A perda de validação parou de cair nos últimos passos, em que a taxa de aprendizado é um décimo da maior. Com o dropout desligado,
o modelo de subpalavras dá 3,352 nats por token ao próprio texto de treino e 3,684 ao romance de validação. Ou seja, ele conhece
os romances que leu melhor do que os outros, e não os sabe de cor. Com os caracteres é a mesma história, com 1,198 e 1,241. O
romance de teste é mais difícil do que o de validação para os dois. O `run plot` desenha as duas perdas.

### Ao lado dos n-gramas

Os modelos de Kneser-Ney dos [modelos de n-gramas](../ngram-models/README.pt-BR.md) aprenderam com os mesmos tokens, e o desconto
deles foi o melhor de três no romance de validação:

```text
$ ./run self-study/nlp/transformer run compare
The test part of the novels of Machado de Assis

model                 tokens                   perplexity  bits per character
3-gram                124 characters                 7.12               2.832
5-gram                124 characters                 4.33               2.113
7-gram                124 characters                 3.94               1.980
transformer           124 characters                 3.75               1.908
2-gram                2,048 subwords                94.88               2.132
3-gram                2,048 subwords                64.03               1.948
4-gram                2,048 subwords                62.34               1.935
transformer           2,048 subwords                55.61               1.882
```

Uma perplexidade por token só compara modelos com os mesmos tokens. A última coluna compara todos, porque divide a surpresa do
mesmo texto entre os mesmos caracteres. O transformer é o melhor de cada grupo, e por pouco: 0,053 bit por caractere abaixo do
4-grama de subpalavras, e 0,072 abaixo do 7-grama de caracteres. Com oito romances, uma tabela de contagens com boa suavização
chega perto. O que o n-grama não faz é atravessar uma distância, e isso aparece na vila (abaixo) mais do que na média de um
romance, em que a maior parte dos próximos caracteres depende dos últimos poucos. As subpalavras vão melhor do que os caracteres
em todos os modelos: cada token tem mais texto atrás dele.

### O que ele escreve

Três textos com o mesmo começo, sem escolher, com `generate --top-k 40 --length 120 --count 3 --seed 1 "Capitu"`:

```text
-- seed 1
Capitu foi uma idéia de Virgília. D. Plácida, por que ele, sem arrancar o espírito de Luís Alves, se a fosse propósito de um aspecto, e um região de alheio, não decerto, nem de todos os que lhe fez, e os mesmos gabinetes, como se podia vir, para ele, declarou a porta dos bens de uma capolotalha de um canto de cavalo, que lhe pareceu-lhe o último e o próprio. Foi uma das belez
-- seed 2
Capitu ficou a olhar para a mesa que tinha. A declaração da promessa, não tinha nenhum aventura, nem a revolução de Luís Garcia, mas o coração parecia-lhe a sua mãe.
— Deixe-me bem, disse ele.
— Decerto.
Uma vez que a enteada ia pensando com as palavras do seu secreto.
— Antes de lhe maneiras? perguntou ela; a voz de Estácio, depois de alguns instantes de silêncio, — continuou Félix.
— Não lhe disse ele; eu
-- seed 3
Capitu foi a mais tarde que o nosso amigo lhe dera. Eles, um dos três ou três, outras, em que os sonhos davam os olhos, as mesmas pessoas que iam de um e outro, e os olhos de ambos. A dor do pai era ainda não a mesma, mas, por outra parte de lhe dar-lhe mais feita, como um sentimento de uma mulher, uma das mãos, e no crime, que, e a dedinha, e o outro lado, quando eu a minha mãe se me dissesse: 'Te a
```

As palavras são quase todas palavras, os verbos em geral concordam com os sujeitos, os diálogos abrem com um travessão e seguem
com "disse ele", e os nomes vêm dos romances. Nenhuma frase sabe aonde vai, personagens de livros diferentes se encontram, e há
palavras que não existem. Uma temperatura menor dá um texto mais limpo e mais sem graça: ele repete as expressões mais comuns do
autor.

### Para onde ele olha

Na vila se sabe qual é o lugar certo para olhar, e uma cabeça da primeira camada o acha: em `avise`, a palavra antes do dono, ela
põe 99% do peso no dono do começo, 31 tokens atrás. Nos 40 avisos de teste, o transformer acerta o dono 40 vezes e o 4-grama, 3,
com oito donos para escolher. A demo mostra esse mapa.

Nos romances não há um lugar assim, e os mapas são mais difíceis de ler. Nos primeiros 48 tokens do romance de teste, a maioria
das cabeças da primeira camada espalha o peso por tudo o que veio antes, com pouca diferença, e uma junta os pedaços de uma
palavra. Na terceira e na quarta camada há listras verticais: muitas posições seguidas olham para o mesmo token anterior, até que
outro toma o lugar dele. Isso é o que os mapas dizem; o [texto de
conceitos](../../notes/attention-and-transformers.pt-BR.md#lendo-um-mapa-de-atenção) explica o que eles não dizem.

### O cache

Sem o cache, cada token novo passa o texto inteiro pelo modelo de novo. Com ele, as chaves e os valores do passado ficam
guardados:

```text
$ ./run self-study/nlp/transformer run time
4 layers of 6 heads, width 192, context 128, 2,048 subwords, 2,194,560 parameters
median of 5 runs, 4 threads

 tokens   without cache   with cache   ratio
     32          0.04 s       0.03 s    1.4x
     64          0.09 s       0.05 s    1.7x
    127          0.26 s       0.13 s    1.9x
    256          0.61 s       0.22 s    2.8x

The text was the same with and without it.
```

Para 127 tokens, o cache lê 127 posições e o outro jeito lê $127 \cdot 128 / 2 = 8128$, 64 vezes mais, e o ganho fica longe disso:
num modelo tão pequeno, a maior parte do tempo de um passo é fixa, e uma passada por 100 posições custa pouco mais do que uma por
uma posição só. Quando o texto passa do contexto, a janela anda meio contexto de cada vez, e cada movimento calcula o cache de
novo. Os tempos mudam de uma execução para outra numa máquina ocupada; o texto, não.

## Conceitos

- **Atenção.** Cada posição pergunta com uma consulta, é achada por uma chave e entrega um valor:
  $\mathrm{softmax}(QK^{\top}/\sqrt{d}) V$. A divisão mantém os resultados do mesmo tamanho em qualquer largura.
- **A máscara causal.** Os resultados das posições posteriores viram $-\infty$ antes do softmax, e assim um texto de $t$ tokens
  treina $t$ previsões de uma vez e nenhuma vê a sua resposta.
- **Várias cabeças.** A largura é cortada em fatias, e cada uma faz a sua própria escolha.
- **Posição.** A fórmula não vê a ordem, e por isso um vetor do lugar é somado ao do token.
- **O bloco.** $x + \mathrm{atenção}(\mathrm{norma}(x))$, e depois o mesmo com uma rede densa. Cada parte soma ao vetor, e nenhuma
  o troca.
- **Treino.** Entropia cruzada do próximo token, AdamW, uma taxa que sobe e depois desce, e os pesos da menor perda de validação.
- **Geração.** Uma temperatura que afina ou achata a distribuição, os $k$ melhores tokens, e um cache de chaves e valores.
- **Bits por caractere.** A surpresa do texto inteiro dividida entre os caracteres dele, para comparar vocabulários diferentes.

A explicação completa, com exemplos resolvidos, a conta dos parâmetros e o que separa este modelo dos grandes, está em [Atenção e
transformers](../../notes/attention-and-transformers.pt-BR.md).

## O modelo, para outros trabalhos

O [model.py](transformer/model.py) não sabe nada de texto, e o [training.py](transformer/training.py) recebe os lotes de uma
função. Assim, outro trabalho pode treinar o mesmo modelo nas suas próprias sequências, como fazem as [três tarefas
pequenas](../sequence-tasks/README.pt-BR.md):

```python
import sys

sys.path.insert(0, "/work/self-study/nlp/transformer")
from transformer.model import Config, Transformer
from transformer.training import Settings, fit

model = Transformer(Config(vocabulary=28, context=25, width=64, heads=4, layers=2))
run = fit(model, draw, Settings(steps=1500))  # draw(generator) gives ids and targets
model(ids)  # the scores of every next token: (batch, t, vocabulary)
model.attention_maps(ids)  # (layers, batch, heads, t, t)
```

`Config(positions=...)` é `learned`, `sinusoidal` ou `none`, e um alvo de -100 não entra na perda.

## Testes

O `tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os 72 testes de
`tests/` com o unittest, cada um com o nome do que mostra:

- `test_attention.py`: a atenção contra o laço duplo da definição dela; NumPy e PyTorch contra `scaled_dot_product_attention` e
  `nn.MultiheadAttention`, com os mesmos pesos;
- `test_model.py`: um token posterior nunca muda uma saída anterior; o modelo contra um feito com as camadas da biblioteca; os
  gradientes contra diferenças finitas; os parâmetros contados à mão; o cache contra o texto inteiro; e uma camada sem posições,
  que vê um saco de tokens;
- `test_training.py`: a perda cai com uma semente fixa e uma regra plantada é aprendida; a mesma semente repete o treino; a taxa,
  o decaimento e os pesos que ficam;
- `test_generation.py`: a temperatura e o top-k à mão, as frequências de 3.000 sorteios, e o mesmo texto com o cache e sem ele;
- `test_evaluation.py`: cada token medido uma vez, e os n-gramas com os mesmos tokens e caracteres do transformer;
- `test_tokens.py` e `test_corpora.py`: os textos que voltam exatos, os avisos, e os romances sem as linhas da edição, que só
  rodam quando eles foram baixados;
- `test_note.py`: cada número dos exemplos resolvidos do texto de conceitos;
- `test_cli.py`: a interface de ponta a ponta, o prompt com linhas vindas de um pipe, os mapas, os gráficos, as mensagens e a
  demo.

```sh
./run self-study/nlp/transformer test
```

## Limitações

- **O texto é a prosa de um homem só, do século XIX**, com as opiniões dos seus personagens e do seu tempo sobre escravizados,
  mulheres e pobres. O modelo imita o que estiver lá. Ele não sabe que um romance é ficção, e não responde a perguntas.
- Uma semente de cada modelo foi treinada. O quanto as perdas mudam com a semente não foi medido.
- O número de passos, a taxa e o dropout vieram de umas poucas tentativas curtas no romance de validação, e não de uma busca.
- O modelo de caracteres vê 128 caracteres, umas duas linhas, e o de subpalavras, cerca de três vezes mais, e por isso uma parte
  da diferença entre os dois é o contexto.
- A parte de teste é um romance, de 280.996 caracteres com o fim do texto. Ela diz como o modelo vai neste autor, e não em
  português.
- Os n-gramas da comparação são os desta área. Um 7-grama de caracteres vê 6 caracteres, e outros maiores não foram tentados,
  porque as contagens são dicionários do Python.
- Tudo roda no processador, com números de 32 bits. Não há precisão mista, acúmulo de gradientes nem placa de vídeo.
- Outro computador pode dar outros pesos com a mesma semente, porque as somas do PyTorch dependem do processador e do número de
  threads.

## Além do enunciado

- **Mapas da atenção no terminal e em SVG**: `run attention` e `run plot`.
- **Os n-gramas da área nos mesmos tokens**, com perplexidade e bits por caractere: `run compare`.
- **Um cache de chaves e valores**, com o tempo com ele e sem ele e um teste de que o texto não muda: `run time`.
- **Um texto inventado de surpresa conhecida**, com uma dependência que nenhum n-grama atravessa: `--corpus village`.
- **A atenção em NumPy**, comparada com a do PyTorch: [attention.py](transformer/attention.py).
- **Uma demo com roteiro** de sete cenas, cada uma conferida: `demo`.

## Referências

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017.
- BA, J. L.; KIROS, J. R.; HINTON, G. E. Layer Normalization. arXiv, 2016.
- XIONG, R. et al. On Layer Normalization in the Transformer Architecture. arXiv, 2020.
- HENDRYCKS, D.; GIMPEL, K. Gaussian Error Linear Units (GELUs). arXiv, 2016.
- PRESS, O.; WOLF, L. Using the Output Embedding to Improve Language Models. EACL, 157–163, 2017.
- LOSHCHILOV, I.; HUTTER, F. Decoupled Weight Decay Regularization. arXiv, 2017.
- FAN, A.; LEWIS, M.; DAUPHIN, Y. Hierarchical Neural Story Generation. ACL, 889–898, 2018.
- Documentação do PyTorch, `scaled_dot_product_attention`, `MultiheadAttention` e `AdamW`.

Onde e quando cada item foi conferido está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
