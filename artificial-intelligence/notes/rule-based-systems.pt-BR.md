[English](rule-based-systems.md) · **Português**

# Sistemas baseados em regras

Um sistema especialista guarda o que uma pessoa sabe sobre um assunto em regras, "se isto e aquilo, então aquilo
outro", separadas do programa que raciocina com elas. O mesmo programa funciona com qualquer conjunto de regras e
consegue mostrar as regras por trás de cada conclusão. Raciocinar é encadear regras: para frente, do que se sabe até
tudo o que decorre disso, ou para trás, de uma pergunta até o que a resolveria.

**Antes de ler:** implicação lógica, grafos e recursão.
**Neste repositório:** [expert-system](../expert-system/README.pt-BR.md), um pequeno shell com três conjuntos de regras. O
[mini-Prolog](../../programming-languages/mini-prolog/README.pt-BR.md) leva adiante o encadeamento para trás, com variáveis.

## O conhecimento separado do programa

Um sistema especialista tem três partes:

- a **base de conhecimento**: fatos e regras sobre o assunto, escritos por pessoas;
- a **memória de trabalho**: o que se sabe sobre o caso em questão;
- o **motor de inferência**: o programa que aplica as regras e que não sabe nada do assunto.

O motor com a sua interface e sem as regras é chamado de **shell**.

```mermaid
flowchart LR
    P[pessoa] <-->|perguntas, respostas,<br/>how, why| E[motor de inferência]
    E <--> M[memória de trabalho]
    K[base de conhecimento] --> E
    X[alguém que conhece<br/>o assunto] --> K
```

| | Programa comum | Sistema especialista |
|---|---|---|
| Onde está o conhecimento | espalhado pelo código | em regras, em um arquivo próprio |
| Ordem dos passos | escrita por quem programa | escolhida pelo motor, a partir das regras e do caso |
| Uma mudança no assunto | mudar o código e testar de novo | acrescentar ou mudar uma regra e procurar conflitos com as outras |
| Dados que faltam | em geral, um erro | as regras que precisam deles não se aplicam, e as outras sim |
| A resposta | um resultado | um resultado e as regras por trás dele |
| Combina com | um procedimento conhecido: folha de pagamento, ordenação | muitas regras práticas soltas: defeitos, classificação, configuração |

As regras estão sempre disponíveis, dão a mesma resposta ao mesmo caso e podem ser copiadas e lidas por outras pessoas. Elas não
aprendem com o que acontece, não percebem um caso em que ninguém pensou e param de repente na borda do assunto, onde uma pessoa
ainda teria bom senso. Por isso um sistema assim apoia quem decide. Ele não substitui quem escreve as regras, as mantém em dia e
responde pela decisão.

## Fatos, regras e outros jeitos de escrever conhecimento

No trabalho, um **fato** é um par de atributo e valor, como `battery is flat`, e uma **regra** tem condições ligadas por "and", e
conclusões:

```text
rule amplifier-off
  if battery is charged
  and amplifier light is off
  then amplifier is without power
```

Lida como lógica, com $p$, $q$ e $r$ para os três fatos, ela é $p \land q \rightarrow r$. Uma fórmula assim, com uma conjunção de fatos de
um lado e um fato do outro, é uma **cláusula definida**. Uma regra com duas conclusões são duas cláusulas definidas, e um "ou" entre
condições é escrito como duas regras.

Outros dois jeitos clássicos de escrever conhecimento:

- Uma **rede semântica** é um grafo: os nós são coisas e tipos de coisas, e as setas são relações como "é um" ou "tem". O que se diz de um tipo é
  herdado por tudo o que é daquele tipo.
- Um **frame** (quadro) agrupa o que se sabe sobre uma coisa em campos com valores, valores padrão e procedimentos, quase como um objeto com os seus
  atributos.

```mermaid
flowchart LR
    Farofa -->|é um| cachorro
    cachorro -->|é um| animal
    Farofa -->|dorme em cima dos| cabos
    cabos -->|alimentam o| amplificador
    amplificador -->|está no| carro[carro da pamonha]
    animal -->|gosta de| calor
```

