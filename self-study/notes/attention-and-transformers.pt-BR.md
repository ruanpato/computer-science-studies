[English](attention-and-transformers.md) · **Português**

# Atenção e transformers

Um transformer prevê o próximo token de um texto deixando que cada posição olhe para as posições anteriores e tire delas o que
precisa. O olhar é uma fórmula só, a atenção, e o resto existe para que ela possa ser treinada. Este texto monta a fórmula com
números pequenos, que dá para seguir à mão, junta as partes num transformer só com decodificador, treina esse modelo, sorteia
texto dele e diz o que separa um modelo de dois milhões de parâmetros dos grandes.

**Antes de ler:** [Modelos de linguagem de n-gramas](ngram-language-models.pt-BR.md), para a regra da cadeia e a perplexidade;
[Tokenização em subpalavras](subword-tokenization.pt-BR.md); [Vetores de palavras](word-embeddings.pt-BR.md), para os vetores, o
softmax e a conferência de um gradiente por diferenças finitas. Produtos de matrizes.
**Neste repositório:** o [transformer](../nlp/transformer/README.pt-BR.md), cujos testes conferem cada número deste texto.

## O que um n-grama não enxerga

A rádio de Vila Marreca, uma vila de patos, lê avisos como

```text
A pata Gertrudes perdeu o guarda-chuva na lagoa. O tempo segue úmido. Quem achar o guarda-chuva avise a pata Gertrudes.
```

As últimas palavras são certas para quem se lembra das primeiras. Um modelo de 4-gramas vê três tokens, "o guarda-chuva avise", e
eles não dizem nada sobre Gertrudes. Um n-grama mais longo não ajuda: o guarda-chuva, o lugar e o tempo que ficam no meio mudam de
um aviso para o outro, e a sequência exata provavelmente nunca foi contada.

O que falta é um jeito de **voltar e buscar** uma coisa no passado, seja o que for que esteja no meio. Buscar quer dizer comparar:
a posição que precisa de um dono faz uma pergunta, cada posição anterior diz o que tem, e a que combina melhor entrega o seu
conteúdo.

## Atenção

### Consultas, chaves e valores

Cada posição dá três vetores:

- uma **consulta** $q$ (*query*): o que esta posição procura;
- uma **chave** $k$ (*key*): por onde esta posição pode ser achada;
- um **valor** $v$ (*value*): o que esta posição entrega quando é achada.

O quanto uma consulta combina com uma chave é o produto escalar das duas. O softmax transforma os resultados de uma consulta em
pesos positivos que somam um, e a resposta é a média dos valores com esses pesos. Com uma consulta, uma chave e um valor por linha
das matrizes $Q$, $K$ e $V$, e $d$ números numa chave:

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{Q K^{\top}}{\sqrt{d}}\right) V.
$$

Esta é a **atenção por produto escalar com escala** (*scaled dot-product attention*). É uma versão suave de um dicionário: em vez
do valor da chave igual à consulta, ela dá uma mistura de todos os valores, a maior parte das chaves que estão perto. Como nada
nela dá saltos, ela tem derivada, e os três vetores podem ser aprendidos.

### Exemplo resolvido

Uma consulta, $q = (1, 0)$, e três posições com os valores 10, 20 e 30:

| Posição | Chave | $q \cdot k$ | dividido por $\sqrt 2$ | exponencial | peso |
|---|---|---|---|---|---|
| 1 | $(2, 0)$ | 2 | 1,414 | 4,113 | 0,576 |
| 2 | $(0, 2)$ | 0 | 0 | 1 | 0,140 |
| 3 | $(1, 1)$ | 1 | 0,707 | 2,028 | 0,284 |

As exponenciais somam 7,141, e cada peso é a sua exponencial dividida por essa soma. A resposta é
$0{,}576 \cdot 10 + 0{,}140 \cdot 20 + 0{,}284 \cdot 30 = 17{,}08$: a maior parte vem da primeira posição, cuja chave aponta para
o mesmo lado que a consulta.

