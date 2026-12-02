[English](bayesian-networks.md) · **Português**

# Redes bayesianas

Uma tabela com a probabilidade de cada combinação de 20 fatos de sim ou não tem mais de um milhão de números, e ninguém os
conhece. Uma rede bayesiana a troca por uma tabela pequena para cada fato, que diz como ele depende de alguns outros. Este
texto explica o que as setas de uma rede dessas prometem, como responder a uma pergunta de forma exata, e como respondê-la
sorteando mundos quando a forma exata é cara demais.

**Antes de ler:** probabilidade condicional e a regra de Bayes, com exemplos em
[Atualização bayesiana](../../self-study/notes/bayesian-updating.pt-BR.md).
**Neste repositório:** [bayesian-networks](../bayesian-networks/README.pt-BR.md) calcula todos os números abaixo.

## Uma distribuição conjunta em pedaços

Uma **rede bayesiana** é um grafo dirigido sem ciclos. Cada nó é uma variável com alguns estados, e cada nó $X_i$ tem uma
**tabela de probabilidade condicional** $P(X_i \mid \text{pais}(X_i))$: uma distribuição para cada combinação de estados dos
seus pais. A probabilidade de um mundo completo é um número de cada tabela, multiplicados:

$$
P(x_1, \dots, x_n) = \prod_{i=1}^{n} P\big(x_i \mid \text{pais}(X_i)\big).
$$

Não pode haver ciclo, porque aí nenhuma variável poderia ser sorteada antes das outras e os produtos não teriam de somar 1. O
programa encontra o ciclo e o mostra.

### Exemplo resolvido

O exemplo clássico de Russell e Norvig é um alarme que os ladrões disparam, e às vezes os terremotos. Dois vizinhos, John e
Mary, podem ligar quando o ouvem.

```mermaid
flowchart TD
    Burglary(Burglary)
    Earthquake(Earthquake)
    Alarm(Alarm)
    JohnCalls(JohnCalls)
    MaryCalls(MaryCalls)
    Burglary --> Alarm
    Earthquake --> Alarm
    Alarm --> JohnCalls
    Alarm --> MaryCalls
```

`Burglary` é o ladrão, `Earthquake` o terremoto, `Alarm` o alarme, e as outras duas são as ligações de John e de Mary.

| $P(b)$ | $P(e)$ | | $B, E$ | $P(a \mid B, E)$ | | $A$ | $P(j \mid A)$ | $P(m \mid A)$ |
|---:|---:|---|---|---:|---|---|---:|---:|
| 0,001 | 0,002 | | sim, sim | 0,95 | | sim | 0,90 | 0,70 |
| | | | sim, não | 0,94 | | não | 0,05 | 0,01 |
| | | | não, sim | 0,29 | | | | |
| | | | não, não | 0,001 | | | | |

Uma letra minúscula quer dizer sim. São 10 números, e a tabela de todos os mundos precisaria de 31. A probabilidade de os dois
vizinhos ligarem e o alarme ter tocado sem ladrão nem terremoto é

$$
P(j, m, a, \lnot b, \lnot e) = 0{,}90 \cdot 0{,}70 \cdot 0{,}001 \cdot 0{,}999 \cdot 0{,}998 = 0{,}000628.
$$

### Custo

Com $n$ variáveis de $d$ estados e no máximo $k$ pais cada uma, as tabelas têm no máximo $`n\, d^{k+1}`$ números em vez de
$d^n$. A economia vem só das setas que **não** estão lá.

## Independência condicional

Uma seta que falta é uma promessa: dados os seus pais, uma variável não depende de nada que não esteja abaixo dela. John não
olha para Mary antes de ligar. Ele depende do ladrão só por meio do alarme.

Siga uma **trilha**, um caminho que ignora o sentido das setas, e olhe para cada variável no meio dela:

| Forma | Exemplo | Aberta quando |
|---|---|---|
| cadeia $A \to M \to B$ | Burglary → Alarm → JohnCalls | $M$ não foi observada |
| bifurcação $A \leftarrow M \to B$ | JohnCalls ← Alarm → MaryCalls | $M$ não foi observada |
| colisor $A \to M \leftarrow B$ | Burglary → Alarm ← Earthquake | $M$, ou algo abaixo dela, **foi** observado |

Quando toda trilha entre duas variáveis está fechada em algum ponto, elas estão **d-separadas**, e então são independentes
dado o que foi observado, quaisquer que sejam os números das tabelas. Quando alguma trilha está aberta elas podem depender uma
da outra, e com quase todas as tabelas dependem.

