[English](requirements.md) · **Português**

# Requisitos

O que o [sistema de agendamento da clínica veterinária](../../veterinary-clinic/README.pt-BR.md) tem de fazer, e com que
qualidade. A lista foi lida do sistema como ele é: as páginas, o menu, os formulários e o esquema. Um link do menu que
não leva a lugar nenhum, ou um formulário que não pode ser enviado, diz algo que o sistema deveria fazer. Por isso
também está aqui, com a situação *não atendido*.

## Como ler

- **Identificador.** `FR` é um requisito funcional (*functional requirement*), algo que o sistema faz. `NFR` é um
  requisito não funcional (*non-functional requirement*), uma qualidade de como ele faz. Um identificador nunca muda e
  nunca é usado de novo.
- **Situação.** *Atendido* quando todo caso de teste do requisito passa, e *não atendido* quando um falha. As situações
  são as da [última execução gravada](results.pt-BR.md), e um script compara as duas.
- **Origem.** O arquivo do sistema em que o requisito aparece.

Os [casos de uso](use-cases.pt-BR.md) dizem quem precisa de cada requisito, os [casos de teste](test-cases.pt-BR.md) os
conferem, e a [tabela de rastreabilidade](traceability.pt-BR.md) junta os três.

## O sistema em resumo

| Quem | O que faz |
|---|---|
| Visitante | abre a página inicial, se cadastra, entra |
| Cliente | uma pessoa que tem animais, cadastrada pela página; o sistema chama este tipo de `Cliente` |
| Funcionário | um veterinário, por exemplo; vê os próprios agendamentos e os relatórios deles |
| Responsável pelo banco | põe no banco o que nenhuma página põe: funcionários, animais, agendamentos e relatórios |

| Dado | O que é guardado |
|---|---|
| usuário | CPF (que identifica a pessoa), nome, data de nascimento, celular, e-mail, senha, tipo |
| funcionário | um usuário com um registro profissional e uma função |
| animal | nome, espécie, raça, dono |
| agendamento | data e horário, duração, tipo, status, valor, animal, cliente, funcionário, descrição |
| relatório | o texto sobre um agendamento |
| endereço | o endereço de um usuário; nenhuma página o lê nem o grava |