### Por que a raiz quadrada

Se os números de $q$ e de $k$ são independentes, com média 0 e variância 1, o produto escalar deles é uma soma de $d$ termos de
variância 1 e tem variância $d$. Com $d = 64$ os resultados ficariam a cerca de 8 um do outro, e o softmax de números assim é
quase 1 para uma posição e quase 0 para as outras. Isso é ruim para aprender. Com pesos $w$ e resultados $s$,

```math
\frac{\partial w_j}{\partial s_i} = w_j\,(\delta_{ij} - w_i), \qquad \delta_{ij} = 1 \text{ se } i = j \text{ e } 0 \text{ nos outros casos,}
```

e quando um peso está perto de 1 e os outros perto de 0, todos esses produtos ficam perto de 0: o gradiente não passa. No exemplo
acima, $\partial w_1 / \partial s_1 = 0{,}576 \cdot 0{,}424 = 0{,}244$. Dividir por $\sqrt{d}$ traz a variância de volta a 1 para
qualquer $d$.

### A máscara causal

O modelo é treinado para prever o token $i + 1$ a partir dos tokens $1$ a $i$. Se a posição $i$ pudesse olhar para a posição
$i + 1$, ela copiaria a resposta e não aprenderia nada. Por isso o resultado de cada posição posterior é trocado por $-\infty$
antes do softmax, e o peso dela é exatamente 0:

```math
\begin{pmatrix} 1 & 9 & 9 \cr 0 & \ln 3 & 9 \cr 0 & 0 & \ln 2 \end{pmatrix}
\rightarrow
\begin{pmatrix} 1 & -\infty & -\infty \cr 0 & \ln 3 & -\infty \cr 0 & 0 & \ln 2 \end{pmatrix}
\rightarrow
\begin{pmatrix} 1 & 0 & 0 \cr 0{,}25 & 0{,}75 & 0 \cr 0{,}25 & 0{,}25 & 0{,}5 \end{pmatrix}
```

Cada linha é uma posição, e olha para as colunas até ela mesma. A primeira só tem a si mesma para olhar. Graças à máscara, as
saídas de um texto de $t$ tokens são as dos seus $t$ começos, e assim uma passada pelo texto treina $t$ previsões.

A máscara é fácil de errar e fácil de testar: mude um token posterior, e nenhuma saída anterior pode mudar.

### Várias cabeças

Um softmax faz uma escolha, e uma posição pode precisar de várias coisas: o dono, o último verbo, o fim da frase anterior. A
**atenção com várias cabeças** (*multi-head attention*) roda $h$ atenções lado a lado. O vetor $x$ de cada posição, com $d$
números, é multiplicado por três matrizes aprendidas e dá $q$, $k$ e $v$; cada um é cortado em $h$ fatias de $d/h$ números; cada
cabeça trabalha na sua fatia, com um softmax só dela; e as $h$ respostas são postas lado a lado e multiplicadas por uma quarta
matriz.

```mermaid
flowchart LR
    X["x<br/>(t × d)"] --> Q["× W_q"] & K["× W_k"] & V["× W_v"]
    Q & K & V --> S["corte em h fatias"]
    S --> H1["atenção 1"] & H2["atenção 2"] & H3["atenção h"]
    H1 & H2 & H3 --> J["lado a lado"] --> O["× W_o<br/>(t × d)"]
```

O custo é o de uma cabeça da largura toda: as fatias dividem os $d$ números.

### Custo

Para $t$ posições de largura $d$, cada posição é comparada com todas as outras: $O(t^2 d)$ operações, e $t^2$ pesos por cabeça
para guardar na memória. O dobro do contexto é quatro vezes o trabalho. As matrizes somam $O(t d^2)$.

### No código

`transformer/attention.py` tem tudo isso em NumPy, em umas trinta linhas, e `attend`, em `transformer/model.py`, é o mesmo em
PyTorch. Os dois são comparados com `scaled_dot_product_attention` e com `nn.MultiheadAttention`.

