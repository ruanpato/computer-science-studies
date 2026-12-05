[English](three-small-tasks.md) · **Português**

# O que copiar, inverter e somar pedem de um transformer

Num texto de verdade ninguém sabe qual é a próxima palavra certa, e um modelo que vai bem pode estar fazendo qualquer coisa. Numa
tarefa com uma resposta certa, o modelo acerta ou não acerta, e dá para dizer antes para onde ele precisa olhar. Este texto pega
três tarefas assim, deduz do que cada uma precisa e usa as três para fazer três perguntas sobre transformers: para que servem as
posições, o que acontece com entradas mais longas que as do treino, e o que um mapa de atenção consegue dizer.

**Antes de ler:** [Atenção e transformers](attention-and-transformers.pt-BR.md).
**Neste repositório:** [copiar, inverter e somar](../nlp/sequence-tasks/README.pt-BR.md), cujos testes conferem cada número
calculado neste texto.

## Uma tarefa como texto

O modelo só sabe continuar um texto, então a pergunta e a resposta são um texto só, com um sinal entre elas:

```text
copiar    p a t o > p a t o .
inverter  p a t o > o t a p .
somar     3 8 + 4 5 = 3 8 0 .      38 + 45 = 083, a partir das unidades
```

**O que é aprendido.** As letras da pergunta são sorteadas e ninguém conseguiria prevê-las. Elas são lidas, mas não têm alvo: a
perda conta só o que vem depois de `>` ou de `=`. No código, o alvo -100 é um lugar que a perda pula.

**O que é certo.** Uma resposta está certa quando todos os símbolos estão. É severo: um modelo que acerta 99% dos símbolos, cada
um independente dos outros, acerta $0{,}99^9 = 0{,}914$ das respostas de nove símbolos.

**Como se testa.** Para testar, o modelo deveria escrever sozinho, cada símbolo depois dos que ele mesmo escreveu. Com o melhor
símbolo a cada passo há um atalho. Se o primeiro símbolo está certo, o segundo é escrito depois do mesmo texto da resposta certa,
e assim por diante; então a resposta inteira está certa exatamente quando, lendo a resposta certa, o melhor símbolo é o certo em
todos os lugares. Uma passada pelo exemplo basta. Um teste deste trabalho compara os dois jeitos.

**O que não foi visto.** Há $26^2 = 676$ palavras de duas letras, e o treino sorteia quase cem mil exemplos: veria todas. Um
modelo que decorasse os pares pareceria certo. Por isso uma entrada em cada oito, escolhida por um *hash* das suas letras, nunca
aparece no treino, e só elas estão nos testes.

## Para onde olhar

Seja $n$ o tamanho da palavra. As letras estão nos lugares $0$ a $n - 1$, o sinal em $n$, e o símbolo número $i$ da resposta,
contado a partir de 0, é escrito no lugar $n + i$.

| Tarefa | Do que o lugar $n + i$ precisa | Onde está |
|---|---|---|
| copiar | a letra $i$ | $n$ lugares atrás |
| inverter | a letra $n - 1 - i$ | os dois lugares somam $2n - 1$ |
| somar | os algarismos do lugar $i$ a partir da direita, e o vai-um | dois lugares, e o passado da resposta |

As duas regras das palavras dependem de $n$. O lugar 5 escreve a segunda letra de uma palavra de quatro letras e a primeira de uma
palavra de cinco. Antes de olhar, uma posição precisa descobrir qual das duas ela é, e isso também está no texto: o sinal está lá
para ser encontrado.

### Copiar e inverter com senos, à mão

A atenção compara vetores, então um lugar precisa virar um vetor. Ponha os lugares numa circunferência, um passo de $\theta$ para
cada um: o lugar $j$ é $(\cos j\theta, \sin j\theta)$. O produto escalar de dois lugares só depende da distância entre eles:

$$
\cos a\theta \cos b\theta + \sin a\theta \sin b\theta = \cos((a - b)\theta).
$$

Uma matriz pode girar um vetor, então a consulta do lugar $p$ pode ser o lugar $p - n$: a maior pontuação fica então $n$ lugares
atrás. Uma matriz também pode espelhá-lo, $p \mapsto 2n - 1 - p$: é a inversão. Com $n = 3$, um passo de 45° e as pontuações
multiplicadas por 10 antes do softmax, o lugar $p = 4$, que escreve a segunda letra, recebe nos dois casos uma consulta no lugar
1:

| Chave no lugar | 0 | 1 | 2 | 3 (o sinal) |
|---|---|---|---|---|
| pontuação | 0,707 | 1 | 0,707 | 0 |
| peso | 0,048 | 0,903 | 0,048 | 0,000 |

Uma cabeça, escrita à mão, copia palavras de três letras. Para palavras de quatro a rotação é outra, então a consulta precisa
depender de $n$, que uma camada anterior pode encontrar. Uma circunferência também não basta: depois de uma volta completa dois
lugares caem no mesmo ponto, e os senos do transformer têm muitas circunferências, das rápidas às lentas. A tabela mostra que a
tarefa está ao alcance da fórmula. Ela não diz que um modelo treinado faz assim.

Os senos são só um jeito de escrever um lugar. Com uma tabela aprendida, o modelo é livre para escolher os vetores.

### A soma

No papel a conta começa pelas unidades, porque cada algarismo precisa do vai-um do anterior. Um modelo que escreve da esquerda
para a direita teria de começar pelo algarismo que depende de todos os outros: em $999 + 1$ o primeiro algarismo é 1 por causa do
último par. Escrever a resposta de trás para a frente faz cada símbolo depender de poucas coisas. Para o lugar $i$, com os
algarismos $a_i$ e $b_i$ e o vai-um $c_i$:

$$
s_i = (a_i + b_i + c_i) \bmod 10, \qquad c_{i+1} = 1 \text{ se } a_i + b_i + c_i \ge 10 \text{ e } 0 \text{ se não.}
$$

O vai-um não está no texto, e precisa ser deduzido de novo. O nove é o único caso difícil. Se $a_{i-1} + b_{i-1}$ é 10 ou mais há
vai-um, se é 8 ou menos não há, e se é 9 há exatamente quando o algarismo que acabou de ser escrito é 0. Para $38 + 45$:

| Lugar | algarismos | vem | soma | escrito | vai |
|---|---|---|---|---|---|
| unidades | 8 e 5 | 0 | 13 | 3 | 1 |
| dezenas | 3 e 4 | 1 | 8 | 8 | 0 |
| o último | | 0 | 0 | 0 | |

Então um algarismo precisa de dois algarismos do seu lugar, dois do lugar anterior e do último símbolo escrito: cinco posições,
para números de qualquer tamanho.

## Sem posições

A atenção não vê a ordem: embaralhe as chaves junto com os seus valores, e a resposta é a mesma. Seria de esperar que um modelo
sem vetor de posições não distinguisse `abc>` de `bca>`.

Não é bem assim, por causa da máscara causal. Cada lugar vê um símbolo a mais que o anterior. Com pontuações iguais, o sinal no
lugar $n$ tem o peso $1/(p + 1)$ no lugar $p$:

| $p$, para $n = 3$ | 3 | 4 | 5 | 6 |
|---|---|---|---|---|
| peso do sinal | 0,250 | 0,200 | 0,167 | 0,143 |

O peso diz a que distância está o sinal, e a camada seguinte pode lê-lo. As diferenças ficam cada vez menores, então esse jeito de
contar é nítido em distâncias curtas e apagado nas longas. Nos experimentos deste repositório um modelo sem posições aprende as
palavras curtas e perde as longas, e os estudos publicados de modelos de linguagem sem posições encontraram a mesma fonte de
informação.

## Mais longo que tudo o que foi visto

Um modelo treinado com palavras de 2 a 8 letras e testado com 9 não acerta nenhuma, com posições aprendidas e com senos. No
primeiro caso é fácil ver por quê: os últimos lugares têm uma linha da tabela que nenhum exemplo jamais moveu, e ela ainda é o
começo sorteado. Com senos todo lugar tem um vetor, mas as matrizes que os usam foram ajustadas aos lugares do treino, e nada no
treino pediu que elas estivessem certas além deles.

O modelo aprendeu a copiar palavras de 2 a 8 letras, e não a copiar. As duas coisas cabem em todos os exemplos que ele viu.

## Ler o mapa

Nestas tarefas se sabe de qual posição cada resposta precisa, então um mapa de atenção pode ser medido, e não só olhado: para cada
cabeça, quanto dos 100% de uma posição que responde vai para o lugar de que ela precisa, em média em muitas entradas.

