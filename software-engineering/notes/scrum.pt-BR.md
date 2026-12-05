[English](scrum.md) · **Português**

# Scrum, estimativas e burndown

O Scrum organiza o trabalho de uma equipe em ciclos curtos, para que ela veja cedo o que deu errado e mude o plano. Este
texto explica as suas peças, duas práticas que costumam vir junto, as estimativas em grupo e o gráfico de burndown, e o que
esse gráfico não mostra.

**Antes de ler:** nada além de aritmética. A última parte usa a lei de Little, que o texto sobre
[filas](../../probability-and-statistics/notes/queueing.pt-BR.md) explica com calma.
**Neste repositório:** o [estudo de caso de um projeto com Scrum](../scrum-case-study/README.pt-BR.md), de onde vêm os
números das estimativas.

## Qual Scrum

O Scrum é definido por um documento curto, o Guia do Scrum, que tem edições. Este texto segue a de **novembro de 2020**, que
é a atual no site oficial em dezembro de 2026. O projeto do estudo de caso é de 2019, quando valia a de **novembro de 2017**,
e por isso o relato dele usa os nomes daquela edição.

| Assunto | Guia de 2017 | Guia de 2020 |
|---|---|---|
| Quem constrói | time de desenvolvimento, uma equipe dentro da equipe | desenvolvedores, dentro de um time só |
| Product Owner, Scrum Master e quem constrói | papéis | responsabilidades |
| O time é | auto-organizado: escolhe quem faz e como faz | autogerenciado: escolhe também em que trabalhar |
| Meta do produto | não há | o compromisso do backlog do produto |
| Meta da sprint e definição de pronto | existem, sem um lugar próprio | os compromissos do backlog da sprint e do incremento |
| O planejamento responde | o quê e como | por quê, o quê e como |

Histórias de usuário, *planning poker*, quadro de tarefas, code review e "sprint 0" não estão em nenhuma das duas edições.
São práticas que as equipes juntam ao Scrum. O burndown é citado nas duas como uma das formas de prever o progresso, sem ser
obrigatório.

## As peças do Scrum

### Como funciona

O Scrum parte de uma ideia: num trabalho complexo, só o que já aconteceu serve de base para decidir. Então o time mostra o
trabalho, olha para ele de tempos em tempos e muda o que for preciso. São os três pilares: transparência, inspeção e
adaptação.

```mermaid
flowchart LR
    PB[Backlog do produto] --> SP[Planejamento]
    SP --> SB[Backlog da sprint]
    SB --> W[Trabalho, com a reunião diária]
    W --> I[Incremento pronto]
    I --> R[Revisão: o produto]
    R --> RT[Retrospectiva: o processo]
    R -->|novas ideias e nova ordem| PB
    RT -->|melhorias| SP
```

- **Três responsabilidades.** O **Product Owner** responde pelo valor do produto e pela ordem do backlog. O **Scrum Master**
  cuida de que o Scrum seja entendido e funcione. Os **desenvolvedores** constroem o incremento e fazem as estimativas.
- **Cinco eventos.** A **sprint** dura um mês ou menos e contém os outros. O **planejamento** escolhe a meta, os itens e o
  plano. A **reunião diária**, de 15 minutos, ajusta o plano do dia. A **revisão** olha o produto com quem se interessa por
  ele. A **retrospectiva** olha o modo de trabalhar.
- **Três artefatos, cada um com um compromisso.** O **backlog do produto** tem a meta do produto; o **backlog da sprint**, a
  meta da sprint; o **incremento**, a definição de pronto.

A revisão e a retrospectiva se confundem com facilidade. A primeira pergunta "o que falta neste produto?", e a segunda, "o
que mudamos no nosso jeito de trabalhar?".

### A definição de pronto

É uma lista combinada do que todo item precisa cumprir, por exemplo: código revisado, testes passando, tela conferida no
celular. O que não cumpre a lista inteira não faz parte do incremento e volta ao backlog. Sem ela, "está quase" vira um
estado da tarefa, e cada pessoa entende uma coisa.

### Histórias e cenários