## O resto do bloco

### Onde um token está

A atenção compara vetores, e nada na fórmula diz onde eles estão: embaralhe as chaves junto com os valores, e a resposta é a
mesma. Para uma camada sem posições, "o gato viu o pato ontem" e "o pato viu o gato ontem" terminam com os mesmos resultados. Por
isso o vetor de um token é a soma de dois: o **embedding** do token, uma linha de uma tabela com uma linha por token, e a
**posição**, uma linha de uma tabela com uma linha por lugar. A segunda tabela pode ser

- **aprendida**, como a primeira; um lugar aonde o treino nunca chegou fica com o começo aleatório;
- ou **fixa**, com senos e cossenos de comprimentos de onda crescentes, $`\sin(p / 10000^{2i/d})`$ e $`\cos(p / 10000^{2i/d})`$
  para o lugar $p$ nas colunas $2i$ e $2i + 1$.

### Somar em vez de trocar

A atenção leva informação de uma posição a outra. Depois, uma pequena **rede densa** (*feed-forward*), a mesma em todas as
posições, trabalha em cada vetor sozinho: uma matriz que o alarga quatro vezes, uma não linearidade suave (GELU) e uma matriz que
o traz de volta.

Nenhuma das duas troca o vetor. Cada uma **soma** a ele:

```text
x = x + atenção(norma(x))
x = x + rede(norma(x))
```

Esta é uma **conexão residual**. Um bloco que não tem nada a dizer pode somar quase nada, e o gradiente tem um caminho pelas somas
que nenhuma matriz encolhe, e assim muitos blocos podem ser empilhados.

`norma` é a **normalização de camada** (*layer normalisation*): subtraia a média dos números do vetor, divida pelo desvio padrão
deles, e então multiplique por uma escala aprendida e some um deslocamento aprendido, um por coluna. Para $(1, 2, 3, 6)$ a média é
3 e a variância é $(4 + 1 + 0 + 9)/4 = 3{,}5$, e o resultado é $`(-1{,}069;\ -0{,}535;\ 0;\ 1{,}604)`$ antes da escala e do
deslocamento. Ela mantém os números do mesmo tamanho, sejam quantos forem os blocos que já somaram a eles. O primeiro transformer
normalizava depois da soma; aqui, e na maioria dos modelos desde o GPT-2, isso é feito por dentro, antes da atenção e antes da
rede, o que mantém os gradientes sob controle no começo do treino.

### O modelo inteiro

```mermaid
flowchart LR
    I["ids"] --> E["embedding<br/>+ posição"] --> B1["bloco 1"] --> B2["..."] --> BL["bloco L"] --> N["norma de<br/>camada"] --> U["× tabela de embeddings<br/>= um resultado por token"] --> P["softmax"]
```

O último vetor de cada posição é comparado, por produtos escalares, com o embedding de cada token do vocabulário, e o softmax
desses resultados é a previsão. Usar a mesma tabela nas duas pontas se chama **compartilhar os pesos** (*weight tying*): economiza
uma tabela, e funciona pelo menos tão bem quanto ter duas.

### Contando os parâmetros

Com $V$ tokens, contexto $T$, largura $d$ e $L$ blocos, e sem viés na atenção:

| Parte | Parâmetros | $V = 2048$, $T = 128$, $d = 192$, $L = 4$ |
|---|---|---|
| embeddings | $V d$ | 393.216 |
| posições | $T d$ | 24.576 |
| atenção, por bloco | $4 d^2$ | 147.456 |
| rede densa, por bloco | $8 d^2 + 5 d$ | 295.872 |
| duas normas, por bloco | $4 d$ | 768 |
| última norma | $2 d$ | 384 |
| **tudo** | | **2.194.560** |

As cabeças não estão na tabela: a quantidade delas muda como as matrizes são lidas, e não o tamanho. Dois terços de cada bloco são
a rede densa, e não a atenção.

