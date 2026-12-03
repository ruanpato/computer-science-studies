[English](README.md) · **Português**

# Controlador fuzzy

Um controlador cujo conhecimento é uma lista de frases como "if temperature is warm and humidity is sticky then fan is brisk", e a
inferência de Mamdani, que transforma dois números de sensores em um para um motor. Ele comanda o ventilador de uma barraca que vende brigadeiro numa
feira de rua: o calor derrete os brigadeiros, o ar úmido transforma o granulado em pasta, e vento demais manda as forminhas de papel para o outro lado da rua. Cada passo
entre as leituras e a velocidade é impresso, e o último também é calculado de forma exata, para que o erro do método usual seja conhecido.

| | |
|---|---|
| Área | [Inteligência artificial](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; matplotlib para os gráficos; SciPy em um teste; ruff; unittest |
| Roda em | `python` |

Foi escrito em Python porque as frações dele fazem de uma conta à mão e de uma conta do programa a mesma coisa, e o
NumPy faz de uma superfície de controle inteira uma operação só.

## O que pede

- funções de pertinência em forma de triângulo e de trapézio;
- variáveis linguísticas, com os seus conjuntos, para as entradas e a saída;
- uma base de regras se-então que uma pessoa consiga ler;
- inferência de Mamdani: fuzzificar, aplicar as regras com o mínimo e o máximo, agregar e tirar o centroide;
- gráficos dos conjuntos e da superfície de controle;
- uma leitura seguida à mão por todos os passos.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [fuzzy/model.py](fuzzy/model.py) | conjuntos, variáveis, condições e regras |
| [fuzzy/language.py](fuzzy/language.py) | o formato de texto, e o leitor que aponta cada erro com a sua linha |
| [fuzzy/inference.py](fuzzy/inference.py) | os cinco passos para uma leitura e para vetores delas, e cinco jeitos de defuzzificar |
| [fuzzy/exact.py](fuzzy/exact.py) | a curva de saída como pedaços retos, e o seu centroide sem amostragem |
| [fuzzy/analysis.py](fuzzy/analysis.py), [fuzzy/check.py](fuzzy/check.py) | a superfície, onde ela contraria as regras, o erro da amostragem; leituras sem regra |
| [fuzzy/stall.py](fuzzy/stall.py) | o ar inventado da barraca, um termostato e um ventilador fixo |
| [fuzzy/plots.py](fuzzy/plots.py), [fuzzy/render.py](fuzzy/render.py), [fuzzy/cli.py](fuzzy/cli.py) | os gráficos, os desenhos no terminal e a linha de comando |
| [controllers/](controllers/) | a barraca, a mesma barraca com as regras escritas de outros dois jeitos, e um robô que mantém um gato longe do teclado |
| [tests/](tests/), [demo.sh](demo.sh) | testes de unidade e execuções de ponta a ponta; a sessão roteirizada de `./run ... demo` |

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run artificial-intelligence/fuzzy-controller test                                                                          # todos os testes
./run artificial-intelligence/fuzzy-controller run infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55       # os cinco passos
./run artificial-intelligence/fuzzy-controller run plot controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55        # cinco gráficos em build/plots
./run artificial-intelligence/fuzzy-controller demo                                                                          # dez cenas, sem entrada
./run artificial-intelligence/fuzzy-controller shell                                                                         # um terminal onde python -m fuzzy roda
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia `python -m fuzzy` nesta pasta e acrescenta os
argumentos dele.

### Nativo

Nesta pasta, com Python 3.12 ou mais novo, NumPy e, para o `plot`, matplotlib.

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `python3`, `python3-venv`; depois `python3 -m venv .venv && .venv/bin/pip install numpy matplotlib` | `.venv/bin/python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy` |
| macOS | Python do python.org ou do Homebrew; depois o mesmo `venv` | `.venv/bin/python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy` |
| Windows | Python do python.org; depois `py -m venv .venv` e `.venv\Scripts\pip install numpy matplotlib` | `.venv\Scripts\python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy` |

Com o SciPy também, `python -m unittest discover -s tests` roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e precisa ainda do ruff.
Tudo foi rodado no contêiner, com Python 3.14 e NumPy 2.5; nada foi rodado nativamente.

### Comandos

| Comando | O que faz |
|---|---|
| `show FILE` | desenha os conjuntos de cada variável e lista as regras |
| `infer FILE NAME=VALUE...` | segue uma leitura pelos cinco passos; `--points` diz quantos pontos a curva tem, 201 sem ele |
| `sweep FILE INPUT NAME=VALUE...` | a saída conforme uma entrada cresce e as outras ficam |
| `surface FILE` | uma tabela da saída sobre as duas entradas |
| `methods FILE NAME=VALUE...` | uma curva lida pelos cinco métodos de defuzzificação |
| `errors FILE NAME=VALUE...` | o erro do centroide contra o número de pontos |
| `monotone FILE...` | a maior queda e a maior subida da saída conforme uma entrada cresce |
| `check FILE` | leituras que nenhuma regra cobre, conjuntos que ninguém usa, regras repetidas |
| `simulate FILE` | uma tarde na barraca, ao lado de um termostato e de um ventilador fixo |
| `plot FILE [NAME=VALUE...]` | os gráficos, em `build/plots`; `--format png` e `--dir` mudam isso |

`infer`, `sweep`, `surface`, `monotone`, `simulate` e `plot` aceitam `--method`. `--no-color` e a variável `NO_COLOR` desligam as cores. O
código de saída é 0, 1 quando o `check` acha leituras sem resposta, ou 2 para um erro num arquivo ou num comando.

### Exemplo

```text
$ python -m fuzzy show controllers/brigadeiro-stall.fuzzy
The brigadeiro stall

  input temperature in °C
    cool |████████████▇▆▆▅▄▄▃▂▂▁                                       | trapezoid 15 15 20 26
    warm |           ▁▂▂▃▄▄▅▆▆▇███▇▆▆▅▄▄▃▂▂▁                           | triangle 20 26 32
    hot  |                       ▁▂▂▃▄▄▅▆▆▇████████████████████████████| trapezoid 26 32 45 45
          15                           30                            45

  input humidity in %
    dry      |████████████████████▇▆▆▅▄▄▃▂▂▁                               | trapezoid 0 0 30 50
    pleasant |                   ▁▂▂▃▄▄▅▆▆▇███▇▆▆▅▄▄▃▂▂▁                   | triangle 30 50 70
    sticky   |                               ▁▂▂▃▄▄▅▆▆▇████████████████████| trapezoid 50 70 100 100
              0                            50                           100

  output fan in %
    still |██▇▇▆▆▅▅▄▄▃▃▂▂▁                                              | triangle 0 0 25
    slow  | ▁▂▂▃▃▄▄▅▅▆▆▇▇███▇▇▆▆▅▅▄▄▃▃▂▂▁                               | triangle 0 25 50
    brisk |                ▁▂▂▃▃▄▄▅▅▆▆▇▇███▇▇▆▆▅▅▄▄▃▃▂▂▁                | triangle 25 50 75
    fast  |                               ▁▂▂▃▃▄▄▅▅▆▆▇▇███▇▇▆▆▅▅▄▄▃▃▂▂▁ | triangle 50 75 100
    gale  |                                              ▁▂▂▃▃▄▄▅▅▆▆▇▇██| triangle 75 100 100
           0                            50                           100

  rules
    1. if temperature is cool and humidity is not sticky then fan is still
    2. if temperature is cool and humidity is sticky then fan is slow
    3. if temperature is warm and humidity is not sticky then fan is slow
    4. if temperature is warm and humidity is sticky then fan is brisk
    5. if temperature is hot and humidity is dry then fan is brisk
    6. if temperature is hot and humidity is pleasant then fan is fast
    7. if temperature is hot and humidity is sticky then fan is gale
```

As palavras do controlador são em inglês. Na temperatura, *cool*, *warm* e *hot* são fresco, morno e quente; na umidade, *dry*, *pleasant* e *sticky* são seco, agradável e
pegajoso; no ventilador, *still*, *slow*, *brisk*, *fast* e *gale* são parado, devagar, animado, rápido e ventania.

## O formato de um controlador

Um comando por linha. `#` começa um comentário, e maiúsculas, espaços a mais e recuo não importam.

```text
title The brigadeiro stall

input temperature in °C from 15 to 45
  cool is trapezoid 15 15 20 26
  warm is triangle 20 26 32
  hot is trapezoid 26 32 45 45

output fan in % from 0 to 100
  slow is triangle 0 25 50
  fast is triangle 50 75 100
  otherwise 50

rule if temperature is hot then fan is fast
rule if temperature is cool or temperature is warm then fan is slow
```

| Comando | Significado |
|---|---|
| `title TEXT` | o nome que os comandos mostram |
| `input NAME in UNIT from LOW to HIGH` | uma entrada e o seu universo, o intervalo em que ela vive; `in UNIT` pode faltar |
| `output NAME in UNIT from LOW to HIGH` | a saída; um controlador tem uma |
| `NAME is triangle A B C` | um conjunto da variável de cima, com grau 0 em A, 1 em B e 0 em C |
| `NAME is trapezoid A B C D` | o mesmo, com grau 1 de B a C |
| `otherwise N` | embaixo da saída: o que responder quando nenhuma regra dispara |
| `rule if CONDITION then NAME is SET` | as condições são ligadas por `and` e `or`, e o `and` liga mais forte; `is not` é o complemento |

Dois cantos iguais no começo ou no fim fazem um lado vertical, e é assim que um conjunto chega à ponta do universo. Um arquivo com erros é
recusado, e todos eles aparecem:

```text
$ python -m fuzzy show tests/controllers/broken.fuzzy
fuzzy: tests/controllers/broken.fuzzy:4: a triangle takes 3 numbers, its corners from left to right, and there are 2
fuzzy: tests/controllers/broken.fuzzy:5: the corner 9 is outside the universe of weather, from 0 to 8
fuzzy: tests/controllers/broken.fuzzy:6: 'blob' is not a shape; use triangle or trapezoid
fuzzy: tests/controllers/broken.fuzzy:10: 'maybe' does not start a statement; use title, input, output, otherwise, rule, or a set as in 'warm is triangle 20 26 32'
fuzzy: tests/controllers/broken.fuzzy:12: there is no input 'wether'; there is: weather
fuzzy: tests/controllers/broken.fuzzy:13: umbrella has no set 'ajar'; it has: shut, open
fuzzy: tests/controllers/broken.fuzzy:14: write a rule as 'rule if temperature is hot then fan is fast'
```

## Conceitos

Num conjunto comum, 28 °C é morno ou não é. Num **conjunto fuzzy** ele tem um **grau**, de 0 a 1, e pode ser em parte morno e em parte quente. Uma
**variável linguística** é uma grandeza com palavras para os seus valores, cada uma um conjunto fuzzy. Uma regra então também vale até um grau, e várias regras agem ao
mesmo tempo, cada uma com a sua força.

```mermaid
flowchart LR
    S([leituras]) --> F["1. fuzzificar<br/>graus dos conjuntos"]
    F --> R["2. aplicar as regras<br/>and = mín, or = máx"]
    R --> C["3. cortar<br/>os conjuntos da saída"]
    C --> A["4. agregar<br/>máx dos cortados"]
    A --> D["5. defuzzificar<br/>centroide"]
    D --> O([um número])
```

### Uma leitura à mão

28 °C e 55 % de umidade. `python -m fuzzy infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55` imprime os mesmos números.

**1. Fuzzificar.** 28 está no lado que desce de warm, de 26 a 32, e no lado que sobe de hot:

$$
\mu_{\text{warm}}(28) = \frac{32 - 28}{32 - 26} = \frac{2}{3} \qquad
\mu_{\text{hot}}(28) = \frac{28 - 26}{32 - 26} = \frac{1}{3} \qquad
\mu_{\text{cool}}(28) = 0
$$

$$
\mu_{\text{pleasant}}(55) = \frac{70 - 55}{70 - 50} = \frac{3}{4} \qquad
\mu_{\text{sticky}}(55) = \frac{55 - 50}{70 - 50} = \frac{1}{4} \qquad
\mu_{\text{dry}}(55) = 0
$$

**2. Aplicar as regras.** `and` é o menor grau, e `not` é um menos o grau. As regras com cool ou dry têm força 0.

| Regra | Força | Conjunto |
|---|---|---|
| 3. warm e não sticky | $\min(2/3,\ 1 - 1/4) = 2/3$ | slow |
| 4. warm e sticky | $\min(2/3,\ 1/4) = 1/4$ | brisk |
| 6. hot e pleasant | $\min(1/3,\ 3/4) = 1/3$ | fast |
| 7. hot e sticky | $\min(1/3,\ 1/4) = 1/4$ | gale |

**3. Cortar.** Cada conjunto da saída é cortado na força da sua regra: o que está acima se perde. Quando duas regras concluem o mesmo conjunto, conta a mais
forte.

**4. Agregar.** A curva de saída é o mais alto dos conjuntos cortados em cada velocidade $y$. Os seus cantos são onde uma reta encontra a seguinte. Slow
é cortado em 2/3, que o lado que sobe, $y/25$, alcança em $y = 50/3$ e o lado que desce, $(50 - y)/25$, em $100/3$. Esse lado desce até o topo de
brisk, 1/4, em $43{,}75$. O lado que sobe de fast, $(y - 50)/25$, deixa 1/4 em $56{,}25$ e é cortado em 1/3 de $175/3$ a $275/3$; o lado que
desce encontra o topo de gale, 1/4, em $93{,}75$.

```text
$ python -m fuzzy infer controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55
...
4. Aggregate: the highest of the clipped sets
        | ▁▂▂▃▃▄▄▅▅▆▆▆▆▆▆▆▆▆▆▆▅▅▄▄▃▃▂▂▂▂▂▂▂▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▃▂▂▂▂|
         0                            50                           100

  as straight pieces, with the height at both ends of each one:

     from        to  height      to     area     moment
   0.0000   16.6667  0.0000  0.6667   5.5556    61.7284
  16.6667   33.3333  0.6667  0.6667  11.1111   277.7778
  33.3333   43.7500  0.6667  0.2500   4.7743   180.2421
  43.7500   56.2500  0.2500  0.2500   3.1250   156.2500
  56.2500   58.3333  0.2500  0.3333   0.6076    34.8428
  58.3333   91.6667  0.3333  0.3333  11.1111   833.3333
  91.6667   93.7500  0.3333  0.2500   0.6076    56.3030
  93.7500  100.0000  0.2500  0.2500   1.5625   151.3672
                              total  38.4549  1751.8446

5. Defuzzify: the centre of gravity of the curve
  fan = 45.56 %
  from 201 points of the curve: 45.557482
  from the pieces, moment / area: 45.555869, exactly 80725/1772
```

**5. Defuzzificar.** A saída é o centro de gravidade da área sob a curva:

$$
y^{\ast} = \frac{\int y \mu(y) dy}{\int \mu(y) dy}
$$

Um pedaço de $(a, p)$ a $(b, q)$ tem área $(b - a)(p + q)/2$ e momento $(b - a)(p(2a + b) + q(a + 2b))/6$. Para o primeiro pedaço,
$50/3 \cdot (2/3)/2 = 50/9$ e $50/3 \cdot (2/3) \cdot (100/3)/6 = 5000/81$. As oito áreas somam $11075/288$, e os momentos divididos por isso dão

$$
y^{\ast} = \frac{80725}{1772} \approx 45{,}556
$$

O ventilador roda a 45,6 %: um pouco abaixo de brisk, porque está mais morno do que quente.

### O erro da amostragem

Um controlador costuma somar a curva em alguns pontos do universo em vez de cortá-la em pedaços, o que funciona para conjuntos de qualquer forma. O
programa também faz isso, em 201 pontos e com a regra dos trapézios, e tem o valor exato para comparar:

```text
$ python -m fuzzy errors controllers/brigadeiro-stall.fuzzy temperature=28 humidity=55
The brigadeiro stall
  the exact centroid is 80725/1772, about 45.555869

  points  trapezoidal rule  plain sums
      11         +0.864955   +2.553375
      21         +0.113337   +0.985887
      51         +0.019216   +0.371040
     101         +0.004580   +0.180996
     201         +0.001613   +0.089955
     501         +0.000184   +0.035556
    1001         +0.000065   +0.017756
   10001         -0.000000   +0.001770

  how far each centroid is from the exact one; the controller uses the trapezoidal rule
```

As somas simples, $\sum y \mu(y) / \sum \mu(y)$, dão às duas pontas do universo o peso de um passo inteiro, embora só meio passo esteja dentro dele. Aqui a
curva está acima de zero em 100, então elas puxam a resposta para cima, e o erro só cai pela metade quando os pontos dobram.

### Quando nenhuma regra dispara

A curva é então zero em todo lugar, e o centroide é 0/0. O programa não responde 0 nem o meio por acidente: o arquivo diz o que fazer com
`otherwise`, e sem ele a leitura é um erro. O `check` acha essas leituras com as pontas exatas, porque disparar ou não só muda num canto
de um conjunto:

```text
$ python -m fuzzy check controllers/cat-and-keyboard.fuzzy
The cat and the keyboard
  inputs: 1, rules: 3

  remark   line 10: no rule fires for distance from 90 to 110, and the output is 0
```

### Regras que concordam e um ventilador que não

Toda regra da barraca pede a mesma velocidade ou mais quando o ar esquenta ou fica mais úmido. A saída da inferência de Mamdani nem sempre obedece.
[controllers/brigadeiro-split.fuzzy](controllers/brigadeiro-split.fuzzy) tem a mesma tabela de regras, com a regra 3 escrita como duas: uma para dry e uma para pleasant.

```text
$ python -m fuzzy sweep controllers/brigadeiro-split.fuzzy humidity temperature=27.25
The brigadeiro stall, one rule split in two
  fan as humidity grows, with temperature = 27.25

...
        30     31.24  ████████████▌
        35     39.58  ███████████████▉
        40     41.92  ████████████████▊
        45     39.58  ███████████████▉  falls
        50     39.03  ███████████████▋  falls
        55     40.99  ████████████████▍
...
```

Entre 40 % e 50 % o ar fica mais úmido e o ventilador desacelera 2,9 pontos. Em 40 % o ar é metade dry e metade pleasant, então cada uma das duas regras de slow vale até 1/2, e
slow é cortado ali. Em 50 % uma delas vale até 19/24, a área de slow cresce e puxa o centroide para baixo, enquanto fast é cortado em 5/24 nos dois. "Not sticky" é
1 nos dois, então com uma regra só slow não muda.

```text
$ python -m fuzzy monotone controllers/brigadeiro-even.fuzzy controllers/brigadeiro-split.fuzzy controllers/brigadeiro-stall.fuzzy
The largest fall and rise as one input grows (centroid)
  over 241 readings of each input, from any earlier reading to any later one

  controller        input        output     by  where
  brigadeiro-even   temperature  falls   never
  brigadeiro-even   temperature  rises   50.00  25.00 to 75.00 for temperature 15 to 32, humidity 50
  brigadeiro-even   humidity     falls   never
  brigadeiro-even   humidity     rises   50.00  25.00 to 75.00 for humidity 0 to 70, temperature 26
  brigadeiro-split  temperature  falls   never
  brigadeiro-split  temperature  rises   66.67  8.33 to 75.00 for temperature 15 to 32, humidity 50
  brigadeiro-split  humidity     falls    2.89  41.92 to 39.03 for humidity 40 to 50, temperature 27.25
  brigadeiro-split  humidity     rises   41.67  50.00 to 91.67 for humidity 0 to 70, temperature 32
  brigadeiro-stall  temperature  falls   never
  brigadeiro-stall  temperature  rises   66.67  8.33 to 75.00 for temperature 15 to 32, humidity 50
  brigadeiro-stall  humidity     falls    0.42  43.86 to 43.44 for humidity 36.25 to 50, temperature 27.88
  brigadeiro-stall  humidity     rises   41.67  50.00 to 91.67 for humidity 0 to 70, temperature 32
```

A barraca ainda cai 0,42 ponto em algum lugar. `brigadeiro-even`, em que um degrau acima em qualquer entrada é sempre um degrau acima no ventilador, não cai em nenhuma das leituras medidas, e ventila mais nos dias frescos. "Never" é uma medição sobre
uma tabela de leituras, e não uma demonstração.

A explicação completa está em [Controle fuzzy](../notes/fuzzy-control.pt-BR.md), com os métodos de defuzzificação e o que mantém um controlador monótono.

## Uma tarde na barraca

O `simulate` põe o controlador em laço com o ar da barraca, das 14:00 às 18:00. O ar troca calor e umidade com a rua, mais quando o ventilador está mais rápido, e recebe os dois
do sol e de uma panela de brigadeiro que vai ao fogão três vezes:

$$
\frac{dT}{dt} = q(t) - k (T - T_{\text{rua}}) \qquad k = 0{,}05 + 0{,}25 \cdot \frac{\text{ventilador}}{100} \text{ por minuto}
$$

e o mesmo para a umidade. Os sensores são lidos a cada meio minuto.

```text
$ python -m fuzzy simulate controllers/brigadeiro-stall.fuzzy
...
                 hottest  melting  dampest  soggy  windy  energy  travel
  fuzzy             32.4        0     63.1      0      0    20.0     139
  thermostat        31.4        0     68.3      0    157    65.4    1600
  fixed at 60 %     33.3     23.5     62.0      0      0    21.6       0
  no fan            47.8      205     92.6  126.5      0     0.0       0

  melting, soggy, windy: minutes at 33 °C, 70 % of humidity or
  80 % of the fan, or more. energy: % of the energy at full speed, which goes
  with the cube of the speed. travel: all the changes of speed, added up.
```

O termostato liga o ventilador na velocidade máxima a 30 °C e desliga a 28 °C. Ele mantém a barraca 1 °C mais fresca no pior momento, com o triplo da energia, e deixa as forminhas no ar por 157 minutos. O ventilador fixo gasta mais ou menos
a energia do fuzzy e deixa os brigadeiros derreterem por 23,5 minutos, porque trabalha às 18:00 o mesmo que às 14:30. O modelo, as constantes e os três limites são inventados: a tabela
mostra para que serve a simulação, e não que um controlador fuzzy vence um termostato bem ajustado.

## Testes

`./run artificial-intelligence/fuzzy-controller test` roda o [tests/run-tests.sh](tests/run-tests.sh), que imprime uma linha por verificação com o que ela demonstra:

- `ruff format --check` e `ruff check`;
- [tests/test_inference.py](tests/test_inference.py): o exemplo acima em frações, com a área cortada em retângulos e triângulos, e mais seis leituras resolvidas à mão; os cinco métodos em formas
  cuja resposta é conhecida; 300 controladores sorteados com buracos, lados verticais, `or` e `not`, em que o centroide amostrado, o exato e integrais do SciPy têm de concordar; leituras fora do universo, e leituras que nenhuma regra cobre;
- [tests/test_analysis.py](tests/test_analysis.py): o ventilador nunca desacelera quando esquenta, conferido com centroides exatos em 61 x 41 leituras; quanto ele desacelera quando fica mais úmido, para cada jeito de escrever as regras; a ordem do erro da amostragem; os buracos que o `check` acha; o ar da barraca contra balanços
  resolvidos à mão;
- [tests/test_language.py](tests/test_language.py): todos os comandos, e 27 tipos de erro, cada um com a sua linha e o seu conselho;
- [tests/test_documents.py](tests/test_documents.py): as sessões mostradas neste README e no texto de conceitos, nas duas línguas, são o que o programa imprime;
- execuções de ponta a ponta de todos os comandos, comparadas com [tests/expected/](tests/expected/), os gráficos e a demonstração.

Uma falha imprime a diferença para o arquivo esperado, ou a saída do comando que falhou. `sh tests/run-tests.sh --record` regrava os arquivos esperados.

Não há comparação com uma biblioteca de lógica fuzzy: a imagem não tem nenhuma. O centroide exato, as integrais do SciPy e as contas à mão ocupam o lugar dela.

## Limitações

- Os conjuntos são só triângulos e trapézios, e `and`, `or` e `not` são o mínimo, o máximo e o complemento. Existem outras formas e outros operadores.
- Um controlador tem uma saída. As regras não têm pesos.
- O centroide nunca chega às pontas do universo: o ventilador da barraca vai de 8,33 % a 91,67 %, porque o centroide do último triângulo não fica na ponta dele. O ventilador nunca está desligado.
- A saída pode ir um pouco contra as regras, como mostrado acima. Isso é medido, e não evitado.
- Os sensores da simulação não têm ruído nem atraso, o motor responde na hora, e a umidade relativa é tratada como uma quantidade que se mistura em linha reta, o que ela não é.
- O `monotone`, e a tabela e o gráfico da superfície, aceitam controladores com no máximo duas entradas.
- Os conjuntos e as regras foram escolhidos a gosto, e não ajustados.

## Além do enunciado

- **Um centroide exato**: a curva cortada em pedaços retos com frações, ao lado da amostrada, e `errors` para comparar as duas.
- **Cinco métodos de defuzzificação**: `methods` lê uma curva com todos eles, e `surface --method mean-of-maxima` mostra por que um motor não gostaria de alguns.
- **Onde a saída contraria as regras**: `monotone` e `sweep`, com a mesma tabela de regras escrita de dois jeitos.
- **Uma busca por buracos**: `python -m fuzzy check tests/controllers/suspicious.fuzzy` acha leituras sem regra, conjuntos sem uso e condições repetidas.
- **Uma simulação no tempo**: `simulate`, com um termostato e um ventilador fixo ao lado do fuzzy, no terminal e como gráfico.
- **Um gráfico da inferência**: `plot` com uma leitura desenha cada regra que dispara, o seu conjunto cortado e a curva que elas formam juntas.

As regras daqui parecem as do [sistema especialista](../expert-system/README.pt-BR.md), que disparam ou não disparam e são encadeadas. Neste trabalho toda regra dispara até um grau, nenhuma alimenta outra, e a resposta é um número entre todas elas.

## Referências

- ZADEH, L. A. Fuzzy sets. Information and Control, 8(3), 338-353, 1965. DOI 10.1016/S0019-9958(65)90241-X.
- MAMDANI, E. H.; ASSILIAN, S. An experiment in linguistic synthesis with a fuzzy logic controller. International Journal of Man-Machine Studies, 7(1), 1-13, 1975. DOI 10.1016/S0020-7373(75)80002-2.
- VAN BROEKHOVEN, E.; DE BAETS, B. Only smooth rule bases can generate monotone Mamdani-Assilian models under center-of-gravity defuzzification. IEEE Transactions on Fuzzy Systems, 17(5), 1157-1174, 2009. DOI 10.1109/TFUZZ.2009.2023328.
- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
