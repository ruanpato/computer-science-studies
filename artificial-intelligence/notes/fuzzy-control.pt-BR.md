[English](fuzzy-control.md) · **Português**

# Controle fuzzy

Uma pessoa controla bem um ventilador sem fórmula: se está morno e pegajoso, mais rápido; se está fresco, quase nada. A lógica fuzzy transforma essas frases
numa função de medidas para uma ação, deixando que uma frase seja verdadeira até um grau. Este texto vai dos conjuntos com graus à inferência de Mamdani, e depois ao que
o método não promete.

**Antes de ler:** conjuntos, a área sob uma curva, e [sistemas baseados em regras](rule-based-systems.pt-BR.md) para regras que são verdadeiras ou falsas.
**Neste repositório:** [fuzzy-controller](../fuzzy-controller/README.pt-BR.md), cujos comandos imprimem todos os números abaixo.

## Conjuntos com graus

Um conjunto comum responde sim ou não: 25,9 °C é morno e 26,1 °C é quente, se a linha está em 26. Um **conjunto fuzzy** $A$ sobre um **universo** $X$ é uma função

$$
\mu_A : X \to [0, 1]
$$

chamada de **função de pertinência**. $\mu_A(x)$ é o grau com que $x$ pertence a $A$.

Um grau não é uma probabilidade. Uma sala a 28 °C que é morna em 2/3 não é uma sala que está morna duas vezes em três. A temperatura dela é conhecida, e o que é vago é a palavra. A probabilidade de amanhã
ser quente vira 0 ou 1 amanhã; o grau continua 2/3 enquanto fizer 28 °C.

### Triângulos e trapézios

Com os cantos $a \le b \le c \le d$, o **trapézio** é

$$
\mu(x) = \max\left(0,\ \min\left(\frac{x - a}{b - a},\ 1,\ \frac{d - x}{d - c}\right)\right)
$$

e o **triângulo** é o que tem $b = c$. Quando $a = b$ ou $c = d$ a divisão não tem sentido e aquele lado é vertical: o grau é 1 a partir do canto. Eles são
comuns porque pedem quatro números, custam poucas operações, e podem ser desenhados pela pessoa que conhece o assunto.

### Variáveis linguísticas

Uma **variável linguística** é uma grandeza, o seu universo e as palavras para os seus valores: temperatura, de 15 a 45 °C, com cool, warm e hot (fresco, morno e quente). É comum escolher conjuntos que se cruzam em 1/2 e
cujos graus somam 1 em todo lugar, como aqui, para que uma palavra dê lugar à seguinte. Nada no método exige isso.

### Operações

| Em palavras | Grau | Num conjunto comum |
|---|---|---|
| $A$ e $B$ | $\min(\mu_A, \mu_B)$ | interseção |
| $A$ ou $B$ | $\max(\mu_A, \mu_B)$ | união |
| não $A$ | $1 - \mu_A$ | complemento |

Com os graus 0 e 1 elas são as operações dos conjuntos comuns. Entre eles, algumas leis da lógica comum se perdem. A 23 °C o grau de cool é 1/2, então "cool ou não cool" é $\max(1/2, 1/2) = 1/2$, e não 1. Outras funções cabem nos mesmos
cantos, como o produto para o "e"; qual delas se usa muda o controlador.

Isso tem um lado prático. Na barraca, "não sticky" e "dry ou pleasant" são o mesmo ar para uma pessoa. A 40 % de umidade, dry e pleasant são os dois 1/2, então o segundo é 1/2, e o primeiro é 1.

## Inferência de Mamdani

Uma regra "if temperature is warm and humidity is sticky then fan is brisk" tem uma **condição** sobre as entradas e um conjunto fuzzy da saída como **conclusão**. Mamdani e Assilian usaram regras assim para controlar uma pequena
máquina a vapor, em 1975. A inferência tem cinco passos.

### Como funciona

