[English](requirements-data-model-and-tests.md) · **Português**

# Requisitos, modelo de dados e testes de um sistema web

Um sistema web pequeno passa pelos mesmos passos de um grande: alguém diz o que ele deve fazer, esses
requisitos viram um modelo dos dados e um conjunto de páginas, e os testes mostram quais requisitos as
páginas atendem. Este texto segue os passos pelo sistema de agendamento de uma clínica veterinária, e
pelas ideias que as páginas usam no caminho: sessões, hashes de senha, consultas com valores vinculados e
um dígito verificador.

**Antes de ler:** o que são uma tabela, uma chave primária e uma chave estrangeira, como em
[DDL, triggers e PL/pgSQL](../../databases/notes/ddl-triggers-and-plpgsql.pt-BR.md), e como um formulário
envia os seus campos, como em [HTML, CSS e formulários](../../web-development/notes/html-css-and-forms.pt-BR.md).
**Neste repositório:** [veterinary-clinic](../veterinary-clinic/README.pt-BR.md), e
[veterinary-clinic-documentation](../veterinary-clinic-documentation/README.pt-BR.md), com a lista inteira dos
requisitos e dos casos de uso dele.

## Requisitos e casos de uso

Um **requisito** diz o que um sistema deve fazer ou quão bem. Um requisito *funcional* nomeia um
comportamento ("um cliente se cadastra com nome, CPF e senha"); um *não funcional* nomeia uma qualidade
que atravessa os comportamentos ("senhas nunca são guardadas às claras", "uma página responde em menos de
um segundo"). Um **caso de uso** agrupa os requisitos funcionais em torno de um objetivo de um **ator**,
um papel que alguém ou algo desempenha de fora do sistema.

### Como funciona

1. Liste os atores: quem usa o sistema, e com quais outros sistemas ele conversa.
2. Para cada ator, liste os seus objetivos. Cada objetivo é um caso de uso, nomeado por um verbo e um
   objeto.
3. Para cada caso de uso, escreva o fluxo principal, passo a passo, e os fluxos alternativos: erros e
   escolhas.
4. Escreva os requisitos não funcionais à parte, e ligue cada um aos casos de uso que ele restringe.
5. Dê um identificador a cada caso de uso, para que páginas, tabelas e testes possam apontar para ele.

Como escrever um requisito a que um teste consegue responder, e como manter as ligações entre eles, está em
[Requisitos testáveis, rastreabilidade e casos de teste](testable-requirements-and-traceability.pt-BR.md).

### Exemplo resolvido

A clínica tem dois atores, o cliente e o funcionário. Os seus objetivos dão seis casos de uso:

```mermaid
flowchart LR
    client([Cliente]) --- UC1[UC1 Cadastrar-se]
    client --- UC2[UC2 Entrar]
    employee([Funcionário]) --- UC2
    employee --- UC3[UC3 Ver os agendamentos]
    employee --- UC4[UC4 Agendar uma consulta]
    employee --- UC5[UC5 Ler um relatório]
    client --- UC6[UC6 Sair]
    employee --- UC6
```

O fluxo principal do UC1, *Cadastrar-se*:

1. O cliente abre a página de cadastro e digita nome, CPF, telefone, data de nascimento, e-mail e a senha
   duas vezes.
2. O sistema confere os dígitos do CPF, que as duas senhas são iguais e que nenhum usuário tem o CPF ou o
   e-mail.
3. O sistema guarda o cliente, abre uma sessão para ele e mostra a página inicial.

Os fluxos alternativos começam no passo 2: um CPF inválido, duas senhas diferentes, ou um CPF ou e-mail já
usado mostram o formulário de novo, com uma mensagem junto ao campo. Um requisito não funcional ligado a
ele: a senha guardada não pode revelar a digitada.

### No código

Cada caso de uso corresponde a uma página: UC1 ao `register.php`, UC2 ao `login.php`, UC3 ao
`appointments.php`, UC5 ao `report.php`, UC6 ao `logout.php`. O UC4 não tem página, o que o README do
trabalho lista como limitação; os testes agendam uma consulta com um `INSERT`.

## De um modelo conceitual às tabelas

Um **modelo conceitual** nomeia as coisas que o sistema guarda (entidades), o que se sabe de cada uma
(atributos) e como elas se relacionam (relacionamentos), com a **cardinalidade** de cada relacionamento:
quantos de um lado podem estar ligados a um do outro. O **esquema relacional** transforma esse modelo em
tabelas.

### Como funciona

1. Cada entidade vira uma tabela; um atributo que a identifica vira a chave primária.
2. Um relacionamento um-para-muitos vira uma chave estrangeira do lado "muitos": cada animal guarda o CPF do
   seu dono.
3. Um relacionamento um-para-um vira uma chave estrangeira que também é única, muitas vezes a chave
   primária: um funcionário tem como chave o CPF de um usuário.
4. Um relacionamento muitos-para-muitos, ou um que junta três entidades, vira uma tabela própria, cujas
   linhas guardam as chaves estrangeiras e os atributos do relacionamento.
5. Confira que cada coluna que não é chave depende da chave inteira e de nada mais (terceira forma normal).

### Exemplo resolvido

Um agendamento liga um animal, um cliente e um funcionário, e tem data, duração, status e valor. Ele vira
a tabela `appointment`, com três chaves estrangeiras:

```mermaid
erDiagram
    user ||--o{ animal : "é dono de"
    user ||--o| employee : "também é"
    animal ||--o{ appointment : "é visto em"
    user ||--o{ appointment : "leva"
    employee ||--o{ appointment : atende
    appointment ||--o{ report : "é descrito por"
```

O passo 5 encontra uma redundância. O dono de um agendamento decorre do seu animal: a dependência
funcional

```math
\texttt{fk\_animal\_id} \rightarrow \texttt{fk\_owner\_cpf}
```

vale por meio de `animal`, então `appointment.fk_user_cpf` repete o que o animal já diz, e nada mantém os
dois iguais. As páginas leem os dois: a lista do `appointments.php` pega o nome de
`appointment.fk_user_cpf`, e o `report.php` do dono do animal. Uma consulta encontra as linhas em que eles
diferem:

```sql
SELECT a.appointment_id, a.fk_user_cpf, n.fk_owner_cpf
FROM appointment a JOIN animal n ON n.animal_id = a.fk_animal_id
WHERE a.fk_user_cpf <> n.fk_owner_cpf;
```

Com os dados de exemplo, ela não devolve nenhuma linha; um `UPDATE` do dono de um animal a faria devolver
os agendamentos dele.

### Custo

Uma chave estrangeira precisa de um índice na coluna referenciada, e o InnoDB cria um na coluna que
referencia, então conferir uma chave numa inserção e juntar tabelas por ela custam $O(\log n)$ leituras de
página numa árvore B de $n$ linhas, em vez de uma varredura da tabela.

### No código

O `database.sql` declara as chaves no fim, com `ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY`. O README
do trabalho desenha o esquema inteiro, com todas as colunas.

## Sessões, hashes de senha e consultas com valores vinculados

O HTTP não guarda memória entre dois pedidos. Uma **sessão** é a memória que um servidor guarda para um
navegador: o PHP guarda um array, `$_SESSION`, sob um identificador aleatório e envia o identificador num
cookie; o navegador o devolve em cada pedido, e o `session_start` carrega o array de novo.

```mermaid
sequenceDiagram
    participant B as Navegador
    participant L as login.php
    participant A as appointments.php
    participant D as MariaDB
    B->>L: POST input-email, input-password
    L->>D: SELECT user_email, user_password, user_type, user_cpf WHERE user_email = ?
    D-->>L: o e-mail, o hash, o tipo e o CPF
    L-->>B: 302 para appointments.php, com o cookie da sessão
    B->>A: GET, com o cookie da sessão
    A->>D: contagens e lista WHERE fk_employee_cpf = ?
    A-->>B: 200, a página daquele funcionário
```

A senha nunca vai ao banco para ser comparada. O `register.php` guarda o resultado do `password_hash`, que
escolhe um sal aleatório, calcula o hash da senha com ele muitas vezes (bcrypt, com o custo escrito no
hash) e devolve o algoritmo, o custo, o sal e o hash num só texto; o `login.php` lê esse texto e chama o
`password_verify`, que calcula o hash da senha digitada com o mesmo sal e custo e compara. Dois usuários
com a mesma senha têm hashes diferentes.

Toda consulta envia os seus valores separados do seu texto: o `prepare` envia o texto com `?` no lugar de
cada valor, o `bind_param` dá os valores, e o servidor nunca lê um valor como SQL. Colado no texto, um
e-mail digitado como `x' OR '1'='1` transformaria o `WHERE` do login numa condição verdadeira para todas
as linhas.

## Um dígito verificador: o CPF

Um CPF tem nove dígitos e dois **dígitos verificadores**, calculados a partir dos outros, para que um erro
de digitação seja pego antes de consultar o banco. Com $d_1, \dots, d_9$ os nove primeiros dígitos:

```math
v_1 = \left( 10 \sum_{i=1}^{9} (11 - i)\, d_i \bmod 11 \right) \bmod 10
\qquad
v_2 = \left( 10 \sum_{i=1}^{10} (12 - i)\, d_i \bmod 11 \right) \bmod 10, \quad d_{10} = v_1
```

Como $10 \equiv -1 \pmod{11}$, multiplicar por 10 é o mesmo que a regra usual "onze menos o resto, e 0
quando isso dá 10 ou 11".

### Exemplo resolvido

Tome os nove dígitos 1 2 3 4 5 6 7 8 9.

| $i$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| $d_i$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | $v_1$ |
| peso para $v_1$ | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 | |
| produto | 10 | 18 | 24 | 28 | 30 | 30 | 28 | 24 | 18 | |
| peso para $v_2$ | 11 | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |

Os produtos somam 210, e $2100 \bmod 11 = 10$, então $v_1 = 10 \bmod 10 = 0$. Com $d_{10} = 0$, a segunda
soma é $11 + 20 + 27 + 32 + 35 + 36 + 35 + 32 + 27 + 0 = 255$, e $2550 \bmod 11 = 9$, então $v_2 = 9$. Os
dígitos verificadores são 0 e 9.

Um CPF de onze dígitos iguais passa nessa conta (onze 1 dão $v_1 = v_2 = 1$), então o código o recusa à
parte.

### No código

O `validateCpf`, no `register.php`, mantém só os dígitos, recusa qualquer tamanho diferente de 11 e
qualquer sequência de um só dígito repetido, e depois calcula os dois dígitos verificadores num só laço:

```php
for ($t = 9; $t < 11; $t++) {
    for ($d = 0, $c = 0; $c < $t; $c++) {
        $d += $cpf[$c] * (($t + 1) - $c);
    }
    $d = ((10 * $d) % 11) % 10;
```

## Testes em três níveis

Um **teste de unidade** confere uma função sozinha; um **teste de integração** confere que partes
funcionam juntas, como uma página e o seu banco; um **teste de sistema** ou **de ponta a ponta** conduz o
sistema inteiro como um usuário faria, pela sua interface. Um **teste de caracterização** grava o que um
programa faz hoje e falha quando isso muda: ele não diz que o comportamento está certo, só que é o mesmo,
o que o torna a rede de segurança para mudar um código que não tem outros testes.

### Exemplo resolvido

Os testes da clínica apontam para os casos de uso:

| Caso de uso | Casos gravados (`tests/check_pages.py`) | Passos de ponta a ponta (`tests/end_to_end.py`) |
|---|---|---|
| UC1 Cadastrar-se | `register-new-client`, `register-taken-cpf-and-email`, `register-invalid-cpf-and-passwords`, `register-cpf-with-spaces` | um cliente se cadastra e é guardado com um hash |
| UC2 Entrar | `login-employee`, `login-client`, `login-wrong-password`, `login-unknown-email` | uma senha errada deixa o funcionário de fora; a certa abre os agendamentos |
| UC3 Ver os agendamentos | `login-employee`, `sample-data` | duas consultas em aberto e uma fechada |
| UC4 Agendar uma consulta | nenhum: não há página | um `INSERT` vira a terceira consulta em aberto e a primeira linha |
| UC5 Ler um relatório | `report-of-appointment`, `sample-data` | o agendamento 4 abre o seu relatório |
| UC6 Sair | `logout-without-login`, `logout-employee`, `logout-with-parameter` | depois do `logout.php?logout`, os agendamentos mandam para o login |

Cada caso gravado começa de um banco novo, envia ou abre algumas páginas e escreve o que cada página
mostra em `tests/expected/<caso>.txt`. Uma mudança numa página faz o caso mostrar a diferença, linha a
linha; o `--record` grava os arquivos de novo quando a mudança é intencional. A conferência de estilo é o
nível de unidade das páginas: cada uma passa no `php -l` e segue a PSR-12.

## Erros comuns

- Tomar a existência de uma sessão como sinal de login: o `session_start` sempre faz `$_SESSION` existir,
  então uma página tem de conferir a chave que ela definiu (`$_SESSION['user']`), como faz o
  `appointments.php`.
- Manter o identificador da sessão através do login. O `login.php` não chama `session_regenerate_id`,
  então um identificador conhecido antes do login continua válido depois dele.
- Guardar um hash rápido de uma senha, como SHA-256: ele não tem sal nem custo, então uma tabela de senhas
  comuns o reverte.
- Guardar um fato duas vezes, como `appointment.fk_user_cpf` e o dono do animal, sem uma restrição que
  mantenha os dois iguais.
- Escrever um teste que só confere o código de status: uma página que responde 200 com um erro de SQL
  dentro continua quebrada.

## Confira

1. Por que o `appointments.php` lê o CPF do funcionário da sessão e não de um campo do pedido?
2. Calcule os dígitos verificadores dos nove dígitos 1 1 1 4 4 4 7 7 7, e digite um CPF com eles no
   formulário de cadastro do trabalho.
3. Carregue o `sample-data.sql`, mude o dono do animal 5 para o cliente `7` com um `UPDATE` e rode a
   consulta da redundância acima. Quais agendamentos ela devolve, e o que a lista e o relatório mostram
   para eles?
4. Quais tabelas mudariam se um animal pudesse ter dois donos?

## Referências

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. Engenharia de
  requisitos, casos de uso e os níveis de teste.
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. Requisitos, modelos de
  sistema e testes.
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013. Requisitos, casos de uso
  e testes, num livro mais curto.
- Manual do PHP: [password_hash](https://www.php.net/manual/en/function.password-hash.php),
  [prepared statements](https://www.php.net/manual/en/mysqli.quickstart.prepared-statements.php) e
  [sessões](https://www.php.net/manual/en/book.session.php).

As entradas estão nas [referências de engenharia de software](../../docs/references/software-engineering.md).
