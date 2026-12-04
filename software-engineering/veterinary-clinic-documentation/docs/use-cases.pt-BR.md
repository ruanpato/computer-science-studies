[English](use-cases.md) · **Português**

# Casos de uso

O que cada pessoa quer do [sistema de agendamento](../../veterinary-clinic/README.pt-BR.md), e os passos que a levam até
lá. Cada caso de uso cita os [requisitos](requirements.pt-BR.md) de que precisa. Um passo que o sistema não faz hoje
está marcado com *(não atendido)* e com o requisito que diz isso.

```mermaid
flowchart LR
    visitor(["Visitante"])
    client(["Cliente"])
    employee(["Funcionário"])
    keeper(["Responsável pelo banco"])

    subgraph system["Sistema de agendamento da clínica veterinária"]
        uc1("UC-01 Cadastrar-se")
        uc2("UC-02 Entrar")
        uc3("UC-03 Ver os agendamentos")
        uc4("UC-04 Agendar uma consulta")
        uc5("UC-05 Ler um relatório")
        uc6("UC-06 Sair")
        uc7("UC-07 Escrever um relatório")
    end

    visitor --- uc1
    visitor --- uc2
    client -. "não atendido" .- uc4
    client --- uc6
    keeper --- uc4
    employee --- uc3
    employee --- uc5
    employee --- uc6
    employee -. "não atendido" .- uc7
    keeper --- uc7
    uc5 -. "começa em" .-> uc3
```

Um cliente e um funcionário são visitantes até entrarem. Uma linha pontilhada sem seta é um objetivo que a pessoa não
alcança hoje pelas páginas. O responsável pelo banco o alcança com SQL.

## Acesso

### UC-01: Cadastrar-se

- Requisitos: FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, NFR-01, NFR-02, NFR-07, NFR-08, NFR-09, NFR-10.
- Ator: visitante.
- Antes: o visitante não tem um usuário com este CPF nem com este e-mail.
- Depois: há um cliente novo, com a sessão aberta.

Fluxo principal:

1. O visitante abre a página inicial e segue "Registrar-se".
2. O sistema mostra o formulário.
3. O visitante preenche o nome, o CPF, o celular, a data de nascimento, o e-mail e a senha, duas vezes.
4. O sistema confere o CPF, as senhas, e que ninguém tem este CPF nem este e-mail.
5. O sistema guarda o cliente, com o hash da senha, e abre uma sessão.
6. O sistema mostra a página inicial.

Fluxos alternativos, todos a partir do passo 4. O sistema não guarda nada, mostra o formulário com o que foi digitado e
uma mensagem em cada campo errado, e o visitante continua do passo 3:

- 4a. O CPF não é válido: "CPF inválido.".
- 4b. O CPF já é usado: "O CPF já foi cadastrado.".
- 4c. O e-mail já é usado: "Email já cadastrado.".
- 4d. As senhas são diferentes: "As senhas não são iguais.".

### UC-02: Entrar

- Requisitos: FR-07, FR-08, FR-09, NFR-02, NFR-06, NFR-08, NFR-09, NFR-10.
- Ator: visitante, que é cliente ou funcionário.
- Antes: a pessoa tem um usuário.
- Depois: a pessoa tem uma sessão, e está na página do seu papel.

Fluxo principal:

1. O visitante abre a página de login e preenche o e-mail e a senha.
2. O sistema acha o usuário pelo e-mail e compara a senha com o hash.
3. O sistema abre uma sessão, com um identificador novo *(não atendido, NFR-06)*.
4. O sistema mostra os agendamentos a um funcionário.

Fluxos alternativos:

- 2a. Ninguém tem este e-mail: o sistema mostra o formulário com "Email não encontrado".
- 2b. A senha está errada: o sistema mostra o formulário com "Senha errada".
- 4a. A pessoa é um cliente: o sistema mostra a página dos clientes *(não atendido, FR-09)*.

### UC-06: Sair

- Requisitos: FR-22, FR-23, FR-24.
- Ator: cliente ou funcionário.
- Antes: a pessoa tem uma sessão.
- Depois: a sessão não existe, e as páginas dos funcionários pedem um login.

Fluxo principal:

1. A pessoa aperta "Sair" no menu *(não atendido, FR-22)*.
2. O sistema encerra a sessão e mostra a página de login.

Fluxo alternativo:

- 1a. A pessoa abre `logout.php?logout`: o caso de uso continua do passo 2.

## Agendamentos

### UC-03: Ver os agendamentos

- Requisitos: FR-10, FR-11, FR-12, FR-20, FR-24, NFR-03, NFR-04.
- Ator: funcionário.
- Antes: o funcionário entrou.
- Depois: nada muda no sistema.

Fluxo principal:

