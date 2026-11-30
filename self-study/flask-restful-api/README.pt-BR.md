[English](README.md) · **Português**

# API REST em Flask

Uma primeira API REST em Python, com Flask e Flask-RESTful: um recurso, `/api/Hello`, que responde a `GET` e
`POST`, uma fábrica de aplicação e um ajudante que lista e acrescenta pessoas no PostgreSQL pelo SQLAlchemy.
O schema e os dados de exemplo, pessoas inventadas em setores inventados, vêm em arquivos SQL. O trabalho
mostra rotas, recursos e blueprints, e como os valores chegam ao banco como parâmetros.

| | |
|---|---|
| Área | [Estudo por conta própria](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3, Flask, Flask-RESTful, Flask-SQLAlchemy, SQLAlchemy 2, psycopg2, PostgreSQL, ruff |
| Roda em | `python`, com o serviço `postgres` do [compose.yaml](../../compose.yaml) |

## O que pede

Montar o começo de uma API REST sobre um banco de pessoas e dos setores em que elas trabalham.

- uma aplicação que agrupa as suas rotas sob `/api` e responde a `GET` e `POST` em `/api/Hello` com uma
  mensagem em JSON;
- um schema de pessoas, contatos, setores e endereços no PostgreSQL, com dados de exemplo e consultas;
- um ajudante que lista todas as pessoas e acrescenta uma nova, com um contato;
- um modelo de pessoa que vai validar os campos antes de acrescentá-los.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [run.py](run.py) | a `create_app`, que monta a aplicação, registra o blueprint sob `/api` e liga o banco; rodado direto, sobe o servidor de desenvolvimento |
| [app.py](app.py) | o blueprint `api` e a rota do `Hello` |
| [config.py](config.py) | as configurações do Flask-SQLAlchemy |
| [model.py](model.py) | o `db` do Flask-SQLAlchemy |
| [resources/hello.py](resources/hello.py) | o recurso `Hello` |
| [resources/helpers/database.py](resources/helpers/database.py) | a `Database`, que conecta ao PostgreSQL e roda uma consulta de cada vez |
| [resources/helpers/person_helper.py](resources/helpers/person_helper.py) | a `HelperPerson`, com `createPerson` e `getAllPersons` |
| [resources/models/person.py](resources/models/person.py) | a `Person`, cuja validação ainda não foi escrita |
| [resources/extra/](resources/extra/) | o schema (`database.sql`, e o modelo do pgModeler `database.dbm`), 86 pessoas, 8 setores e 165 ligações entre eles (`insert.sql`), e três consultas (`select.sql`) |
| [LICENSE](LICENSE) | a licença MIT do código desta pasta |

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run self-study/flask-restful-api test     # sobe o serviço postgres e roda as conferências
./run self-study/flask-restful-api shell    # abre um terminal na imagem python, na rede do serviço
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `./run` sobe o serviço `postgres` quando
ele não está rodando e o deixa rodando. Os testes refazem o schema `flask_restful_api` a cada execução e não
mexem em mais nada do banco.

Para mandar requisições ao servidor de desenvolvimento, suba-o no terminal e pergunte a ele no mesmo
terminal; a imagem não tem `curl`, então quem pergunta é o Python:

```sh
python run.py &
python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/Hello").read().decode())'
```

O servidor escuta em `127.0.0.1:5000` só dentro do contêiner.

### Nativo

Nesta pasta, com um servidor PostgreSQL seu:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3 e PostgreSQL do gerenciador de pacotes, e depois `python3 -m pip install -r ../../containers/python/packages/requirements.txt` | `python3 run.py`, e depois `curl http://127.0.0.1:5000/api/Hello` |
| macOS | Python 3 do [python.org](https://www.python.org/downloads/) ou do Homebrew, PostgreSQL, e o mesmo `pip` | o mesmo |
| Windows | Python 3 do [python.org](https://www.python.org/downloads/), PostgreSQL, e `py -m pip install -r ..\..\containers\python\packages\requirements.txt` | `py run.py`, e depois `curl.exe http://127.0.0.1:5000/api/Hello` |

A conexão tira as configurações das variáveis da libpq: aponte `PGHOST`, `PGUSER`, `PGPASSWORD` e
`PGDATABASE` para o seu servidor, e use `PGOPTIONS='-c search_path=flask_restful_api'`. Depois,
`python3 tests/load_sql.py` cria o schema e carrega os dados de exemplo, e `sh tests/run-tests.sh` roda as
conferências; sem as variáveis, os testes usam as credenciais do `compose.yaml` e o host `postgres`.

O comando `pip` e o `tests/client.py` foram conferidos no Linux, dentro de um contêiner com um ambiente
virtual; os testes contra o PostgreSQL foram conferidos dentro do contêiner, com o serviço do
`compose.yaml`, e não com um servidor de outra máquina, no macOS nem no Windows.

### Exemplo

O servidor de desenvolvimento e uma requisição, no terminal do contêiner, sem as cores (o PIN do debugger
muda a cada execução):

```text
$ python run.py &
 * Serving Flask app 'run'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
 * Debugger PIN: 748-791-824
$ python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/Hello").read().decode())'
127.0.0.1 - - [30/Nov/2026 05:32:26] "GET /api/Hello HTTP/1.1" 200 -
{
    "message": "Hello, World!"
}
```

O mesmo servidor responde a `POST /api/Hello` com 200 e a mesma mensagem, a `PUT /api/Hello` com 405 e a
`GET /api/People` com 404.

E o ajudante de pessoas sobre os dados de exemplo, do `tests/expected/people.txt`, sem as linhas que a
`Database` imprime a cada consulta:

```text
getAllPersons: 86 people, keys ['id', 'name', 'title', 'birthday', 'id_Contact']
     {'id': 1, 'name': 'Rafael Cardoso Pinto', 'title': 'Dr.', 'birthday': '04/03/1977', 'id_Contact': 1}
createPerson(Zeca Marreco): 1
createPerson(Joana D'Arc Pinguim): 1
getAllPersons: 88 people, keys ['id', 'name', 'title', 'birthday', 'id_Contact']
     {'id': 88, 'name': "Joana D'Arc Pinguim", 'title': 'Ms.', 'birthday': '31/01/1990', 'id_Contact': 88}
```

## Conceitos

- **HTTP.** Uma requisição tem um método e um caminho, e a resposta um código de estado: 200 para uma
  requisição que deu certo, 404 para um caminho sem rota, 405 para um método que o recurso não aceita.
- **Recursos e REST.** Um recurso do Flask-RESTful é uma classe cujos métodos têm os nomes dos métodos HTTP;
  `api.add_resource(Hello, "/Hello")` o põe numa rota, e o blueprint põe a rota sob `/api`.
- **Uma fábrica de aplicação.** A `create_app` monta uma aplicação nova a cada chamada, e assim os testes
  montam uma e mandam requisições com `app.test_client()`, sem servidor.
- **Parâmetros.** A `createPerson` escreve `:name`, `:title`, `:email` e `:birthday` no seu `INSERT` e entrega
  os valores à parte, então um apóstrofo num nome é só um caractere.
- **Transações.** A `executeQuery` confirma depois de cada consulta e desfaz depois de uma que falhou.

A explicação completa está em [HTTP, raspagem e uma API REST](../notes/http-scraping-and-rest.pt-BR.md#recursos-e-rest).

## Testes

O `tests/run-tests.sh` aponta as variáveis da libpq para o serviço do `compose.yaml` e compara com
`tests/expected/`:

- `format` e `lint`: os arquivos seguem o `ruff format` e passam no `ruff check` com as configurações do
  [ruff.toml](ruff.toml);
- `imports`: cada módulo da API carrega;
- `hello`: os métodos `get` e `post` do `Hello` devolvem a mensagem;
- `client`: a aplicação da `create_app` responde a `GET` e `POST` em `/api/Hello` com 200;
- `sql`: o schema e os dados de exemplo carregam no schema `flask_restful_api`, com o número de linhas de cada
  tabela, e as três consultas do `select.sql` devolvem 165, 25 e 3 linhas;
- `people`: a `getAllPersons` lista as 86 pessoas, a `createPerson` acrescenta duas, uma com apóstrofo no
  nome, e outra conexão conta 88 depois.

```sh
./run self-study/flask-restful-api test
```

Os arquivos esperados deixam os endereços de e-mail de fora. Uma conferência que falha mostra a diferença
entre o arquivo esperado e o que a API imprimiu.

## Limitações

- Só `/api/Hello` tem rota: o ajudante de pessoas e o modelo de pessoa não são alcançáveis pela API.
- A `Person.createPerson` ainda não valida nem acrescenta nada, e devolve `None`.
- A `createPerson` acha o id da pessoa nova pelo nome, então, com duas pessoas de mesmo nome, pega a
  primeira. Cada uma das suas quatro consultas é confirmada sozinha, então uma falha no meio deixa as linhas
  já gravadas.
- A `getAllPersons` devolve uma lista por coluna, com os endereços de e-mail, e escreve os aniversários como
  dia/mês/ano.
- Importar o `person_helper` já conecta ao banco, e a `Database` imprime uma linha a cada consulta.
- As tabelas `Address`, `City` e `Country` existem, mas não têm dados.
- O `run.py` sobe o servidor de desenvolvimento do Flask em modo debug, que não é feito para produção.
- O [requirements.txt](requirements.txt) e o [Pipfile](Pipfile) fixam versões para o Python 3.6, entre elas o
  Flask 1.0.0 e o psycopg2 2.7.5, e o Flask-Script, o Flask-Migrate e o marshmallow, que o código não
  importa. A imagem roda o Python 3.14 com as versões de
  [containers/python/packages/requirements.txt](../../containers/python/packages/requirements.txt); as
  versões fixadas não foram testadas.

## Referências

- FIELDING, R. T.; TAYLOR, R. N. Principled design of the modern Web architecture. ACM Transactions on
  Internet Technology, 2(2), 115–150, 2002.
- RFC 9110: HTTP Semantics. 2022.
- GRINBERG, M. Flask Web Development. 2. ed. O'Reilly, 2018.
- A documentação do Flask 3.1, do Flask-RESTful 0.3.10, do Flask-SQLAlchemy 3.1, do SQLAlchemy 2.1 e do
  PostgreSQL 17.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