Uma história de usuário diz, em uma frase, o que alguém quer fazer com o produto. Os cenários no estilo BDD dizem quando ela
está pronta, com exemplos de três partes: o contexto (**dado**), a ação (**quando**) e o resultado (**então**). O
[backlog do estudo de caso](../scrum-case-study/case-study.pt-BR.md#o-backlog-do-produto) tem um exemplo escrito.

## Estimar em grupo

### Como funciona

No *planning poker*, cada pessoa que vai construir tem cartas com valores.

1. Alguém lê a tarefa, e o grupo tira as dúvidas.
2. Cada um escolhe uma carta sem mostrar.
3. Todos mostram ao mesmo tempo, para ninguém copiar o primeiro número dito.
4. Quem deu o menor e o maior valor explica o porquê.
5. O grupo repete até os valores ficarem próximos.

O que mais ajuda é o passo 4. Uma carta muito alta costuma vir de alguém que viu um problema que os outros não viram.

### Medir o erro

Para a tarefa $i$, com estimativa $e_i$ e tempo gasto $t_i$, há duas contas. O erro com sinal deixa uma tarefa compensar a
outra, e o erro absoluto não deixa:

```math
E = \sum_i (t_i - e_i), \qquad A = \sum_i \lvert t_i - e_i \rvert .
```

### Exemplo resolvido

As cinco tarefas do estudo de caso, em minutos:

| Tarefa | $e_i$ | $t_i$ | $t_i - e_i$ | $t_i / e_i$ |
|---|---|---|---|---|
| diagrama ER | 100 | 188 | +88 | 1,88 |
| modelo de eventos | 90 | 280 | +190 | 3,11 |
| rotas de cadastro | 150 | 79 | −71 | 0,53 |
| rotas de login | 150 | 69 | −81 | 0,46 |
| tela de login | 90 | 190 | +100 | 2,11 |
| **Soma** | **580** | **806** | **+226** | **1,39** |

O erro com sinal é $E = 226$, e o absoluto é $A = 530$. Multiplicar toda estimativa nova por 1,39 acertaria uma soma como
esta, e daria às rotas 208,5 minutos em vez de 150, quando elas levaram 79 e 69. Um fator por tipo de tarefa erra menos, e
precisa de mais de cinco tarefas para merecer confiança.

## O burndown

### Como funciona

O gráfico mostra o trabalho que falta no eixo vertical e o tempo no horizontal. A linha ideal desce reta até zero. A real
desce quando uma tarefa fica **pronta**, pela definição de pronto. Acima da ideal, falta mais do que o plano previa.

### A fila que o burndown não vê

Uma tarefa com o código escrito, à espera de revisão, ainda conta inteira. O exemplo abaixo é inventado: seis tarefas de 4
horas, e uma tem o código terminado no fim de cada dia. Na primeira equipe, a revisão é feita no mesmo dia. Na segunda, as
seis são revisadas juntas no fim do dia 6.

| Fim do dia | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Falta, com revisão todo dia | 24 | 20 | 16 | 12 | 8 | 4 | 0 |
| Falta, com revisão no fim | 24 | 24 | 24 | 24 | 24 | 24 | 0 |
| Esperam revisão, na segunda equipe | 0 | 1 | 2 | 3 | 4 | 5 | 0 |

```mermaid
xychart-beta
    title "O mesmo trabalho, com a revisão em dois ritmos"
    x-axis "fim do dia" ["0", "1", "2", "3", "4", "5", "6"]
    y-axis "horas que faltam" 0 --> 24
    line [24, 20, 16, 12, 8, 4, 0]
    line [24, 24, 24, 24, 24, 24, 0]
```

As duas equipes escreveram o mesmo código no mesmo ritmo. A linha da segunda fica parada cinco dias e cai de uma vez, e a
queda não é velocidade: é a fila esvaziando. O estudo de caso tem o mesmo desenho, com
[números de um projeto](../scrum-case-study/case-study.pt-BR.md#o-gráfico-que-ficou-parado).

As tarefas que esperam revisão são uma fila como a de um banco, e a lei de Little vale para ela: o tamanho médio da fila é o
ritmo de chegada vezes a espera média, $L = \lambda W$. Aqui chega $\lambda = 1$ tarefa por dia. As esperas são de 5, 4, 3, 2,
1 e 0 dias, com média $W = 15 / 6 = 2{,}5$ dias. Na média dos seis dias, a fila tem $L = 2{,}5$ tarefas.

Daí vem o conselho de limitar o trabalho em andamento. Com o ritmo fixo, uma fila menor é uma espera menor, e um defeito
achado na revisão chega a quem ainda se lembra do código.

### No código

[figures.py](../scrum-case-study/figures.py) faz as contas das estimativas e do burndown a partir dos dados do projeto, e os
testes dele conferem os números deste texto.

## Erros comuns

- **Contar como pronta a tarefa que só falta revisar.** O burndown desce bonito, e o trabalho reaparece no fim.
- **Ler o burndown sem olhar o quadro.** Uma linha parada pode ser uma equipe travada ou uma fila de revisão. O número de
  tarefas em cada coluna separa os dois casos.
- **Olhar só a soma das estimativas.** Ela pode estar certa com todas as tarefas erradas.
- **Usar a estimativa para cobrar pessoas.** As cartas passam a ser promessas, crescem, e deixam de informar.
- **Fazer a revisão virar só uma apresentação.** O que ela tem de útil é a mudança no backlog.

## Confira o que aprendeu

1. O que a revisão olha, e o que a retrospectiva olha?
2. Qual dos dois guias tem a meta do produto, e qual valia em 2019?
3. No exemplo das seis tarefas, a revisão passa a ser feita no fim dos dias 3 e 6. Desenhe o burndown e calcule a espera
   média. (Ela cai de 2,5 dias para 1.)
4. Com `./run software-engineering/scrum-case-study run`, ache a tarefa com o maior erro absoluto e a com a maior razão. São
   a mesma?

## Referências

- SCHWABER, K.; SUTHERLAND, J. The Scrum Guide. Novembro de 2020. A definição do Scrum. O site oficial guarda também a edição
  de novembro de 2017 e uma página com o que mudou entre as duas.
- COHN, M. Desenvolvimento de software com Scrum: aplicando métodos ágeis com sucesso. Bookman, 2011. Como uma equipe passa a
  usar Scrum.
- COHN, M. Agile Estimating and Planning. Prentice Hall, 2006. Estimativas em grupo e planejamento.
- LITTLE, J. D. C. A proof for the queuing formula: $L = \lambda W$. Operations Research, 9(3), 383–387, 1961. A lei usada na
  fila de revisão.

Os registros conferidos estão nas [referências de engenharia de software](../../docs/references/software-engineering.md), e o
do artigo de Little, nas [de sistemas operacionais](../../docs/references/operating-systems.md).