1. O funcionário abre os agendamentos.
2. O sistema conta os que estão em aberto e os fechados deste funcionário.
3. O sistema mostra as contagens e a lista, do mais recente para o mais antigo.

Fluxos alternativos:

- 1a. Não há sessão: o sistema mostra a página de login.
- 1b. A sessão é de um cliente: o sistema não mostra a página *(não atendido, NFR-04)*.
- 3a. O funcionário segue "Relatórios" ou "Perfil" no menu: o sistema mostra essa página *(não atendido, FR-20)*.

### UC-04: Agendar uma consulta

- Requisitos: FR-14, FR-15, FR-16.
- Ator: cliente; hoje, o responsável pelo banco.
- Antes: o cliente, o animal e o funcionário estão no banco.
- Depois: há um agendamento em aberto, e o funcionário o vê.

Fluxo principal, como deveria ser:

1. O cliente abre a página dos clientes *(não atendido, FR-14)*.
2. O cliente escolhe o animal, o funcionário, a data e o horário.
3. O sistema guarda o agendamento, com o status `Em Aberto`.
4. O funcionário o vê na lista e na contagem (UC-03).

Fluxo principal de hoje:

1. O responsável pelo banco acrescenta uma linha a `appointment`.
2. O banco confere que o animal, o cliente e o funcionário existem.
3. O funcionário o vê na lista e na contagem (UC-03).

Fluxo alternativo:

- 2a. Um dos três não existe: o banco recusa a linha, e nada muda.

O agendamento, como funciona hoje:

```mermaid
sequenceDiagram
    actor C as Cliente
    actor K as Responsável pelo banco
    participant D as Banco
    participant A as appointments.php
    actor E as Funcionário
    C->>K: pede um horário, fora do sistema
    K->>D: INSERT INTO appointment
    alt o animal, o cliente e o funcionário existem
        D-->>K: guardado, com o próximo número
    else um deles não existe
        D-->>K: recusado por uma chave estrangeira
        K->>C: pergunta de novo
    end
    E->>A: GET, com o cookie da sessão
    A->>D: quantos estão em aberto, e quantos fechados?
    D-->>A: há um a mais em aberto
    A->>D: a lista deste funcionário, do mais recente para o mais antigo
    D-->>A: as linhas
    A-->>E: as contagens e a lista, com o agendamento novo
```

## Relatórios

### UC-05: Ler um relatório

- Requisitos: FR-13, FR-17, FR-18, FR-21, FR-24, NFR-03, NFR-04, NFR-05.
- Ator: funcionário.
- Antes: o funcionário entrou e vê a lista (UC-03).
- Depois: nada muda no sistema.

Fluxo principal:

1. O funcionário aperta o número de um agendamento *(não atendido, FR-13)*.
2. O sistema guarda o número na sessão e leva à página do relatório.
3. O sistema mostra o animal, o dono, a espécie, a raça e o texto do relatório.

Fluxos alternativos:

- 2a. O agendamento é de outro funcionário: o sistema não o abre *(não atendido, NFR-05)*.
- 3a. O agendamento ainda não tem relatório: o sistema mostra o agendamento, e nenhum texto *(não atendido, FR-18)*.

```mermaid
sequenceDiagram
    actor E as Funcionário
    participant A as appointments.php
    participant S as Sessão
    participant R as report.php
    participant D as Banco
    Note over E,A: o botão do número não envia nada (FR-13),<br/>e por isso os casos de teste o enviam
    E->>A: POST btn-report=13
    A->>S: register_selected = 13
    A-->>E: 302, vá para report.php
    E->>R: GET
    R->>S: há um usuário, e um número?
    S-->>R: 2 e 13
    R->>D: o relatório, o agendamento, o animal e o dono do 13
    Note over R,D: a consulta não pergunta<br/>de quem é o agendamento (NFR-05)
    alt há um relatório
        D-->>R: Pipoca, Clotilde, hamster, sírio, o texto
        R-->>E: 200, o relatório
    else não há
        D-->>R: nenhuma linha
        R-->>E: 200, os avisos do PHP (FR-18)
    end
```

### UC-07: Escrever um relatório

- Requisitos: FR-19, FR-21.
- Ator: funcionário.
- Antes: o funcionário lê a página de um agendamento (UC-05).
- Depois: o agendamento tem um relatório, um valor e o novo status.

Fluxo principal:

1. O funcionário preenche o valor, o status e a descrição.
2. O funcionário aperta "Enviar" *(não atendido, FR-19)*.
3. O sistema guarda o relatório e o mostra.

Fluxo alternativo:

- 2a. O agendamento já tem um relatório: o sistema não faz um segundo *(não atendido, FR-21)*.

Hoje o responsável pelo banco põe o relatório lá, com um `INSERT`.