```text
infer(leituras):
    para cada entrada e cada conjunto dela: grau <- mu(leitura)                       # 1. fuzzificar
    para cada regra: força <- mín / máx / 1 - x sobre os graus da condição            # 2. aplicar
    para cada conjunto A da saída: altura(A) <- a maior força das regras que concluem A
    para cada y do universo da saída:
        curva(y) <- máx sobre A de mín(altura(A), mu_A(y))                            # 3. cortar, 4. agregar
    se a curva é zero em todo lugar: nenhuma regra disparou, e não há resposta
    devolve o centroide da curva                                                      # 5. defuzzificar
```

Todas as regras agem ao mesmo tempo e nenhuma espera por outra, então a ordem delas não importa.

### Exemplo resolvido

23 °C e 0 % de umidade na barraca. O README do trabalho tem um exemplo mais longo, em que quatro regras disparam.

1. 23 está no meio da descida de cool, de 20 a 26, e no meio da subida de warm: os dois 1/2. O ar é dry em 1 e sticky em 0.
2. A regra 1, "cool and not sticky then still", tem força $\min(1/2, 1 - 0) = 1/2$. A regra 3, "warm and not sticky then slow", também tem 1/2. As outras têm 0.
3. Still é o triângulo que desce de 1 em 0 até 0 em 25, e slow sobe de 0 em 0 até 1 em 25 e desce até 0 em 50. Os dois são cortados em 1/2.
4. Still está em 1/2 ou mais até 12,5, que é onde slow alcança 1/2. Então a curva é plana em 1/2 de 0 a 37,5, e desce até 0 em 50.
5. A área é um retângulo, $37{,}5 \cdot 1/2 = 18{,}75$, com o centro em 18,75, e um triângulo, $12{,}5 \cdot 1/2 / 2 = 3{,}125$, com o centro a um terço da base, $37{,}5 + 12{,}5/3 \approx 41{,}667$:

$$
y^{\ast} = \frac{18{,}75 \cdot 18{,}75 + 3{,}125 \cdot 41{,}667}{18{,}75 + 3{,}125} = \frac{925}{42} \approx 22{,}02
$$

### Ler a curva

O centroide é um de vários jeitos de transformar a curva num número:

```text
$ python -m fuzzy methods controllers/brigadeiro-stall.fuzzy temperature=23 humidity=0
The brigadeiro stall
  temperature = 23 °C, humidity = 0 %

  ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▃▃▂▂▁
  0                            50                           100

  method                fan  what it is
  centroid            22.02  the centre of gravity of the curve
  bisector            21.88  the line that splits the area in two halves
  mean-of-maxima      18.75  the middle of the places where the curve is the highest
  smallest-of-maxima   0.00  the first of those places
  largest-of-maxima   37.50  the last of those places
```

Os métodos dos máximos só olham para a regra mais forte, então a resposta deles salta quando outra regra toma a frente:

```text
$ python -m fuzzy sweep controllers/brigadeiro-stall.fuzzy temperature humidity=0 --method mean-of-maxima --steps 31
The brigadeiro stall
  fan as temperature grows, with humidity = 0

...
        21      2.00  ▊
        22      4.00  █▋
        23     18.75  ███████▌
        24     25.00  ██████████
        25     25.00  ██████████
...
```

Entre 22 °C e 24 °C o ventilador vai de 4 % a 25 %. Com o centroide ele vai de 19,44 % a 23,69 %. Um motor, uma válvula ou uma pessoa segurando forminhas de papel prefere o segundo; um programa que tem de escolher uma entre várias
opções pode preferir o primeiro.

O centroide paga por isso nas pontas. A curva de um triângulo inteiro que termina em 100 tem o centroide a dois terços da base, então a barraca nunca pede mais de 91,67 %.

### Custo

Com $n$ entradas de $s$ conjuntos cada, uma tabela completa tem $s^n$ regras: duas entradas de três conjuntos dão 9, e seis entradas de cinco conjuntos dão 15.625. Esse é o limite de verdade de escrever regras à mão. Uma inferência leva tempo proporcional às regras,
mais os conjuntos da saída vezes os pontos em que a curva é amostrada.