### Exemplo resolvido: uma causa explica a outra

O colisor é o estranho. Ladrões e terremotos não sabem nada uns dos outros, e $P(b) = 0{,}001$ com ou sem terremoto. Quando o
alarme toca, algo tem de explicá-lo: $P(b \mid a) = 0{,}3736$. Se depois o rádio diz que houve um terremoto, o alarme já está
explicado, e $P(b \mid a, e) = 0{,}0033$. Duas causas independentes passaram a depender uma da outra porque o seu efeito
comum foi visto. Uma ligação de John tem o mesmo efeito, mais fraco, porque está abaixo do alarme.

### O cobertor de Markov

Os pais de uma variável, os seus filhos e os outros pais dos seus filhos fecham toda trilha que sai dela. Dado esse **cobertor
de Markov**, nada mais na rede importa para a variável. O de Burglary é Earthquake e Alarm.

### Como funciona

Uma busca percorre pares (variável, sentido de chegada). Chegando de um filho, todo vizinho está aberto a não ser que a variável
tenha sido observada. Chegando de um pai, os filhos estão abertos a não ser que ela tenha sido observada, e os outros pais
estão abertos se ela, ou algo abaixo dela, foi. Cada seta é atravessada no máximo uma vez em cada sentido, e por isso a busca é
linear no tamanho da rede. Listar as trilhas uma a uma, como diz a definição, pode ser exponencial. Os testes comparam as duas
em redes aleatórias, e as duas com os números.

## Inferência por enumeração

A pergunta é $P(X \mid \mathbf{e})$: a distribuição de uma variável dadas as observadas. Com $\mathbf{h}$ para as variáveis
ocultas, que não são perguntadas nem observadas,

$$
P(X \mid \mathbf{e}) = \frac{P(X, \mathbf{e})}{P(\mathbf{e})}, \qquad
P(X, \mathbf{e}) = \sum_{\mathbf{h}} P(X, \mathbf{e}, \mathbf{h}) .
$$

A enumeração faz só isso. Ela percorre as variáveis com os pais primeiro, multiplica por um número quando a variável é
conhecida e soma sobre os seus estados quando ela é oculta. O divisor é a soma dos resultados, e não dá trabalho próprio.
Quando essa soma é 0 a evidência não pode acontecer, e não há resposta a dar.

### Exemplo resolvido

Os dois vizinhos ligam. As variáveis ocultas são o terremoto e o alarme:

```math
P(b, j, m) = P(b) \sum_{e} P(e) \sum_{a} P(a \mid b, e)\, P(j \mid a)\, P(m \mid a).
```

Com um ladrão isso dá $0{,}001 \cdot 0{,}592243 = 0{,}000592243$, e sem ladrão $0{,}999 \cdot 0{,}00149335 = 0{,}00149186$.
Eles somam $P(j, m) = 0{,}0020841$, e então $P(b \mid j, m) = 0{,}000592243 / 0{,}0020841 = 0{,}2842$. Duas ligações, e ainda é
mais provável que não haja ladrão: alarmes falsos são raros, e ladrões são mais raros ainda.

### Custo

Toda combinação das variáveis ocultas é visitada: tempo $O(d^{h})$ para $h$ delas, e espaço $O(n)$.

## Eliminação de variáveis

A enumeração calcula os mesmos produtos várias vezes: $`P(j \mid a)\, P(m \mid a)`$ não depende do terremoto, e é multiplicado
uma vez para cada um dos seus estados. A eliminação de variáveis calcula cada pedaço uma vez e o guarda.

### Como funciona

Um **fator** é uma tabela de números sobre algumas variáveis. Cada tabela condicional é um fator, com as variáveis observadas
fixadas. Então, para cada variável oculta $H$ em alguma ordem:

1. multiplique todos os fatores que mencionam $H$ em um só;
2. some sobre os estados de $H$, o que deixa um fator sem ela;
3. ponha esse fator de volta com os outros.

No fim os fatores mencionam só $X$. O produto deles, dividido pela soma, é a resposta, e a soma é $P(\mathbf{e})$. Uma variável
que não está acima da pergunta nem da evidência soma 1, e é deixada de lado desde o começo.

### Exemplo resolvido

A mesma pergunta, de `python -m bayesnet steps`. Primeiro o terremoto:

```math
f_1(B, A) = \sum_{E} P(E)\, P(A \mid B, E), \qquad
f_1(b, a) = 0{,}002 \cdot 0{,}95 + 0{,}998 \cdot 0{,}94 = 0{,}94002 .
```

Os outros três números são $f_1(b, \lnot a) = 0{,}05998$, $f_1(\lnot b, a) = 0{,}001578$ e
$f_1(\lnot b, \lnot a) = 0{,}998422$. Depois o alarme, com as duas ligações fixadas:

$$
f_2(b) = 0{,}90 \cdot 0{,}70 \cdot 0{,}94002 + 0{,}05 \cdot 0{,}01 \cdot 0{,}05998 = 0{,}592243,
$$

e $f_2(\lnot b) = 0{,}00149335$. O que resta é $`P(B)\, f_2(B)`$, os dois produtos da seção anterior. Foram 18 multiplicações, e a
enumeração faz 30. Numa rede com 13 variáveis elas são 170 e 19.566.

### A ordem

A resposta é a mesma em qualquer ordem, e o custo não é. Todo mundo num escritório cochicha perto da máquina de café, e um
segredo do chefe é a única coisa que liga as pessoas:

```mermaid
flowchart TD
    Secret(Secret) --> Heard01(Heard01)
    Secret --> Heard02(Heard02)
    Secret --> Heard03(Heard03)
    Heard01 --> Whispers01[[Whispers01]]
    Heard02 --> Whispers02[[Whispers02]]
    Heard03 --> Whispers03[[Whispers03]]
```

O que o primeiro colega ouviu? Eliminar o segredo primeiro multiplica todas as tabelas que o mencionam, e o resultado tem uma
célula para cada combinação do que cada um ouviu. Eliminar o segredo por último deixa, para cada colega, um fator só sobre o
segredo. Com $c$ colegas, o maior produto tem $2^{c+1}$ números ou 4:

| Colegas | Segredo primeiro: maior produto | multiplicações | Segredo por último: maior produto | multiplicações |
|---:|---:|---:|---:|---:|
| 4 | 32 | 92 | 4 | 32 |
| 8 | 512 | 1.532 | 4 | 64 |
| 16 | 131.072 | 393.212 | 4 | 128 |

Achar a melhor ordem é NP-difícil. Uma regra gulosa vai bem: eliminar em seguida a variável que custa menos agora, pelo número
de vizinhos (**min-neighbours**), pelo tamanho do fator que ela cria (**min-size**), ou por quantos pares de variáveis se
encontrariam pela primeira vez (**min-fill**). O custo de uma ordem pode ser conhecido antes de qualquer multiplicação, só com
os nomes das variáveis de cada fator.

### Custo

$`O(n\, d^{w+1})`$, em que $w$ é o número de variáveis do maior fator que a ordem cria. Numa rede em que no máximo uma trilha liga
duas variáveis quaisquer, uma boa ordem mantém $w$ no máximo igual ao maior número de pais. Em geral, a inferência exata é
NP-difícil, qualquer que seja o algoritmo, e algumas redes precisam de um fator enorme em toda ordem. As próximas seções são
para elas.

## Sortear mundos

É fácil sortear um mundo de uma rede: tome as variáveis com os pais primeiro, e sorteie cada uma na linha da sua tabela que os
pais escolheram. A fração dos mundos em que algo acontece é uma estimativa da sua probabilidade. A dificuldade é a evidência.

### Amostragem por rejeição

Sorteie mundos como se nada fosse conhecido, jogue fora os que discordam da evidência, e conte entre os outros. Os mundos que
ficam têm exatamente a distribuição $P(\cdot \mid \mathbf{e})$. Com $n$ sorteios ficam $n P(\mathbf{e})$ em média, e então o erro
padrão de uma estimativa de $p$ é

```math
\sqrt{\frac{p\,(1 - p)}{n\, P(\mathbf{e})}} .
```

Os dois vizinhos ligam em 2 mundos de cada 1.000. De 20.000 mundos ficam uns 42, e o erro é 0,0699.

### Ponderação por verossimilhança

Nunca sorteie uma variável observada. Fixe-a, e multiplique o peso do mundo pela probabilidade do que foi observado, dados os
pais que saíram:

$$
w = \prod_{i \in \mathbf{e}} P\big(e_i \mid \text{pais}(E_i)\big), \qquad
P(x \mid \mathbf{e}) \approx \frac{\sum_{\text{mundos com } x} w}{\sum_{\text{mundos}} w} .
$$

