[English](README.md) · **Português**

# Shell de sistema especialista

Um pequeno shell de sistema especialista: regras em um arquivo de texto simples, encadeamento para frente, encadeamento para
trás que pergunta o que falta, e explicações de como se chegou a uma conclusão e de por que uma pergunta é feita. Ele vem com
três bases de conhecimento: um carro que vende pamonhas e cujo alto-falante ficou mudo, criaturas do folclore brasileiro no
quintal de alguém, e a fofoca sobre uma festa surpresa.

| | |
|---|---|
| Área | [Inteligência artificial](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.10 ou mais novo, só com a biblioteca padrão; ruff |
| Roda em | `python` |

Python foi escolhido porque o motor são alguns dicionários e uma busca recursiva, que ele expressa em pouco código.

## O que pede

Construir um programa que raciocina com o conhecimento de outra pessoa:

- um formato de texto para fatos e regras se-então, carregado em uma base de regras;
- encadeamento para frente, que dispara regras até não derivar nenhum fato novo;
- encadeamento para trás, que estabelece um objetivo e pergunta à pessoa os fatos desconhecidos;
- um registro das regras e dos fatos por trás de cada conclusão, para responder a "how" (como) e "why" (por quê);
- uma base de conhecimento de exemplo sobre um assunto neutro, com casos que a conferem.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [expert/language.py](expert/language.py) | fatos, regras, perguntas e casos, e o leitor que aponta todos os erros com a sua linha |
| [expert/inference.py](expert/inference.py) | `forward`, `Backward` e a memória que guarda o motivo de cada fato |
| [expert/explain.py](expert/explain.py) | as respostas a how, why e why not |
| [expert/check.py](expert/check.py), [expert/draw.py](expert/draw.py) | regras que nunca disparam, círculos e repetição; desenhos em Mermaid e Graphviz |
| [expert/cli.py](expert/cli.py) | a linha de comando e a conversa |
| [knowledge/](knowledge/), [cases/](cases/) | as três bases, e doze casos com o que se espera de cada um |
| [tests/](tests/), [demo.sh](demo.sh) | testes de unidade e execuções de ponta a ponta; a sessão roteirizada de `./run ... demo` |

## Como rodar

### Em um container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run artificial-intelligence/expert-system test                                          # formato, lint, testes de unidade e de ponta a ponta
./run artificial-intelligence/expert-system run consult knowledge/pamonha-car.rules       # responder perguntas sobre o carro
./run artificial-intelligence/expert-system demo                                          # todos os comandos, sem entrada
./run artificial-intelligence/expert-system shell                                         # um shell em que python -m expert roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia `python -m expert` nesta pasta e
acrescenta os próprios argumentos.

### Nativamente

Nesta pasta, com Python 3.10 ou mais novo e nada mais.

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `python3` | `python3 -m expert consult knowledge/pamonha-car.rules` |
| macOS | `python3` | `python3 -m expert consult knowledge/pamonha-car.rules` |
| Windows | Python de python.org ou `uv` | `py -m expert consult knowledge/pamonha-car.rules` |

`python3 -m unittest discover -s tests` roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e também precisa do ruff. Tudo foi
conferido no container com Python 3.14. Os testes de unidade e uma consulta também rodaram nativamente no Windows com Python 3.12; nada foi
rodado nativamente no Linux nem no macOS.

### Comandos

| Comando | O que faz |
|---|---|
| `consult BASE` | faz perguntas até achar o objetivo da base; depois responde a `how FATO`, `why not FATO` e `known`. `--case` tira as respostas de um arquivo, `--all` continua depois do primeiro valor, `--goal` procura outro atributo |
| `forward BASE CASO` | encadeia para frente a partir de um caso e mostra todas as regras que disparam; `--how FATO` explica uma conclusão |
| `prove BASE FATO [CASO]` | encadeia para trás a partir de um fato; `--trace` mostra cada passo |
| `compare BASE CASO...` | roda as duas estratégias em todos os fatos da base, para cada caso, e confere que elas concordam e que os casos dão o que esperam |
| `check BASE` | procura regras que nunca disparam, círculos, repetição e perguntas que ninguém usa |
| `draw BASE [CASO FATO]` | um desenho das regras, ou do raciocínio por trás de uma conclusão; `--format mermaid` ou `dot` |

Durante uma consulta, uma resposta é o seu número, o seu texto ou as suas primeiras letras. `unknown` quer dizer que você não sabe, `why` mostra para que
serve a resposta (e, de novo, um nível acima), e `quit` sai. `--no-color` e a variável `NO_COLOR` desligam as cores. O código de saída é 0, 1 quando
`check` acha uma regra que não pode funcionar, ou 2 para um erro em um arquivo ou em um comando.

### Exemplo

```text
$ python -m expert consult knowledge/pamonha-car.rules
The silent pamonha car
  I will try to find out: fault.
  Answer with a number, or with 'unknown', 'why' or 'quit'.

What do the dashboard lights do when the key turns?
  1. bright
  2. dim
  3. dark
answer> why
  To find out whether battery is charged, I am trying rule battery-charged:
    if dashboard is bright (what I am asking about)
    then battery is charged
answer> 1
...
Conclusion: fault is the volume knob
  fault is the volume knob: by rule volume-down, because
    amplifier is working: by rule amplifier-on, because
      battery is charged: by rule battery-charged, because
        dashboard is bright: answered
      amplifier light is green: answered
    loudspeaker is silence: answered
    volume knob is to the floor: answered

It also follows
  town is eating bread: by rule town-eats-bread

  5 questions asked, 15 rules tried; the base has 11 questions and 25 rules
```

## O formato das regras

Uma base é um arquivo de texto com uma instrução por linha. `#` começa um comentário, e maiúsculas, espaços a mais e recuo não fazem
diferença.

```text
title The silent pamonha car
goal fault
question dashboard: What do the dashboard lights do when the key turns? [bright, dim, dark]
fact car is a Kombi

rule battery-flat
  if dashboard is dark
  then battery is flat
  because A flat battery lights nothing.
```

| Instrução | Significado |
|---|---|
| `title TEXTO` | o nome que os comandos mostram |
| `goal ATRIBUTO` | o que `consult` e `compare` procuram |
| `question ATRIBUTO: TEXTO [VALOR, VALOR]` | como perguntar por um atributo, e as suas respostas; `unknown` é sempre mais uma |
| `fact ATRIBUTO is VALOR` | algo sempre conhecido |
| `rule NOME` | começa uma regra; o nome tem letras minúsculas, dígitos e hifens |
| `if FATO`, `and FATO` | as condições: todas têm de ser conhecidas |
| `then FATO`, `and FATO` | as conclusões: uma ou mais |
| `because TEXTO` | opcional: um motivo em palavras, mostrado nas explicações; um segundo `because` continua o texto |

Um fato é sempre `atributo is valor`, e os dois podem ter várias palavras. Um atributo pode ter mais de um valor ao mesmo tempo: um carro pode ter dois
defeitos. "Ou" é escrito como duas regras. A ordem das regras, e das condições em uma regra, é a ordem em que o encadeamento para trás as tenta, e
portanto a ordem das perguntas.

Um caso tem um fato por linha. As linhas que começam com `expect` dizem o que deve decorrer, e `expect fault is unknown`, que nenhum defeito deve:

```text
# Farofa looks very comfortable.
dashboard is bright
amplifier light is off
dog is on the cables
expect fault is an unplugged cable
```

Um arquivo com erros é recusado, e todos eles são mostrados com as suas linhas:

```text
$ python -m expert check tests/bases/broken.rules
expert: tests/bases/broken.rules:2: nothing in the base says anything about the goal 'happiness'
expert: tests/bases/broken.rules:6: 'sunny' is not an answer to the question about 'weather', which takes: sun, rain
expert: tests/bases/broken.rules:9: there is already a rule 'picnic' on line 5
expert: tests/bases/broken.rules:10: 'weather = rain' is not a fact; write it as 'attribute is value'
expert: tests/bases/broken.rules:13: the rule 'nap' has no 'then'
expert: tests/bases/broken.rules:15: 'but' does not start a statement; use title, goal, question, fact, rule, if, and, then or because
```

## Conceitos

O **encadeamento para frente** parte dos fatos do caso. Ele percorre as regras e dispara cada uma cujas condições são todas conhecidas, até que uma passada não dispare
nenhuma. Cada regra dispara uma vez. Ele acha tudo o que decorre, também o que ninguém perguntou.

O **encadeamento para trás** parte de um objetivo. Ele tenta cada regra que conclui o objetivo, e as condições dela viram objetivos por sua vez. Quando nenhuma regra
estabelece um fato e há uma pergunta sobre ele, o shell pergunta, uma vez. Ele só olha o que importa para o objetivo.

```mermaid
flowchart LR
    subgraph ahead["para frente"]
        direction LR
        F1([respostas]) --> F2{{regras}} --> F3[tudo o que decorre]
    end
    subgraph back["para trás"]
        direction RL
        B1[objetivo] --> B2{{regras que o concluem}} --> B3([perguntas de que elas precisam])
    end
```

| | Para frente | Para trás |
|---|---|---|
| Bom quando | os dados chegam antes, ou se querem muitas conclusões | se quer uma conclusão, e cada resposta custa alguma coisa |
| Custa | deriva fatos que ninguém pediu, e precisa de todas as respostas antes de começar | pode tentar muitos objetivos antes do certo |
| Sabe explicar | how | how, e why uma pergunta é feita |

No caso `farofa`, o encadeamento para frente parte de nove respostas e dispara 6 regras. O encadeamento para trás faz 5 perguntas e tenta 10 regras para achar o defeito, e
faz 3 e tenta 3 quando recebe o objetivo `fault is an unplugged cable`. `compare` imprime isso para todos os casos.

**Elas concordam.** Não há negação, e um fato conhecido nunca deixa de ser conhecido, então o que decorre não depende da ordem das regras. Um fato é conhecido ou não é, e não ser
conhecido não quer dizer ser falso.

**Círculos.** As regras podem depender umas das outras, como em [knowledge/gossip.rules](knowledge/gossip.rules). Um objetivo que aparece enquanto está sendo tentado falha naquele ponto. As falhas
encontradas depois de um corte assim só valem para a passada atual, e o objetivo é tentado de novo enquanto as passadas cortam círculos e tornam fatos novos conhecidos. É isso que mantém as duas
estratégias de acordo em qualquer conjunto de regras.

**Regras que nunca disparam.** `check` calcula o que poderia ser conhecido se cada pergunta tivesse todas as suas respostas ao mesmo tempo. Uma regra que precisa de algo fora disso nunca pode disparar, e
também não dispara uma que precisa de duas respostas para a mesma pergunta.

**Fatos desconhecidos.** A resposta `unknown` não torna nada conhecido. As regras que precisam dela não se aplicam, e a conclusão pode ser "I cannot tell"; `why not` diz então que respostas
faltaram.

**How e why.** Cada fato conhecido guarda a regra que o estabeleceu, e seguir as condições das regras dá a árvore do raciocínio. Em uma pergunta, os objetivos e as regras que esperam a resposta são uma
pilha: `why` mostra o topo, e perguntar de novo sobe.

A explicação completa está em [Sistemas baseados em regras](../notes/rule-based-systems.pt-BR.md), com o mesmo caso seguido pelas duas estratégias.

### O mini-Prolog

O encadeamento para trás daqui é o que um interpretador Prolog generaliza, e o [mini-Prolog](../../programming-languages/mini-prolog/README.pt-BR.md) deste repositório tem as regras de
`pamonha-car` e de `gossip` entre os seus exemplos. Os testes dele leem as bases e os casos desta pasta e conferem que os dois programas concluem o mesmo. Cada peça tem a sua correspondente:

| Aqui | No Prolog |
|---|---|
| um fato, `battery is flat` | um objetivo atômico, `battery(flat)` |
| uma regra com condições e uma conclusão | uma cláusula, `battery(flat) :- dashboard(dark).` |
| um objetivo é igual à conclusão de uma regra | um objetivo unifica com a cabeça de uma cláusula |
| regras e condições na ordem do arquivo | cláusulas e objetivos do corpo em ordem: resolução SLD, em profundidade |
| para na primeira regra que funciona | volta à última escolha em busca de mais soluções |
| um objetivo que está sendo tentado é cortado, e as passadas se repetem | nada: uma regra assim não termina, e o mini-Prolog a para num limite de passos |
| `Frame`, o raciocínio por trás de uma pergunta | a pilha de objetivos ancestrais de um rastro |
| `how`, a árvore de uma conclusão | um predicado que lê as cláusulas do programa, como `how/1` em [silent-car.pl](../../programming-languages/mini-prolog/examples/silent-car.pl) |

Como os fatos não têm variáveis, dois objetivos são o mesmo quando são iguais, e é isso que torna simples cortar círculos e lembrar falhas. Com variáveis, isso exige
tabulação.

Como pacote:

```python
from pathlib import Path

from expert.explain import how
from expert.inference import Backward
from expert.language import Fact, parse_base

base = parse_base(Path("knowledge/gossip.rules").read_text(encoding="utf-8"))
session = Backward(base, ask=lambda question, reasoning: question.values[0])
if session.prove(Fact("party", "no surprise")):
    print("\n".join(how(Fact("party", "no surprise"), session.memory)))
```

## Testes

`./run artificial-intelligence/expert-system test` roda [tests/run-tests.sh](tests/run-tests.sh), que imprime uma linha por verificação com o que ela
demonstra:

- `ruff format --check` e `ruff check`;
- [tests/test_language.py](tests/test_language.py): todas as instruções, e 23 tipos de erro, cada um com a sua linha e o seu conselho;
- [tests/test_inference.py](tests/test_inference.py): as duas estratégias resolvidas à mão; os fatos e o raciocínio esperados nos casos de exemplo; as duas estratégias em todos os fatos das três bases nos
  doze casos; círculos, respostas desconhecidas e perguntas feitas uma vez só; e 1500 bases aleatórias com círculos, em que as duas estratégias têm
  de dar exatamente os fatos do cálculo mais simples possível;
- [tests/test_explain.py](tests/test_explain.py): as linhas de how, why e why not, palavra por palavra, e a mesma explicação nas duas estratégias; os achados de `check`; os
  desenhos;
- execuções de ponta a ponta de todos os comandos, entre elas consultas com respostas roteirizadas, comparadas com [tests/expected/](tests/expected/), e a demonstração.

Uma falha imprime a diferença para o arquivo esperado, ou a saída do comando que falhou. `sh tests/run-tests.sh --record` reescreve os arquivos esperados.

## Limitações

- Os fatos não têm variáveis, números nem comparações: "a bateria tem menos de 11 volts" tem de ser uma pergunta com as respostas em palavras.
- Não há negação. Uma regra que precisa do contrário de alguma coisa tem de perguntar por ele.
- Não há graus de certeza. Um fato é conhecido ou não é.
- Uma pergunta aceita uma resposta, e uma resposta não pode ser retirada durante a consulta.
- `how` mostra uma linha de raciocínio, a primeira encontrada, mesmo quando várias regras concluem o mesmo.
- `check` não acha todas as regras que não podem disparar: duas condições podem precisar de respostas diferentes para uma mesma pergunta várias regras abaixo.
- Tudo é passado para minúsculas, inclusive nomes de pessoas.
- O encadeamento para trás é uma função recursiva: uma cadeia de 200 regras funciona, e uma de 300 passa do limite de recursão do Python. `forward` não tem esse limite.
- O conhecimento é inventado. Ele não vai consertar um carro de verdade.

## Além do enunciado

- **Uma consulta interativa**: `consult` aceita respostas por número, por texto ou pelas primeiras letras, explica por que pergunta, nível por nível, e no fim responde a perguntas sobre o
  seu raciocínio.
- **Why not**: o que impede uma conclusão de ser alcançada, até as respostas que foram outras ou que faltaram.
- **As duas direções em uma consulta**: depois de achar o defeito para trás, ela encadeia para frente a partir do que sabe e diz o remédio.
- **Círculos de regras**: cortados sem perder conclusões, e testados contra um cálculo simples em bases aleatórias.
- **Uma conferência das regras**: `python -m expert check tests/bases/suspicious.rules` acha regras que nunca disparam, regras que não acrescentam nada, círculos e perguntas sem uso.
- **Desenhos**: `python -m expert draw` imprime as regras, ou uma linha de raciocínio, para Mermaid ou Graphviz. Este é o raciocínio de `fault is an unplugged cable` no caso `farofa`:

```mermaid
flowchart LR
    f1["fault is an unplugged cable"]
    r1{{"dog-on-the-cables"}}
    f2["amplifier is without power"]
    f3(["dog is on the cables"])
    r2{{"amplifier-off"}}
    f4["battery is charged"]
    f5(["amplifier light is off"])
    r3{{"battery-charged"}}
    f6(["dashboard is bright"])
    f2 --> r1
    f3 --> r1
    r1 --> f1
    f4 --> r2
    f5 --> r2
    r2 --> f2
    f6 --> r3
    r3 --> f4
```

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008.
- COPPIN, B. Inteligência artificial. LTC, 2010.
- FORGY, C. L. Rete: a fast algorithm for the many pattern/many object pattern match problem. Artificial Intelligence, 19(1), 17-37, 1982. DOI 10.1016/0004-3702(82)90020-0.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