O mapa diz para onde foram os pesos. Para saber se a resposta depende disso, mude o modelo: zere o que uma cabeça entrega, deixe o
resto como estava, e conte de novo as respostas certas. Isso é uma **ablação**. As duas medidas podem discordar, nos dois
sentidos:

- uma cabeça pode olhar para o lugar certo, e as respostas sobreviverem sem ela, porque outra cabeça traz a mesma letra;
- uma cabeça pode olhar para outro lado e ser indispensável, porque descobre para que lugar a camada seguinte deve olhar;
- várias cabeças podem dividir o trabalho. Nos modelos deste repositório, cada cabeça da primeira camada olha para a letra certa
  em alguns símbolos da resposta e para bem longe dela nos outros, e juntas elas cobrem todos: nenhuma cabeça tem o mapa inteiro.

Uma ablação também tem limites. O resto do modelo foi treinado com aquela cabeça presente, e recebe números que nunca viu quando
ela se cala. Uma queda quer dizer que o modelo como foi treinado usa a cabeça, e não que um modelo deste tipo precise dela. E
outra semente dá o mesmo acerto com outra divisão do trabalho.

## Sorte

O mesmo treino com outra semente parte de outros pesos e sorteia outros exemplos, e pode acabar em outro lugar. Uma execução diz
pouco. Dois hábitos ajudam:

- **Olhar cada semente, e não só a média.** Na soma de quatro algarismos, algumas sementes acertavam todas as contas e outras uma
  em cada dez. A média das duas não descreve nenhum modelo.
- **Saber o que zero falhas quer dizer.** Se uma verificação passa com 30 sementes em 30, a chance de falhar ainda pode estar bem
  acima de zero. Com uma chance $p$, as 30 passam com probabilidade $(1 - p)^{30}$, e isso fica acima de 5% enquanto $p$ está
  abaixo de 9,5%. A forma curta é a *regra de três*: depois de $m$ tentativas sem falha, a chance de uma está abaixo de cerca de
  $3/m$, aqui 10%.

## Erros comuns

- **Contar a pergunta na perda.** A maior parte da perda vira então o sorteio das letras, e a curva parece dizer que nada foi
  aprendido.
- **Testar com entradas do treino.** As entradas curtas são poucas, e todas aparecem.
- **Medir símbolos e relatar respostas.** O segundo número é menor, e quanto mais longa a resposta, mais.
- **Testar só os tamanhos do treino** e concluir que o modelo copia.
- **Escolher a cabeça com o mapa mais bonito** e contar uma história sobre ela.
- **Uma semente só.**

## Confira o que entendeu

1. Em `copy` com uma palavra de cinco letras, que lugar escreve a última letra, e para onde ele olha? E em `reverse`?
2. Quais são as pontuações da tabela se o passo for de 90° em vez de 45° e as chaves forem os lugares 0 a 5? O que dá errado?
3. Calcule $57 + 48$ a partir das unidades. Quais vai-uns podem ser lidos só dos dois algarismos?
4. Uma verificação passa com 100 sementes em 100. O que se pode dizer da chance de ela falhar?
5. Rode `./run self-study/nlp/sequence-tasks run maps "copy pato"`. Quais cabeças podem ser desligadas? Treine com `--seed 1` e
   olhe de novo.

## Referências

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017. Os senos e cossenos, escolhidos porque um deslocamento é um produto
  por uma matriz.
- HAVIV, A. et al. Transformer Language Models without Positional Encodings Still Learn Positional Information. Findings of EMNLP,
  1382–1390, 2022. Como a máscara causal entrega o lugar.
- KAZEMNEJAD, A. et al. The Impact of Positional Encoding on Length Generalization in Transformers. arXiv, 2023. Entradas mais
  longas que as do treino.
- LEE, N. et al. Teaching Arithmetic to Small Transformers. arXiv, 2023. Como o formato dos exemplos muda o que se aprende.
- MICHEL, P.; LEVY, O.; NEUBIG, G. Are Sixteen Heads Really Better than One? arXiv, 2019. Cabeças que podem ser tiradas.
- JAIN, S.; WALLACE, B. C. Attention is not Explanation. NAACL, 3543–3556, 2019; e WIEGREFFE, S.; PINTER, Y. Attention is not not
  Explanation. EMNLP-IJCNLP, 11–20, 2019.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