## Treino

A perda é a entropia cruzada com que os n-gramas são medidos: a média de $-\ln P(\text{próximo token})$ em todas as posições. Um
modelo novo tem pesos aleatórios pequenos, dá quase a mesma probabilidade a cada token e começa em $\ln V$: para 2.048 tokens,
7,62. Uma perda longe disso no passo 0 é um erro no código.

Cada passo pega algumas janelas aleatórias do texto, calcula a perda e o gradiente dela e move os pesos com o AdamW, uma descida
do gradiente que dá a cada peso um passo do seu próprio tamanho. Três costumes dos transformers estão em
`transformer/training.py`: a taxa de aprendizado sobe por alguns passos e depois desce por um cosseno, um gradiente grande demais
é reduzido, e as matrizes encolhem um pouco a cada passo (*weight decay*).

**Dois números para acompanhar.** A perda nas janelas de treino diz se o modelo aprende. A perda num texto de validação diz se o
que ele aprendeu vale em outro lugar. Quando a primeira continua caindo e a segunda começa a subir, o modelo está decorando; os
pesos que valem a pena guardar são os da menor perda de validação, e um terceiro texto, que ninguém olhou antes, dá o número a
relatar.

**Perplexidade e bits por caractere.** $e^{\text{perda}}$ é a perplexidade por token, e só compara modelos com o mesmo
vocabulário. Um modelo de caracteres tem uma tarefa mais fácil a cada passo, e muito mais passos. Já a surpresa do texto inteiro
pode ser comparada: divida a perda total por $\ln 2$ e pelo número de caracteres. Um modelo com perda de 3,5 nats em tokens de 3
caracteres, em média, gasta $3{,}5 / (3 \ln 2) = 1{,}68$ bit por caractere.

## Sorteando texto

O modelo dá uma probabilidade a cada token. Sorteie um, ponha no fim do texto e pergunte de novo.

### Temperatura e top-k

Divida os resultados por uma **temperatura** $\tau$ antes do softmax. Abaixo de 1 as diferenças crescem, e os tokens prováveis
ficam mais prováveis; quando $\tau$ vai a 0, o melhor token ganha sempre. O **top-k** fica com os $k$ melhores tokens e divide
entre eles a probabilidade dos outros, e assim os milhares de tokens improváveis, que juntos não são tão improváveis, nunca
aparecem. Para os resultados $(2, 1, 0, -1)$:

| | token 1 | token 2 | token 3 | token 4 |
|---|---|---|---|---|
| $\tau = 1$ | 0,644 | 0,237 | 0,087 | 0,032 |
| $\tau = 0{,}5$ | 0,865 | 0,117 | 0,016 | 0,002 |
| $k = 2$ | 0,731 | 0,269 | 0 | 0 |

### O cache de chaves e valores

Para acrescentar o token $t + 1$, o modelo precisa da consulta da última posição apenas, e das chaves e dos valores de todas. Os
das posições anteriores não mudam, porque ninguém olha para a frente. Guarde-os, e cada token novo custa uma posição em vez de
$t$: para $n$ tokens, $n$ posições em vez de $n(n+1)/2$. O preço é a memória, dois vetores por posição, camada e cabeça.

O cache não pode mudar o texto, e esse é o teste. Ele também acaba quando o texto passa do contexto: os primeiros tokens saem,
todos os outros mudam de lugar, e todas as chaves e valores são calculados de novo. O programa anda com a janela meio contexto por
vez, para que isso seja raro.

## Lendo um mapa de atenção

Um mapa dos pesos de uma cabeça, com uma linha para cada posição que olha e uma coluna para cada uma que é olhada, é fácil de
desenhar e tenta quem lê a ver demais. Na vila, alguma cabeça do modelo treinado olha de "avise" direto para o dono, e foi isso
que aconteceu naquela cabeça. Sozinho, isso não é a razão da resposta:

- um peso diz quanto de um valor foi tomado, e não o que o valor carregava, nem o que as camadas seguintes fizeram com ele;
- da segunda camada em diante, uma posição carrega uma mistura do que tomou antes, e não só o seu próprio token;
- outras cabeças fazem outras coisas ao mesmo tempo, e outra semente divide o trabalho de outro jeito;
- pesos diferentes podem levar à mesma saída.

Para afirmar uma causa, mude alguma coisa e veja se a saída acompanha: troque o dono no começo e confira se o fim muda com ele.
[Três tarefas pequenas](three-small-tasks.pt-BR.md) tem problemas em que se sabe para onde uma cabeça deveria olhar, e compara os
mapas com o que se perde quando uma cabeça é desligada.

## Deste modelo aos grandes

Um modelo de linguagem grande da família GPT é este modelo com outros números, e com um treino que continua depois que este acaba.

| | o transformer com Machado de Assis | o maior GPT-3 (2020) |
|---|---|---|
| blocos | 4 | 96 |
| largura | 192 | 12.288 |
| cabeças | 6 | 96 |
| contexto, em tokens | 128 | 2.048 |
| parâmetros | 2,2 milhões | 175 bilhões |
| tokens lidos no treino | 16 milhões, os mesmos romances 19 vezes | 300 bilhões |

**O que é igual.** A tarefa, prever o próximo token. A máscara causal, a soma dos blocos, a normalização dentro deles, a entropia
cruzada, e a geração token a token com temperatura e cache.

**O que mudou nas partes.** Os modelos posteriores mantêm o desenho e trocam peças: uma normalização sem a média (RMSNorm), uma
rede densa com uma porta (SwiGLU), posições que giram as consultas e as chaves em vez de serem somadas aos vetores (*rotary
embeddings*), como no LLaMA. Cabeças que dividem chaves e valores deixam o cache menor.

**O que o tamanho traz.** Medida em várias ordens de grandeza, a perda cai como uma potência do número de parâmetros, da
quantidade de texto e da computação: cada degrau para baixo custa várias vezes mais que o anterior. Os dois tamanhos devem crescer
juntos. Um modelo de 70 bilhões de parâmetros treinado em 1,4 trilhão de tokens, 20 para cada parâmetro, foi melhor que outros
maiores treinados com menos texto. O transformer deste texto está na outra ponta: 860 mil tokens diferentes para 2,2 milhões de
parâmetros, 0,4 para cada um. Ele lê os mesmos romances muitas vezes. O dropout, que zera um quinto dos números de cada bloco,
sorteado a cada passo do treino, está ali para que ele não possa se apoiar em nenhum deles para recitar o que leu.

**O que este modelo não mostra.**

- *Tarefas a partir de exemplos.* O GPT-3 faz tarefas para as quais não foi treinado a partir de uma descrição e de alguns
  exemplos no texto. Um modelo que leu oito romances continua um romance, e diante de uma pergunta escreve mais romance.
- *Fatos.* O que um modelo grande sabe do mundo vem da quantidade e da variedade do texto dele. Fica nos mesmos pesos que montam
  frases plausíveis, e nada na perda separa uma coisa da outra.
- *Seguir instruções.* Um modelo que prevê texto ainda não é um assistente. Isso pede mais treino, com exemplos de instruções com
  boas respostas e depois, na maioria dos assistentes, com qual de duas respostas as pessoas preferem. Só com os exemplos, um
  modelo de 137 bilhões de parâmetros foi melhor do que os 175 bilhões do GPT-3 em 20 de 25 tarefas que não estavam nos exemplos
  dele.
- *A engenharia.* Muitos processadores trabalhando ao mesmo tempo, e texto que precisa ser achado e filtrado.

## Erros comuns

- **Dividir pelo tamanho errado.** A raiz quadrada é a da largura de uma cabeça, $d/h$, e não a do modelo.
- **Mascarar depois do softmax.** Os pesos de uma linha deixam de somar 1, e as posições posteriores já entraram na soma. A
  máscara vai nos resultados.