Funciona porque um mundo é sorteado com o produto das outras tabelas, e vezes $w$ isso é a sua probabilidade conjunta. Nenhum
mundo é desperdiçado, mas nem todos contam o mesmo. Com as duas ligações, um mundo em que o alarme tocou pesa
$0{,}90 \cdot 0{,}70 = 0{,}63$ e um em que não tocou pesa $0{,}05 \cdot 0{,}01 = 0{,}0005$. O alarme toca em 1 mundo de cada
400, e por isso 20.000 mundos valem cerca de 73 mundos bons, e o erro é 0,0528. A evidência só influencia as variáveis abaixo
dela: quando ela está no fundo, o resto é sorteado como se ela não existisse.

### Amostragem de Gibbs

Comece de um mundo qualquer que concorde com a evidência. Depois tome uma variável oculta de cada vez e sorteie-a de novo dadas
**todas** as outras, por muitas rodadas. Só o cobertor de Markov importa, e a distribuição é um produto de poucos números:

$$
P(x_i \mid \text{todas as outras}) \propto P\big(x_i \mid \text{pais}(X_i)\big)
\prod_{C \in \text{filhos}(X_i)} P\big(c \mid \text{pais}(C)\big).
$$

Com o alarme tocando e sem terremoto, os dois pesos do ladrão são $0{,}001 \cdot 0{,}94 = 0{,}00094$ e
$0{,}999 \cdot 0{,}001 = 0{,}000999$, e então o próximo estado é um ladrão com probabilidade $0{,}4848$.

Os mundos formam uma cadeia de Markov, e cada atualização deixa $P(\cdot \mid \mathbf{e})$ como está. O porquê, e como funcionam
os diagnósticos R-hat e tamanho efetivo da amostra, está em
[Monte Carlo via cadeias de Markov](../../self-study/notes/markov-chain-monte-carlo.pt-BR.md). No alarme, 20.000 mundos
consecutivos valem 12.010 independentes, e o erro é 0,0041. A evidência influencia todas as variáveis, onde quer que esteja.

### Onde a amostragem de Gibbs fica presa

A lâmpada de um corredor tem um interruptor em cada ponta, e acende quando os interruptores discordam. A lâmpada está acesa. Os
mundos possíveis são (cima, baixo) e (baixo, cima), e o primeiro tem probabilidade

$$
P(\text{cima} \mid \text{acesa}) = \frac{0{,}7 \cdot 0{,}6}{0{,}7 \cdot 0{,}6 + 0{,}3 \cdot 0{,}4} = \frac79 .
$$

A amostragem de Gibbs muda um interruptor de cada vez, e qualquer um deles sozinho apagaria a lâmpada. Uma cadeia fica para
sempre no mundo em que começa. As suas atualizações deixam a distribuição certa como está, e mesmo assim ela nunca a encontra,
porque não consegue ir de uma **ilha** de mundos para a outra. Isso exige um 0 em alguma tabela. Um número muito pequeno é quase
tão ruim. Com um mau contato que faz a lâmpada desobedecer de vez em quando, 20.000 sorteios valem:

| Fração de desobediência | Sorteios efetivos | Sorteando os dois interruptores juntos |
|---:|---:|---:|
| 0,1 | 5.156 | 20.000 |
| 0,01 | 496 | 20.000 |
| 0,001 | 49 | 20.000 |
| 0,0001 | 5 | 20.000 |

Três coisas ajudam:

- várias cadeias que começam longe umas das outras. Quando elas estão em ilhas diferentes, discordam, e o R-hat é infinito.
  Quando todas começam na mesma, o R-hat é 1 e a resposta está errada: os diagnósticos só veem as cadeias;
- procurar as ilhas nas tabelas, o que é possível quando os mundos são poucos. Dois mundos estão ligados quando diferem em uma
  variável e os dois podem acontecer;
- sortear variáveis que dependem muito umas das outras **juntas**, como um bloco. Com os dois interruptores num bloco há uma
  ilha só.

### Como o erro diminui

Cada um dos três erros é uma constante sobre $\sqrt n$. Para mais um dígito, cem vezes mais amostras. Os amostradores diferem na
constante, e qual é melhor depende da pergunta:

| Pergunta | Rejeição | Ponderação | Gibbs |
|---|---:|---:|---:|
| `alarm`: um ladrão, dadas as duas ligações | 0,0699 | 0,0528 | 0,0041 |
| `cat`: o humor do gato, dados o tapete e o comunicado | 0,0105 | 0,0057 | 0,0057 |
| `lamp`: o interruptor de cima, dada a luz | 0,0040 | 0,0040 | $\infty$ |

