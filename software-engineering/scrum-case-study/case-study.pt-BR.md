[English](case-study.md) · **Português**

# Estudo de caso: uma aplicação web feita com Scrum

Em 2019, uma equipe planejou e construiu uma aplicação web em duas sprints de Scrum. Este texto segue o projeto da visão
do produto à apresentação em dezembro, mostra os números que ele registrou e o que dá para aprender com eles. Os termos do
Scrum estão no [texto de conceitos](../notes/scrum.pt-BR.md), e os números estão em [project.toml](project.toml).

Quando os registros do projeto não dizem uma coisa, o texto avisa. O que é interpretação deste texto, e não registro do
projeto, também vem dito.

## A visão do produto

O produto se chamava **Vim**: uma aplicação web para criar eventos e confirmar, pelo QR Code de cada participante, quem
compareceu. Não é o editor de texto de mesmo nome.

| Para quem | O que a aplicação oferece |
|---|---|
| Organizadores | criar um evento, administrá-lo e saber quem compareceu |
| Participantes | inscrever-se, mostrar o QR Code na entrada e ver os eventos de que participaram |

A primeira ideia tinha quatro partes: cadastro com login, eventos, presença por link ou por QR Code, e certificados.

## Os papéis

O Scrum de 2019 tinha três papéis. Os registros não dizem quem ficou com cada um.

| Papel | O que faz no Scrum | O que se vê no projeto |
|---|---|---|
| Product Owner | ordena o backlog para o produto valer mais | um backlog com histórias e prioridades |
| Scrum Master | ajuda todos a entender e a usar o Scrum | um planejamento, uma revisão e uma retrospectiva na sprint 1 |
| Time de desenvolvimento | constrói o incremento e faz as estimativas | tarefas estimadas em conjunto, e testes feitos em tarefas de colegas |

## O backlog do produto

O backlog tinha dez histórias de usuário. Os códigos de S01 a S10 são deste texto, para poder citar cada uma. As histórias
S03 e S08 tinham prioridade alta; a prioridade das outras não está nos dados deste estudo.

| Código | História | Tem cenários BDD |
|---|---|---|
| S01 | Cadastrar uma conta | sim |
| S02 | Entrar com login | sim |
| S03 | Criar um evento | sim |
| S04 | Ver os próprios eventos | não |
| S05 | Inscrever-se em um evento | não |
| S06 | Encerrar um evento | não |
| S07 | Mudar a data e a hora de um evento | não |
| S08 | Confirmar a presença por QR Code | não |
| S09 | Ver os eventos de que participou | não |
| S10 | Acompanhar o estado desses eventos | não |

As três primeiras histórias tinham cenários BDD: exemplos de uso escritos como contexto, ação e resultado, que dizem
quando a história está pronta. O cenário abaixo mostra a forma. Ele foi inventado para este texto, com a história S08, e
não é da equipe:

```gherkin
# language: pt
Funcionalidade: confirmar a presença por QR Code

  Cenário: a participante inscrita chega ao evento
    Dado que o "1º Encontro de Donos de Samambaia" está aberto
    E que Jacira Folhagem está inscrita nele
    Quando a organização lê o QR Code de Jacira
    Então a presença de Jacira no encontro fica confirmada
```

## A mudança de tecnologia

A lista de tecnologias mudou durante o projeto:

| Parte | Primeira lista | Lista que ficou |
|---|---|---|
| Banco de dados | MongoDB | MariaDB |
| Servidor | Node.js e Express | Node.js e Express |
| Páginas | Pug | Vue.js |
| Estilo | Bootstrap | Bootstrap |

As tarefas das sprints falam em SQL e em Vue, então a troca chegou ao trabalho. Os registros não dizem o dia nem o motivo
dela.