### No código

`fuzzy/inference.py` tem `infer`, que segue os passos nesta ordem e guarda cada resultado, e `defuzzify`, com os cinco métodos. `fuzzy/model.py` tem os conjuntos e `evaluate`, as três operações.

## A integral

Os conjuntos são feitos de retas, então a curva também é, e a área e o momento dela são somas sobre pedaços. Para um pedaço de $(a, p)$ a $(b, q)$:

$$
\int_a^b \mu(y) dy = (b - a) \frac{p + q}{2} \qquad
\int_a^b y \mu(y) dy = (b - a) \frac{p (2a + b) + q (a + 2b)}{6}
$$

A segunda é a integral de uma reta vezes $y$, um polinômio de grau 2. Os cantos da curva são os cantos dos conjuntos, os pontos em que um lado encontra o seu corte, e os cruzamentos de dois lados.

A maioria dos controladores, em vez disso, amostra a curva em $N$ pontos $y_i$ a uma distância $h$ um do outro:

$$
y^{\ast} \approx \frac{\sum_i w_i y_i \mu(y_i)}{\sum_i w_i \mu(y_i)}
$$

Com $w_i = 1$ essa é a fórmula de muitos textos. A **regra dos trapézios** tem $w = 1/2$ nas duas pontas. Numa reta entre dois pontos ela não erra a área. O que sobra vem dos passos que têm um canto da curva dentro e
do momento, e os dois caem com $h^2$. Com $w_i = 1$, cada ponta em que a curva não é zero conta meio passo a mais, e esse erro só cai com $h$:

```text
$ python -m fuzzy errors controllers/brigadeiro-stall.fuzzy temperature=15 humidity=0
The brigadeiro stall
  the exact centroid is 25/3, about 8.333333

  points  trapezoidal rule  plain sums
      11         -0.641026   -2.777778
      21         -0.333333   -1.666667
      51         -0.026624   -0.641026
     101         -0.013333   -0.333333
     201         -0.003333   -0.166667
     501         -0.000533   -0.066667
    1001         -0.000133   -0.033333
   10001         -0.000001   -0.003333

  how far each centroid is from the exact one; the controller uses the trapezoidal rule
```

`fuzzy/exact.py` tem os pedaços. 201 pontos bastam para um ventilador: o erro é muito menor do que um motor consegue seguir.

## Regras que apontam para um lado

Na barraca, toda regra diz "o mesmo ou mais rápido" quando o ar fica mais úmido. É tentador concluir que o ventilador nunca desacelera. Com o mínimo e o centroide isso é falso.

Pegue 27,25 °C, que é 19/24 warm e 5/24 hot, e as duas regras "warm and dry then slow" e "warm and pleasant then slow".

| Umidade | dry | pleasant | slow é cortado em | fast é cortado em | centroide |
|---|---|---|---|---|---|
| 40 % | 1/2 | 1/2 | $\max(1/2, 1/2) = 1/2$ | 5/24 | 41,93 |
| 50 % | 0 | 1 | $\max(0, 19/24) = 19/24$ | 5/24 | 39,03 |

O ar ficou mais úmido, e a única coisa que cresceu foi a área de slow. No meio do caminho entre dois conjuntos toda regra é mais fraca, e a forma da curva depende de quão fraca cada uma é, e não só de quais disparam. A tabela de regras não mostra isso.

O que ajuda:

- **Uma regra só onde uma basta.** "warm and not sticky then slow" mantém slow em 19/24 o caminho todo. A maior queda vai de 2,89 para 0,42 ponto.
- **Uma tabela uniforme.** Quando um degrau acima em qualquer entrada é sempre um degrau acima na saída, como em `brigadeiro-even`, nenhuma queda foi achada.
- **Só passos pequenos não bastam.** Com os conjuntos da barraca, uma tabela com as linhas still still slow, still slow brisk e slow brisk fast nunca pula um conjunto, e a saída dela ainda cai 2,26 pontos.
- **O produto no lugar do mínimo,** tanto para o "e" quanto para escalar o conjunto da saída em vez de cortá-lo. Van Broekhoven e De Baets estudam quando uma tabela monótona dá um controlador monótono, e a função importa tanto
  quanto os passos. Aqui o produto acaba com as quedas da barraca e da tabela de passos pequenos, e deixa 3,74 pontos na tabela dividida, que pula de slow para fast.