Regras dizem o que decorre do quê, e redes e frames dizem como as coisas se relacionam. Os sistemas costumam combiná-los.

## Encadeamento para frente

O encadeamento para frente parte dos dados: aplica toda regra cujas condições são conhecidas, o que torna mais fatos conhecidos, e
continua até não sair nada de novo.

### Como funciona

```text
para_frente(regras, conhecidos):
    repete:
        para cada regra que não disparou:
            se todas as suas condições estão em conhecidos:
                acrescenta as conclusões a conhecidos e lembra a regra como motivo delas
    até que uma passada pelas regras não dispare nenhuma
```

Ele termina porque cada regra dispara no máximo uma vez. O resultado não depende da ordem das regras: um fato nunca é retirado, então uma
regra que pode disparar em algum momento ainda pode disparar depois. O que se conhece no fim é o menor conjunto que contém os fatos
iniciais e satisfaz todas as regras.

### Exemplo resolvido

O caso `farofa` do carro da pamonha: dez fatos são conhecidos, entre eles `dashboard is bright`, `amplifier light is off` e
`dog is on the cables`. As regras são tentadas na ordem do arquivo.

| Regra que dispara | Fato novo |
|---|---|
| `battery-charged`: dashboard is bright | battery is charged |
| `battery-charged-by-engine`: engine is starts | nada de novo |
| `amplifier-off`: battery is charged, amplifier light is off | amplifier is without power |
| `dog-on-the-cables`: amplifier is without power, dog is on the cables | fault is an unplugged cable |
| `move-the-dog`: fault is an unplugged cable | remedy is a biscuit at the other end of the car |
| `town-eats-bread`: loudspeaker is silence | town is eating bread |

A segunda passada não dispara nada. Seis das 25 regras dispararam, e a última não tem nada a ver com o defeito: o encadeamento para
frente acha tudo o que decorre, interesse ou não.

### Custo

Com $r$ regras de no máximo $c$ condições há no máximo $r + 1$ passadas, então $O(r^2 c)$ conferências no pior caso, quando as regras estão na ordem
contrária à da cadeia. Contar as condições que faltam em cada regra, e atualizar os contadores quando um fato fica conhecido, torna o custo linear no
tamanho da base. Para regras com variáveis, o algoritmo Rete, de Forgy, guarda as combinações parciais das condições entre um passo e o
seguinte.

### No código

`forward`, em `expert/inference.py`. Ele devolve a memória, um dicionário de cada fato conhecido para o seu motivo, e as regras que dispararam em
cada passada.

## Encadeamento para trás

O encadeamento para trás parte de um objetivo, como `fault is an unplugged cable`, e pergunta o que o estabeleceria. Cada regra que conclui o
objetivo o transforma nos objetivos das suas condições. Um fato que nenhuma regra conclui é perguntado à pessoa.

### Como funciona

```text
estabelece(objetivo):
    se o objetivo é conhecido: sim
    se o objetivo já está sendo tentado: não, este caminho é um círculo
    para cada regra que conclui o objetivo, em ordem:
        se estabelece(c) para toda condição c da regra, em ordem:
            o objetivo é conhecido, por causa da regra
            sim
    se há uma pergunta sobre o atributo do objetivo, ainda não feita:
        faz a pergunta e lembra a resposta
        sim se a resposta é o valor do objetivo
    não
```

Isto é uma busca em profundidade em um grafo com dois tipos de nós: um objetivo é alcançado por **qualquer** uma das suas regras, e uma
regra precisa de **todas** as suas condições. A resposta "unknown" não torna nada conhecido. As regras que precisam dela falham, e outras ainda podem
funcionar.

### Exemplo resolvido

O objetivo é `fault is an unplugged cable`, com as respostas do mesmo caso:

```mermaid
flowchart TD
    G["fault is an unplugged cable?"] --> R1{{"dog-on-the-cables"}}
    R1 --> A["amplifier is without power?"]
    R1 --> D(["dog is on the cables?<br/>3ª pergunta: sim"])
    A --> R2{{"amplifier-off"}}
    R2 --> B["battery is charged?"]
    R2 --> L(["amplifier light is off?<br/>2ª pergunta: sim"])
    B --> R3{{"battery-charged"}}
    R3 --> K(["dashboard is bright?<br/>1ª pergunta: sim"])
```