A interpretação deste texto é que a troca mudou também o plano. Com um banco relacional, as tabelas e as chaves são
decididas cedo, e o diagrama ER virou uma tarefa da sprint 1. Com o Pug, o servidor monta a página pronta; com o Vue.js, a
tela roda no navegador e pede os dados às rotas do servidor. Uma tela passa a depender de uma rota, e essa dependência
precisa aparecer no planejamento. Ela volta adiante, na lista do que a equipe mudaria.

## O calendário

| Etapa | Quando, em 2019 | O que os registros mostram |
|---|---|---|
| Visão e sprint 0 | agosto | a visão do produto e a sprint 0 |
| Sprint 1 | setembro | modelo de dados, cadastro e login, entre outras tarefas |
| Revisão e retrospectiva da sprint 1 | começo de outubro | a revisão do produto e a retrospectiva do processo |
| Sprint 2 | novembro | eventos, perfil e presença, entre outras tarefas |
| Apresentação do produto | dezembro | a aplicação em uso, em computador e em celular |

O objetivo escrito de cada sprint e a duração exata delas não estão nos dados deste estudo.

## O planejamento das sprints

1. As histórias escolhidas eram divididas em tarefas.
2. A equipe estimava cada tarefa em minutos, com *planning poker*: todos mostram a estimativa ao mesmo tempo, e quem ficou
   longe dos outros explica a sua.
3. O tempo de teste entrava na estimativa, e não só o de desenvolvimento.
4. As tarefas iam para um quadro no GitHub, e o código de cada uma para um branch ou um fork, com revisão antes de ser
   aceito.
5. O tempo gasto era anotado em três partes: desenvolvimento, teste e retrabalho.

## A sprint 1 em números

### Estimativa contra tempo real

Cinco tarefas da sprint 1, em minutos. São exemplos, e não a sprint inteira.

| Tarefa | Estimado | Total gasto | Diferença | Total sobre estimado |
|---|---|---|---|---|
| diagrama ER | 100 | 188 | +88 | 188% |
| modelo de eventos | 90 | 280 | +190 | 311% |
| rotas de cadastro | 150 | 79 | −71 | 53% |
| rotas de login | 150 | 69 | −81 | 46% |
| tela de login | 90 | 190 | +100 | 211% |
| **Soma** | **580** | **806** | **+226** | **139%** |

As barras são o total gasto sobre o estimado, e a linha é a estimativa certa, em 100%:

```mermaid
xychart-beta
    title "Total gasto sobre o estimado, em %"
    x-axis ["diagrama ER", "modelo de eventos", "rotas de cadastro", "rotas de login", "tela de login"]
    y-axis "%" 0 --> 350
    bar [188, 311, 53, 46, 211]
    line [100, 100, 100, 100, 100]
```

- **Nenhuma ficou perto.** Três tarefas levaram perto do dobro do estimado ou mais, e duas levaram cerca de metade.
- **A soma esconde erros.** As cinco juntas passaram 226 minutos do estimado. Sem deixar as sobras de umas cobrirem as
  outras, o erro é de 530 minutos: mais que o dobro.
- **O erro depende do tipo de tarefa.** O modelo de dados e a tela foram subestimados; as rotas, que são duas tarefas
  parecidas, foram superestimadas. Um único fator de correção para tudo pioraria as rotas.
- **Cinco tarefas são poucas.** Se o gráfico da próxima seção está em horas, os 580 minutos são cerca de 20% da sprint. A
  tabela mostra o tipo de erro, e não o tamanho dele na sprint toda.

### O gráfico que ficou parado

O burndown mostra quanto trabalho falta a cada leitura. Os valores foram lidos de uma foto. O gráfico não diz a unidade;
pelo tamanho dos números, parece ser hora.

| Leitura | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Ideal | 47,5 | 36 | 24 | 12 | 0 |
| Real | 47,5 | 46,5 | 44,5 | 30 | sem registro |

A linha de baixo é a ideal, e a de cima é a real, nas quatro leituras que as duas têm:

```mermaid
xychart-beta
    title "Burndown da sprint 1: trabalho que falta"
    x-axis "leitura" ["1", "2", "3", "4"]
    y-axis "provavelmente horas" 0 --> 50
    line [47.5, 36, 24, 12]
    line [47.5, 46.5, 44.5, 30]
```

Entre a primeira e a terceira leitura, o trabalho que falta cai 3, de 47,5 para 44,5. Da terceira para a quarta, cai 14,5
de uma vez: 83% de toda a queda registrada. Na quarta leitura ainda faltam 30, e a linha ideal está em 12.

A equipe concluiu que a queda do fim não era ganho de velocidade. As tarefas estavam paradas em code review e foram
testadas todas juntas. O gráfico só desce quando uma tarefa termina, e uma tarefa que espera revisão ainda não terminou.
Então o mesmo desenho engana duas vezes: no meio da sprint parece que ninguém trabalha, e no fim parece que todos
aceleraram.

## A sprint 2

As tarefas conhecidas da sprint 2 são de eventos, perfil e presença. Do burndown dela, a foto mostra só uma parte, e os
valores são aproximados: começa em 36, e no segundo ponto há dois valores, cerca de 32 e cerca de 15. Os registros não
dizem qual deles é o ideal, e o último ponto não aparece. Com tão pouco, este texto não desenha o gráfico nem tira
conclusão dele.

Na sprint 2, a geração de certificados aparece riscada da história em que estava. Ela fazia parte da primeira ideia do
produto, e não aparece no que foi apresentado.

### A parte do autor deste repositório

O quadro da sprint 2 traz estas tarefas com o autor deste repositório. A história ao lado é a mais próxima, na
interpretação deste texto.

| Tarefa | História |
|---|---|
| Protótipo da tela de perfil | |
| Rotas e controllers de eventos | S03 |
| Consulta dos eventos de um usuário | S04 |
| Rotas de edição de evento | S07 |
| Rota que recebe um evento e um usuário e confirma a presença | S08 |
| Registro de login | |
| Testes de tarefas dos colegas | |

Os dados deste estudo não trazem a divisão das tarefas da sprint 1.

## O produto apresentado

Nos registros, cinco partes do produto aparecem sem asterisco:

- cadastro e login;
- QR Code do usuário;
- criação e gestão de eventos;
- página do evento;
- uso em computador e em celular.

Duas aparecem com um asterisco:

- confirmação da presença por QR Code;
- inscrição em eventos.

O asterisco não tem legenda, e este texto não adivinha o que ele quer dizer.

## A retrospectiva

| Funcionou | A equipe mudaria |
|---|---|
| estimar com *planning poker* | histórias e tarefas menores |
| trabalhar com branches e forks no GitHub | dependências entre as telas e o servidor visíveis no plano |
| contar o tempo de teste na estimativa | métricas com os erros de estimativa das sprints anteriores |
| acompanhar as tarefas em um quadro no GitHub | um quadro automatizado |
| | conhecimento nivelado antes da sprint |

## O que o processo ensina

Esta parte é a interpretação deste texto sobre os números acima.

1. **Em tarefas menores, o erro aparece antes.** O modelo de eventos foi estimado em 90 minutos e levou 280. Dividido em
   partes, o atraso já apareceria na primeira delas, e não no fim.
2. **O erro anterior é dado para a próxima estimativa.** Com a tabela da sprint 1 na mão, quem planeja a sprint 2 vê que o
   modelo e a tela passaram do estimado, e que as rotas levaram menos. É a métrica que a retrospectiva pede.
3. **Código escrito não é tarefa pronta.** A fila de revisão não aparece no burndown. Limitar quantas tarefas esperam, e
   revisar uma antes de começar outra, faz o gráfico descer aos poucos e dizer a verdade.
4. **Uma mudança de tecnologia muda as dependências.** Se a tela precisa da rota, a ordem das duas faz parte do plano.
5. **O asterisco precisa de legenda.** Uma definição de pronto, combinada antes da sprint, diz em que estado cada história
   está, também para quem lê anos depois.