De todo modo, meça: `python -m fuzzy monotone` segue todas as linhas e todas as colunas da superfície.

## Fechar o laço

Um controlador é usado num **laço**: ele lê, age, e a próxima leitura depende da ação. A simulação do trabalho tem um ar que recebe calor do sol e o perde para a rua, mais depressa com o ventilador ligado.

```mermaid
flowchart LR
    S[sensores] -->|temperatura, umidade| C[controlador fuzzy]
    C -->|velocidade| V[ventilador]
    V --> A[ar da barraca]
    W([sol e panela]) --> A
    A --> S
```

Com um ventilador que fica numa velocidade, a temperatura se acomoda onde o que entra é igual ao que sai: $T = T_{\text{rua}} + q / k$. Um termostato nunca se acomoda. Ele sobe e desce entre as suas duas temperaturas, com o motor em 0 ou em 100 %. O
controlador fuzzy é uma função suave, então acha uma velocidade em que os dois se equilibram. Ele não mira numa temperatura: ninguém escreveu uma. Onde ele se acomoda depende do sol e dos conjuntos, e quem quer exatamente 30 °C
precisa de um controlador que se lembre do próprio erro, como um com um termo integral.

## Erros comuns

- **Ler graus como probabilidades.** Eles não precisam somar 1, e o "e" não é um produto de chances.
- **Deixar um buraco.** Se nenhuma regra cobre uma leitura, o centroide é 0/0. Um código que soma um número minúsculo ao denominador responde 0, que pode ser a pior ação. Decida isso às claras, e procure os buracos.
- **Querer as pontas e usar o centroide.** Se o ventilador tem de parar, os conjuntos têm de passar do universo, ou outra regra tem de pará-lo.
- **Amostrar com poucos pontos,** ou dar às pontas um passo inteiro.
- **Confiar na tabela** para dizer como a saída se move entre as suas casas.
- **Comparar com um rival ruim.** Um controlador fuzzy parece bom ao lado de um termostato mal ajustado.

## Confira o que aprendeu

1. Quais são os graus de 30 °C em cool, warm e hot? E em "warm ou hot"?
2. Calcule à mão o centroide para 32 °C e 60 %. Qual exemplo deste texto é a imagem dele no espelho? Confira com `infer`.
3. Tire a regra "cool and sticky then slow" de uma cópia da barraca e rode `check`. Quais são as pontas do buraco, e por que ele as inclui?
4. Por que `mean-of-maxima` dá cerca de 2 % a 21 °C, e não 0 %? Desenhe still cortado em 5/6.
5. Ponha o produto no lugar do mínimo só em `evaluate`, e rode `monotone` de novo. Depois escale também os conjuntos da saída com ele, em `Grid.curves`. Qual das duas mudanças ajuda?

## Referências

- ZADEH, L. A. Fuzzy sets. Information and Control, 8(3), 338-353, 1965. DOI 10.1016/S0019-9958(65)90241-X. O artigo que define os conjuntos e as suas operações.
- MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic controller. International Journal of Man-Machine Studies, 7(1), 1-13, 1975. DOI 10.1016/S0020-7373(75)80002-2. A inferência deste texto, numa máquina a vapor.
- VAN BROEKHOVEN, E.; DE BAETS, B. Only smooth rule bases can generate monotone Mamdani-Assilian models under center-of-gravity defuzzification. IEEE Transactions on Fuzzy Systems, 17(5), 1157-1174, 2009. DOI 10.1109/TFUZZ.2009.2023328. Quando regras monótonas dão uma saída monótona.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Onde a lógica fuzzy fica entre os jeitos de raciocinar com incerteza e com palavras vagas.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