Três perguntas e três regras bastam, enquanto o encadeamento para frente partiu de nove respostas. Quando o objetivo é aberto, "qual é o
defeito?", o motor tenta um defeito possível de cada vez e faz cinco das onze perguntas.

### Regras em círculo

Em uma cidade pequena a Neide sabe de um segredo se o Clodoaldo sabe, e o Clodoaldo sabe se a Neide sabe:

```text
clodoaldo-from-neide:       if Neide is informed then Clodoaldo is informed
neide-from-clodoaldo:       if Clodoaldo is informed then Neide is informed
clodoaldo-from-the-bakery:  if cake is a cake with her name then Clodoaldo is informed
zuleide-from-both:          if Clodoaldo is informed and Neide is informed then Zuleide is informed
```

O encadeamento para frente não tem dificuldade: uma regra dispara quando as suas condições são conhecidas, e um círculo sem uma fonte de fora nunca
começa. O encadeamento para trás feito sem cuidado nunca termina, porque cada objetivo leva ao outro. Cortar a busca quando um objetivo já está sendo tentado está
certo, porque um argumento que usa a própria conclusão não mostra nada. Mas o corte tem um efeito colateral, que aparece no objetivo
`Zuleide is informed`:

1. `Clodoaldo is informed?` tenta `clodoaldo-from-neide`, que precisa de `Neide is informed`, que precisa de `Clodoaldo is informed`: um círculo, então a Neide
   falha.
2. `clodoaldo-from-the-bakery` funciona: o Clodoaldo está informado.
3. `Neide is informed?` já foi tentado sem sucesso. Se essa falha fosse definitiva, a Zuleide não estaria informada, e isso está errado: a Neide só falhou
   porque o Clodoaldo ainda não estava resolvido.

Por isso as falhas só valem para a passada atual pelo objetivo. Quando uma passada cortou um círculo, falhou e tornou algum fato conhecido, o objetivo é tentado de novo
desde o começo. Quando uma passada não torna nada novo conhecido, cada objetivo que falhou só tem regras que precisam de outros objetivos que falharam, então
nenhum deles pode ser estabelecido, e a falha é definitiva. Cada passada repetida torna pelo menos mais um fato conhecido, então há no máximo tantas
quantos são os fatos da base.

### Custo

Dentro de uma passada cada objetivo é expandido uma vez, então uma passada é linear no tamanho das regras de que o objetivo depende. As repetições multiplicam isso pelo
número de fatos, no pior caso. Sem lembrar falha nenhuma, $n$ objetivos que dependem todos uns dos outros seriam buscados por cerca de $n!$
caminhos.

### No código

`Backward`, em `expert/inference.py`: `prove` repete as passadas e `_search` é o pseudocódigo. Um teste compara as duas estratégias com o cálculo mais simples possível em 1500
conjuntos aleatórios de regras com círculos.

## How e why

Como o raciocínio é feito de regras que pessoas escreveram, o motor pode mostrá-lo.

- **How**, como se chegou a isto? Cada fato conhecido guarda a regra que o estabeleceu. Siga as condições da regra, e as condições das delas, até as respostas: os motivos de uma
  conclusão formam uma árvore. Eles nunca formam um círculo, porque uma regra só dispara quando as suas condições já são conhecidas.
- **Why**, por que esta pergunta? No momento de uma pergunta, o encadeamento para trás tem uma pilha de objetivos e regras à espera da resposta. O topo da pilha é a regra que precisa dela, e
  perguntar "why" de novo sobe um nível, até o objetivo da consulta.
- **Why not**, por que não aquela outra conclusão? Olhe as regras que a concluem e quais das suas condições não são conhecidas.

```text
answer> why
  To find out whether battery is charged, I am trying rule battery-charged:
    if dashboard is bright (what I am asking about)
    then battery is charged
answer> why
  To find out whether fault is an empty tank, I am trying rule no-fuel:
    if battery is charged (what I am trying to establish)
    and engine is coughs (to be checked later)
    and fuel gauge is empty (to be checked later)
    then fault is an empty tank
```