O [README do sistema](../../veterinary-clinic/README.pt-BR.md#modelo-de-dados) desenha o esquema inteiro.

## Cadastro

### FR-01: Um visitante se cadastra como cliente

Com o nome completo, um CPF, um celular, a data de nascimento, um e-mail e uma senha digitada duas vezes, um visitante
vira cliente e vai para a página inicial.

- Situação: atendido.
- Origem: [register.php](../../veterinary-clinic/register.php).

### FR-02: Um CPF que não é válido é recusado

O cadastro aceita um CPF de onze dígitos, não todos iguais, em que os dois últimos são os dígitos verificadores dos
outros. Qualquer outro é recusado, com a mensagem "CPF inválido.".

- Situação: atendido.
- Origem: a função `validateCpf` de [register.php](../../veterinary-clinic/register.php).

### FR-03: Um CPF pode ser digitado com espaços e sinais

O que não é dígito é ignorado, e o banco guarda os onze dígitos.

- Situação: atendido.
- Origem: [register.php](../../veterinary-clinic/register.php).

### FR-04: Um CPF ou um e-mail já usado é recusado

Cada um tem a sua mensagem: "O CPF já foi cadastrado." e "Email já cadastrado.".

- Situação: atendido.
- Origem: [register.php](../../veterinary-clinic/register.php).

### FR-05: A senha tem de ser digitada igual duas vezes

Se não for, o cadastro é recusado, com a mensagem "As senhas não são iguais.".

- Situação: atendido.
- Origem: [register.php](../../veterinary-clinic/register.php).

### FR-06: Um cadastro recusado guarda o que foi digitado

O formulário volta com o nome, o CPF, o celular, a data de nascimento e o e-mail, para que só o que está errado seja
digitado de novo. As senhas estão em [NFR-07](#nfr-07-uma-senha-nunca-volta-para-a-página).

- Situação: atendido.
- Origem: [register.php](../../veterinary-clinic/register.php).

## Login

### FR-07: Um funcionário entra

Com o e-mail e a senha, o funcionário vai para a lista de agendamentos.

- Situação: atendido.
- Origem: [login.php](../../veterinary-clinic/login.php).

### FR-08: Um login com dados errados é recusado

Uma senha errada mostra "Senha errada", um e-mail desconhecido mostra "Email não encontrado", e nenhum dos dois abre uma
sessão.

- Situação: atendido.
- Origem: [login.php](../../veterinary-clinic/login.php).

### FR-09: Um cliente entra

Com o e-mail e a senha, o cliente vai para a página dos clientes.

- Situação: não atendido. A página de login aceita a senha e fica onde está, sem uma sessão.
- Origem: o ramo de `Cliente` em [login.php](../../veterinary-clinic/login.php), que está vazio, e
  [logout.php](../../veterinary-clinic/logout.php), que manda um cliente para `schedule.php`.

## Agendamentos

### FR-10: Um funcionário vê quantos agendamentos estão em aberto e fechados

Um agendamento com o status `Em Aberto` está em aberto, e com qualquer outro está fechado.

- Situação: atendido.
- Origem: [appointments.php](../../veterinary-clinic/appointments.php).

### FR-11: Um funcionário vê a lista de agendamentos

A lista tem o número, a data e o horário, o status, o dono, o animal e a espécie de cada agendamento, do mais recente
para o mais antigo.

- Situação: atendido.
- Origem: [appointments.php](../../veterinary-clinic/appointments.php).

### FR-12: A lista só tem os agendamentos do funcionário que entrou

- Situação: atendido.
- Origem: as consultas SQL de [appointments.php](../../veterinary-clinic/appointments.php).

### FR-13: O número de um agendamento abre o relatório dele

- Situação: não atendido. Os números são botões fora de um formulário, e apertar um deles não faz nada.
- Origem: os botões `btn-report` de [appointments.php](../../veterinary-clinic/appointments.php), e o código que espera
  por eles.

### FR-14: Um cliente agenda uma consulta

- Situação: não atendido. A página não existe.
- Origem: `schedule.php`, citada em [logout.php](../../veterinary-clinic/logout.php) como a página dos clientes.

### FR-15: Um agendamento guardado é visto pelo seu funcionário

Assim que está no banco, o agendamento está na lista e na contagem do funcionário que ele cita.

- Situação: atendido.
- Origem: [appointments.php](../../veterinary-clinic/appointments.php) e a tabela `appointment` de
  [database.sql](../../veterinary-clinic/database.sql).

### FR-16: Um agendamento cita um animal, um cliente e um funcionário que existem

O banco recusa qualquer outro. Um cliente não é um funcionário.

- Situação: atendido.
- Origem: as chaves estrangeiras de `appointment`, em [database.sql](../../veterinary-clinic/database.sql).

## Relatórios

### FR-17: Um funcionário lê o relatório de um agendamento

A página tem o nome, o dono, a espécie e a raça do animal, e o texto do relatório.

- Situação: atendido. Chega-se à página enviando o número, por causa do
  [FR-13](#fr-13-o-número-de-um-agendamento-abre-o-relatório-dele).
- Origem: [report.php](../../veterinary-clinic/report.php).

### FR-18: Um agendamento sem relatório abre uma página sem erros

- Situação: não atendido. A página mostra os avisos do PHP no lugar do animal e do dono.
- Origem: [report.php](../../veterinary-clinic/report.php), que lê uma linha que pode não existir.

### FR-19: Um funcionário escreve o relatório de um agendamento

Com o valor, o status e uma descrição.

- Situação: não atendido. O botão do formulário não envia nada, e a página citada pelo formulário não existe.
- Origem: o formulário de [report.php](../../veterinary-clinic/report.php).

### FR-20: O menu leva aos relatórios e ao perfil

- Situação: não atendido. Nenhuma das duas páginas existe.
- Origem: os itens "Relatórios" e "Perfil" do menu, em [appointments.php](../../veterinary-clinic/appointments.php) e
  [report.php](../../veterinary-clinic/report.php).

### FR-21: Um agendamento tem no máximo um relatório

- Situação: não atendido. A tabela não tem chave primária e aceita uma segunda linha.
- Origem: a página do relatório, que mostra um texto, e a tabela `report` de
  [database.sql](../../veterinary-clinic/database.sql).

## Acesso e saída

### FR-22: "Sair" encerra a sessão

- Situação: não atendido. O item do menu abre a página inicial, e a sessão continua.
- Origem: o item "Sair" do menu, em [appointments.php](../../veterinary-clinic/appointments.php).

### FR-23: O endereço de saída encerra a sessão

`logout.php?logout` encerra a sessão e vai para a página de login.

- Situação: atendido.
- Origem: [logout.php](../../veterinary-clinic/logout.php).

### FR-24: As páginas dos funcionários pedem um login

Sem uma sessão, a lista e o relatório levam à página de login.

- Situação: atendido.
- Origem: [appointments.php](../../veterinary-clinic/appointments.php) e
  [report.php](../../veterinary-clinic/report.php).

## Segurança

### NFR-01: O banco não guarda as senhas

Ele guarda o resultado de um hash lento com sal, feito por `password_hash`.

- Situação: atendido.
- Origem: [register.php](../../veterinary-clinic/register.php).

### NFR-02: O que se digita nunca muda uma consulta SQL

Uma aspa ou um pedaço de SQL em um campo é só texto.

- Situação: atendido.
- Origem: as consultas preparadas de todas as páginas.

### NFR-03: O que está guardado é mostrado como texto

Uma marca de HTML em um nome ou em um relatório é mostrada como foi digitada, e nunca é uma parte da página.

- Situação: não atendido. As páginas escrevem os valores como vêm do banco, e assim um nome pode levar um script à
  página de um funcionário.
- Origem: [appointments.php](../../veterinary-clinic/appointments.php) e
  [report.php](../../veterinary-clinic/report.php).

### NFR-04: Só funcionários abrem as páginas dos funcionários

- Situação: não atendido. As páginas pedem uma sessão e não um funcionário, e um cadastro abre uma sessão.
- Origem: o tipo do usuário, em [login.php](../../veterinary-clinic/login.php) e na tabela `user`.

### NFR-05: Um funcionário só lê os relatórios dos próprios agendamentos

- Situação: não atendido. Qualquer número enviado abre o seu relatório.
- Origem: [FR-12](#fr-12-a-lista-só-tem-os-agendamentos-do-funcionário-que-entrou), que a lista segue e
  [report.php](../../veterinary-clinic/report.php) não segue.

### NFR-06: O login troca o identificador da sessão

Um identificador que alguém conhecia antes do login não serve para nada depois dele.

- Situação: não atendido. O cookie é o mesmo.
- Origem: [login.php](../../veterinary-clinic/login.php).

### NFR-07: Uma senha nunca volta para a página

- Situação: não atendido. Um cadastro recusado volta com a primeira senha nos dois campos, e no HTML.
- Origem: [register.php](../../veterinary-clinic/register.php).

## Uso por todos

### NFR-08: As páginas declaram o idioma do seu texto

Um leitor de tela escolhe a voz por ele. As páginas estão em português do Brasil, `pt-BR`.

- Situação: não atendido. Elas declaram `br`, que é o código do bretão.
- Origem: o elemento `html` de todas as páginas.

### NFR-09: Toda imagem de uma página carrega

- Situação: não atendido. O logotipo não está na pasta do sistema.
- Origem: `cat_logo.png`, citado pelas páginas.

### NFR-10: Todo campo está ligado ao seu rótulo

Apertar o rótulo leva ao campo, e um leitor de tela diz o nome do campo.

- Situação: não atendido. Os rótulos citam identificadores que os campos não têm.
- Origem: os formulários de [login.php](../../veterinary-clinic/login.php) e
  [register.php](../../veterinary-clinic/register.php).