- **O alvo no lugar errado.** A entrada e o alvo são a mesma janela, a um token de distância. Sem o deslocamento, o modelo aprende
  a copiar a entrada, e a perda vai a zero logo.
- **Medir com o dropout ligado.** A perda de validação sai alta demais e muda de uma chamada para outra.
- **Comparar perplexidades entre vocabulários.** Use bits por caractere, no mesmo texto.
- **Julgar pelas amostras.** Uma temperatura baixa faz qualquer modelo parecer fluente. Olhe a perda num texto que ele não viu.
- **Recomeçar as posições com o cache.** O token novo está no lugar $t$, e não no lugar 0.

## Confira o que entendeu

1. No exemplo resolvido, quais seriam os pesos sem a divisão por $\sqrt 2$? E com a consulta $(2, 0)$?
2. Por que a primeira linha de todo mapa de atenção tem um só quadrado escuro?
3. Quantos parâmetros um modelo ganha quando o número de cabeças dobra? E quando a largura dobra?
4. Os resultados de um modelo novo sobre 400 tokens dão uma perda de 2,1 no passo 0. O que está errado?
5. Rode
   `./run self-study/nlp/transformer run attention --corpus village --layer 1 "A pata Gertrudes perdeu a sanfona na lagoa. O tempo segue úmido. Quem achar a sanfona avise"`
   e ache a cabeça que olha para o dono. Troque o dono: a mesma cabeça acompanha?

## Referências

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017. O transformer, a atenção por produto escalar com escala, as várias
  cabeças e os senos e cossenos.
- BAHDANAU, D.; CHO, K.; BENGIO, Y. Neural Machine Translation by Jointly Learning to Align and Translate. arXiv, 2014. A atenção
  antes do transformer.
- BA, J. L.; KIROS, J. R.; HINTON, G. E. Layer Normalization. arXiv, 2016.
- XIONG, R. et al. On Layer Normalization in the Transformer Architecture. arXiv, 2020. Por que normalizar antes.
- HE, K.; ZHANG, X.; REN, S.; SUN, J. Deep Residual Learning for Image Recognition. CVPR, 770–778, 2016. Conexões residuais.
- HENDRYCKS, D.; GIMPEL, K. Gaussian Error Linear Units (GELUs). arXiv, 2016.
- PRESS, O.; WOLF, L. Using the Output Embedding to Improve Language Models. EACL, 157–163, 2017. Os pesos compartilhados.
- LOSHCHILOV, I.; HUTTER, F. Decoupled Weight Decay Regularization. arXiv, 2017. O AdamW.
- FAN, A.; LEWIS, M.; DAUPHIN, Y. Hierarchical Neural Story Generation. ACL, 889–898, 2018. O sorteio top-k.
- POPE, R. et al. Efficiently Scaling Transformer Inference. arXiv, 2022. Quanto custa gerar em modelos grandes.
- JAIN, S.; WALLACE, B. C. Attention is not Explanation. NAACL, 3543–3556, 2019; e WIEGREFFE, S.; PINTER, Y. Attention is not not
  Explanation. EMNLP-IJCNLP, 11–20, 2019. O que um mapa de pesos diz e o que não diz.
- BROWN, T. B. et al. Language Models are Few-Shot Learners. arXiv, 2020. O GPT-3: os tamanhos e as tarefas a partir de exemplos.
- KAPLAN, J. et al. Scaling Laws for Neural Language Models. arXiv, 2020; e HOFFMANN, J. et al. Training Compute-Optimal Large
  Language Models. arXiv, 2022. O que o tamanho traz, e de quanto texto ele precisa.
- WEI, J. et al. Finetuned Language Models Are Zero-Shot Learners. arXiv, 2021. De prever texto a seguir instruções.
- TOUVRON, H. et al. LLaMA: Open and Efficient Foundation Language Models. arXiv, 2023. As peças que os modelos posteriores
  trocaram.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