São os erros padrão para 20.000 amostras. Eles não foram medidos: numa rede tão pequena eles são somas sobre os mundos, e para a
amostragem de Gibbs vêm da matriz de transição de uma rodada, com a fórmula de
[Cadeias de Markov](../../self-study/notes/markov-chains.pt-BR.md). Os testes comparam com eles os erros medidos em 400 execuções.

### No código

`bayesnet/sampling.py`, `forward_samples`, para todos os mundos de uma vez:

```python
rows = one.table[tuple(worlds[:, place[p]] for p in one.parents)]
if one.name in evidence:
    weights += np.log(rows[:, evidence[one.name]])
else:
    worlds[:, k] = pick(rows, rng)
```

Os pesos são guardados como logaritmos, porque o produto de milhares de observações é menor que o menor double.

## Erros comuns

- **Ler uma seta como causa.** As setas dizem quais tabelas se multiplicam. Burglary → Alarm e Alarm → Burglary podem representar
  a mesma distribuição, com tabelas diferentes. O sentido causal costuma precisar de menos setas.
- **Acreditar que um colisor fechado fica sempre fechado.** Observar algo bem abaixo dele o abre.
- **Consertar com uma divisão uma linha que não soma 1.** O erro pode estar em qualquer um dos seus números. O programa recusa a
  linha e diz qual é.
- **Contar os sorteios da ponderação por verossimilhança como se fossem iguais.** 20.000 sorteios com tamanho efetivo 91 são 91
  sorteios.
- **Confiar numa cadeia só.** Uma cadeia presa parece calma.
- **Concluir que a evidência é impossível porque nenhuma amostra concordou com ela.** Só um método exato distingue impossível de
  raro.

## Confira o que aprendeu

1. No alarme, JohnCalls e MaryCalls são independentes? E dado Alarm? E dado Burglary? Confira com
   `python -m bayesnet separated alarm JohnCalls MaryCalls --given Burglary`.
2. Elimine Alarm antes de Earthquake à mão no exemplo resolvido. Quantas multiplicações são? Compare com
   `python -m bayesnet steps --order backward`.
3. Pergunte a `alarm` por JohnCalls dado Burglary=yes, com `python -m bayesnet query alarm JohnCalls --given Burglary=yes`. Por
   que a ponderação por verossimilhança agora é tão boa quanto pode ser?
4. A mariposa de `lamp` dança quando a luz está acesa, e às vezes quando está apagada. Se só a mariposa é observada, quantas
   ilhas existem? Confira com `python -m bayesnet query lamp Upstairs --given Moth=dancing`, e encontre os blocos que as ligam.

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Capítulo 14: a rede do alarme,
  a enumeração, a eliminação de variáveis e os três amostradores.
- KOLLER, D.; FRIEDMAN, N. Probabilistic graphical models: principles and techniques. MIT Press, 2009. Para a d-separação, as
  ordens de eliminação e a teoria dos amostradores.
- DECHTER, R. Bucket elimination: a unifying framework for reasoning. Artificial Intelligence, 113(1-2), 41-85, 1999. A
  eliminação de variáveis e o seu custo.
- COOPER, G. F. The computational complexity of probabilistic inference using Bayesian belief networks. Artificial
  Intelligence, 42(2-3), 393-405, 1990. Por que a inferência exata é NP-difícil.
- GEIGER, D.; VERMA, T.; PEARL, J. Identifying independence in Bayesian networks. Networks, 20(5), 507-534, 1990. A d-separação
  em tempo linear.
- FUNG, R.; CHANG, K.-C. Weighing and integrating evidence for stochastic simulation in Bayesian networks. Uncertainty in
  Artificial Intelligence, 209-219, 1990. A ponderação por verossimilhança.
- SHACHTER, R. D.; PEOT, M. A. Simulation approaches to general probabilistic inference on belief networks. Uncertainty in
  Artificial Intelligence, 221-231, 1990. Uma família de amostradores que sorteiam com os pais primeiro, e formas de reduzir a
  sua variância.
- PEARL, J. Evidential reasoning using stochastic simulation of causal models. Artificial Intelligence, 32(2), 245-257, 1987.
  Sortear de novo cada variável dado o seu cobertor.

Onde e quando cada entrada foi conferida está nas
[referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