## Como escolher a estratégia

| | Para frente | Para trás |
|---|---|---|
| Parte de | os dados | um objetivo |
| Faz | tudo o que decorre | só o que importa para o objetivo |
| Perguntas | todos os dados vêm antes | feitas quando é preciso, então são menos |
| Combina com | monitoramento, configuração, dados que chegam sozinhos | diagnóstico, em que cada resposta custa um teste ou uma pergunta |
| Fraco quando | poucas conclusões importam entre muitas | há muitos objetivos possíveis e poucos dados |
| Por que pergunta | não pergunta | a pilha de objetivos responde |

As duas dão a mesma resposta ao mesmo objetivo. Só com cláusulas definidas, as duas são corretas e completas: estabelecem um fato se, e somente se, ele decorre das regras e dos
dados. O shell as combina: vai para trás até achar o defeito e depois para frente, do que sabe, para dizer o remédio.

## Daqui ao Prolog

Os fatos deste texto não têm variáveis, então "se a Farofa é um cachorro, a Farofa é um animal" tem de ser escrito para cada cachorro. Com variáveis uma regra é escrita uma vez, como em
`animal(X) :- dog(X).`, e um objetivo não precisa mais ser igual a uma conclusão: ele tem de **unificar** com ela. A busca é a mesma, as regras em ordem e as condições em ordem, e se
chama resolução SLD. Duas diferenças importam:

- O Prolog procura todos os jeitos de estabelecer um objetivo, voltando à última escolha, e este shell para no primeiro.
- O Prolog padrão não procura círculos. Uma regra que leva de volta ao próprio objetivo continua para sempre.

O [mini-Prolog](../../programming-languages/mini-prolog/README.pt-BR.md) roda os dois conjuntos de regras deste texto com o caso como argumento, então uma consulta também pode perguntar em que casos um defeito
acontece. A fofoca, na ordem mostrada acima, nunca chega à resposta lá, e o README mostra por quê. [Unificação e resolução](../../programming-languages/notes/unification-and-resolution.pt-BR.md) explica as duas
ideias.

## Erros comuns

- **Tomar "não estabelecido" por "falso".** A resposta pode ser desconhecida, ou pode faltar a regra. Uma regra que precisa do contrário de alguma coisa tem de perguntar por ele, como em
  `engine is nothing`.
- **Tornar definitivas as falhas dentro de um círculo**, como mostrado acima. Só dá errado em algumas ordens das regras, então poucos exemplos não revelam o erro.
- **Mudar um valor em um lugar só.** Se uma pergunta aceita `clicks` e uma regra testa `click`, a regra nunca dispara. O leitor do trabalho recusa uma base assim.
- **Uma regra longa onde uma curta já conclui o mesmo.** Parece mais cuidado e não muda nada.
- **Perguntar primeiro e pensar depois** em um diagnóstico: a ordem das condições decide a ordem das perguntas, então as baratas vêm antes.

## Confira o que aprendeu

1. Escreva a regra "se a luz está vermelha ou há cheiro de plástico queimado, o amplificador está quente" no formato do trabalho. Quantas regras são necessárias?
2. Na fofoca, troque de lugar a primeira e a terceira regras. Quantas passadas o encadeamento para trás faz agora, e por quê?
3. Por que uma regra que dispara nunca deixa de ser aplicável? O que mudaria se uma regra pudesse retirar um fato?
4. Rode `python -m expert prove knowledge/pamonha-car.rules "fault is wet spark plugs" cases/pamonha-car/two-faults.case --trace` e desenhe os objetivos como no diagrama acima.

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Cláusulas definidas, encadeamento para frente e para trás, e representação de conhecimento.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008. Sistemas de produção, sistemas especialistas baseados em regras e as
  suas explicações, redes semânticas e frames.
- COPPIN, B. Inteligência artificial. LTC, 2010. Regras de produção e sistemas especialistas, em português.
- FORGY, C. L. Rete: a fast algorithm for the many pattern/many object pattern match problem. Artificial Intelligence, 19(1), 17-37, 1982. DOI 10.1016/0004-3702(82)90020-0. Como evitar
  conferir todas as regras de novo depois de cada mudança.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
