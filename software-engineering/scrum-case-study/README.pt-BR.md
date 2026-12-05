[English](README.md) · **Português**

# Estudo de caso de um projeto com Scrum

A história de uma aplicação web que uma equipe construiu em 2019 com Scrum: visão, papéis, backlog, sprints, revisão e
retrospectiva. Ela mostra, com números do projeto, como uma estimativa erra e por que um gráfico de burndown pode ficar
parado e cair de uma vez.

| | |
|---|---|
| Área | [Engenharia de software e gestão de projetos](../README.pt-BR.md) |
| Linguagem e ferramentas | Markdown e Mermaid; Python, só com a biblioteca padrão, para conferir os números |
| Roda em | `python` |

**O texto está em [case-study.pt-BR.md](case-study.pt-BR.md).**

## O que pede

Contar como um projeto em equipe seguiu o Scrum, com a linguagem neutra de um relato:

- a visão do produto, os papéis e o backlog;
- o planejamento das sprints, o que cada uma trouxe, a revisão e a retrospectiva;
- a parte do autor deste repositório;
- um resumo dos conceitos de Scrum que o projeto usa.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run software-engineering/scrum-case-study test     # confere os textos contra os dados
./run software-engineering/scrum-case-study run      # mostra as contas das estimativas e do burndown
./run software-engineering/scrum-case-study shell    # abre um terminal na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Dentro de `software-engineering/scrum-case-study`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | Python 3.11 ou mais novo | `python3 figures.py` e `python3 -m unittest discover tests` |
| macOS | Python 3.11 ou mais novo | `python3 figures.py` e `python3 -m unittest discover tests` |
| Windows | Python 3.11 ou mais novo | `py figures.py` e `py -m unittest discover tests` |

O `test` no container também confere o formato do código com o ruff.

### Exemplo

```text
$ ./run software-engineering/scrum-case-study run
Five tasks of sprint 1, in minutes

task                 estimated  total  error  ratio
ER diagram                 100    188    +88   1.88
event model                 90    280   +190   3.11
registration routes        150     79    -71   0.53
login routes               150     69    -81   0.46
login screen                90    190   +100   2.11
sum                        580    806   +226   1.39

Error when tasks make up for one another: 226. When they do not: 530.

Burndown of sprint 1 (unit not written on the chart, probably hours)

reading   ideal  actual  fall
1          47.5    47.5
2            36    46.5     1
3            24    44.5     2
4            12      30  14.5
5             0  not recorded

The last fall is 83% of all the work burned in the readings.
```

## Conceitos

- **Scrum.** O trabalho anda em ciclos curtos, as sprints. Cada uma começa com um planejamento e termina com uma revisão do
  produto e uma retrospectiva do processo.
- **Estimativa.** O total gasto sobre o estimado diz quanto a estimativa errou. Na soma, uma tarefa que levou menos cobre
  outra que levou mais, e por isso o erro se olha tarefa a tarefa.
- **Burndown.** O gráfico do trabalho que falta. Ele só desce quando uma tarefa termina, então não vê a fila de tarefas que
  esperam revisão.

A explicação completa está em [Scrum, estimativas e burndown](../notes/scrum.pt-BR.md).

## Testes

Os testes, em `tests/`, leem [project.toml](project.toml) e conferem nas duas línguas:

- as somas, as diferenças e as razões das estimativas, na tabela, no texto e no gráfico;
- as leituras do burndown, na tabela, no texto e no gráfico;
- os códigos, os títulos e as prioridades das histórias, e se todo código citado existe;
- o exemplo do texto de conceitos, com a sua fila de revisão;
- se a versão em inglês e a em português têm as mesmas seções, com os mesmos números em cada uma;
- a saída de `run` que este README mostra.

Uma falha diz a língua e o trecho que faltou.

```sh
./run software-engineering/scrum-case-study test
```

## Limitações

- O código da aplicação não está neste repositório.
- As estimativas são de cinco tarefas da sprint 1, e não da sprint inteira.
- As leituras do burndown vêm de fotos. O da sprint 1 não diz a unidade, e o da sprint 2 aparece em parte, com valores
  aproximados.
- Não se sabe quem ficou com cada papel, o objetivo e a duração exata de cada sprint, o motivo da troca de tecnologia, a
  prioridade de oito das dez histórias, nem o que quer dizer o asterisco em duas partes do produto apresentado.
- Os testes conferem os textos contra os dados, e não os dados contra o projeto.

## Além do enunciado

- Os gráficos do burndown e das estimativas, desenhados com os números do projeto: veja
  [a sprint 1 em números](case-study.pt-BR.md#a-sprint-1-em-números).
- A conferência dos números dos textos: `./run software-engineering/scrum-case-study test`.
- A fila de revisão como a fila de um banco, com a lei de Little: veja
  [o texto de conceitos](../notes/scrum.pt-BR.md#a-fila-que-o-burndown-não-vê).

## Créditos

Projeto em equipe, em ordem alfabética:

- Guilherme Ferreira Sabino da Silva
- Henrique Alberto de Andrade
- Othon Paiva Arêas Costa
- Ruan Pato

## Referências

- SCHWABER, K.; SUTHERLAND, J. The Scrum Guide. Novembro de 2017 e novembro de 2020.
- COHN, M. Desenvolvimento de software com Scrum: aplicando métodos ágeis com sucesso. Bookman, 2011.

Veja as [referências de engenharia de software](../../docs/references/software-engineering.md).
