[English](http-scraping-and-rest.md) · **Português**

# HTTP, raspagem e uma API REST

Dois trabalhos desta área conversam pela Web: um raspador que baixa páginas e tira as manchetes do HTML
delas, e uma API REST em Flask que responde a requisições e guarda pessoas no PostgreSQL. Este texto
explica a requisição e a resposta do HTTP, como um raspador acha coisas numa página, o que faz uma interface
ser REST e como a API manda os seus valores ao banco.

**Antes de ler:** classes e dicionários em Python, e a cara de HTML e de SQL.
**Neste repositório:** [raspador de notícias](../news-scraper/README.pt-BR.md) e [API REST em Flask](../flask-restful-api/README.pt-BR.md).

## Uma requisição e a sua resposta

No HTTP, um cliente manda uma **requisição** e um servidor devolve uma **resposta**. A requisição diz um
**método**, o recurso de que trata e, em alguns métodos, um corpo; a resposta traz um **código de estado** de
três dígitos e, em geral, um corpo.

- `GET` pede uma representação do recurso e não muda nada no servidor.
- `POST` manda um corpo para o recurso processar, por exemplo para criar alguma coisa.
- `200 OK` diz que a requisição deu certo; `404 Not Found`, que o servidor não tem esse recurso; `405
  Method Not Allowed`, que o recurso existe, mas não aceita esse método.

### Exemplo resolvido

O servidor de desenvolvimento da API, iniciado com `python run.py`, respondeu a estas quatro requisições:

| Requisição | Estado | Corpo |
|---|---|---|
| `GET /api/Hello` | 200 | `{"message": "Hello, World!"}` |
| `POST /api/Hello` | 200 | `{"message": "Hello, World!"}` |
| `PUT /api/Hello` | 405 | `{"message": "The method is not allowed for the requested URL."}` |
| `GET /api/People` | 404 | uma página HTML que diz "Not Found" |

`Hello` tem os métodos `get` e `post` e nenhum `put`, então o Flask-RESTful responde ao `PUT` com 405 sozinho;
`/api/People` nem tem rota.

## Raspar uma página

Um **raspador** lê uma página feita para pessoas e tira dados dela. Ele baixa o HTML, transforma o HTML numa
árvore de elementos e procura na árvore os elementos que guardam os dados, aqui pela tag e pelo atributo
`class`.

### Como funciona

```text
para cada site:
    html = GET no endereço do site
    tree = analisa html
    para cada elemento de tree com a tag e a classe de uma manchete:
        imprime a primeira linha do texto dele
```

### Exemplo resolvido

A página gravada do G1 em `tests/pages/` tem três links:

```html
<a class="feed-post-link" href="/1">Galinha de Pedra Mole bota ovo em formato de estrela</a>
<a class="feed-post-link" href="/2">Campeonato de cochilo termina empatado após seis horas</a>
<a class="menu-link" href="/3">Este link é do menu, não do feed</a>
```

O raspador procura elementos `a` da classe `feed-post-link`, então imprime os dois primeiros e pula o link
do menu. Na página gravada da BBC ele procura elementos `span` da classe `title-link__title-text`; uma
manchete cujo texto começa com uma quebra de linha sai como uma linha vazia, porque só a primeira linha é
guardada.

### Um seletor depende da página

A tag e a classe são uma escolha do site, não uma promessa, e mudam quando o site é redesenhado. Em
2026-11-30 a página `https://www.bbc.com/portuguese` ainda respondia, mas nenhum elemento tinha a classe
`title-link__title-text`, então o raspador não imprimiu nenhuma manchete dela; a página inicial do G1 ainda
tinha `feed-post-link`. Por isso os testes nunca chegam à rede: o `tests/offline.py` troca o `requests.get`
por uma função que lê as páginas de `tests/pages/`, um **dublê de teste**, e o resultado depende só dos
arquivos do repositório.

### Custo

Uma requisição por site, e uma análise linear no tamanho da página. O tempo vai na espera pela rede.

### No código

No [headlines.py](../news-scraper/headlines.py), `requests.get(sites[i])` baixa uma página,
`BeautifulSoup(request.text, "html.parser")` a analisa e `soup.find_all(p_type[i], class_=p_class[i])` acha
as manchetes. A tag e a classe de cada site estão nas listas `p_type` e `p_class`.

## Recursos e REST

**REST** (Representational State Transfer) é o estilo de arquitetura que Fielding e Taylor descrevem para a
Web. As suas restrições principais, em resumo:

- tudo o que a interface oferece é um **recurso**, com um endereço próprio;
- todo recurso é tratado pelo mesmo conjunto pequeno de métodos, a **interface uniforme**;
- o cliente e o servidor trocam **representações** de um recurso, como um objeto JSON;
- cada requisição leva tudo o que é preciso para entendê-la, e o servidor não guarda sessão entre duas
  requisições.

### Como funciona

O Flask-RESTful leva isso para o código: um recurso é uma classe, e cada método HTTP que ele aceita é um
método da classe com o mesmo nome. Um blueprint agrupa as rotas sob um prefixo, e a aplicação o registra.

```mermaid
sequenceDiagram
    participant C as cliente
    participant F as aplicação Flask
    participant B as blueprint api (/api)
    participant H as Hello
    C->>F: GET /api/Hello
    F->>B: caminho sob /api
    B->>H: rota /Hello, método get
    H-->>B: {"message": "Hello, World!"}
    B-->>C: 200, o dicionário como JSON
```

### Exemplo resolvido

O [app.py](../flask-restful-api/app.py) cria o blueprint e põe o recurso numa rota:

```python
api_bp = Blueprint("api", __name__)
api = Api(api_bp)
api.add_resource(Hello, "/Hello")
```

e a `create_app` do [run.py](../flask-restful-api/run.py) o registra com `url_prefix="/api"`. O caminho
completo é o prefixo seguido da rota, `/api/Hello`. Com a rota escrita `Hello`, sem a barra, o Flask-RESTful
junta os dois em `/apiHello`, e `/api/Hello` responde 404.

### No código

A `create_app` é uma **fábrica de aplicação**: monta e configura uma aplicação nova a cada chamada, e assim os
testes montam uma sem subir um servidor. O `tests/client.py` a chama e manda requisições com
`app.test_client()`, que passa pelas rotas como uma requisição de verdade. O [model.py](../flask-restful-api/model.py)
cria o `db` do Flask-SQLAlchemy, que a `create_app` liga à aplicação com `db.init_app(app)`.

## Mandar valores ao banco

O ajudante de pessoas da API escreve SQL com **parâmetros**: a consulta dá nome a um marcador, `:name`, e o
valor viaja separado do texto da consulta. O banco nunca lê o valor como SQL, então um apóstrofo é só um
caractere e um valor não consegue mudar a consulta, o que fecha a porta para a **injeção de SQL**.

### Exemplo resolvido

Para a pessoa `{"name": "Joana D'Arc Pinguim", "title": "Ms.", "email": ..., "birthday": "1990-01-31"}`, a
`createPerson` monta a partir das chaves do dicionário

```sql
INSERT INTO "Person" ("name", "title", "email", "birthday") VALUES (:name, :title, :email, :birthday);
```

e entrega o dicionário como os valores. Escrita com cada valor entre aspas, a mesma consulta teria ficado
`VALUES ('Joana D'Arc Pinguim', ...)`, e o apóstrofo teria fechado a string no meio do nome.

### Transações e datas

Uma conexão do SQLAlchemy 2 abre uma transação no primeiro comando e a desfaz quando fecha, a menos que o
código confirme: a documentação chama de "commit as you go" confirmar depois dos comandos. A `executeQuery`
confirma depois de cada consulta e desfaz depois de uma que falhou, para que a próxima possa rodar.

Os dados de exemplo escrevem os aniversários como dia-mês-ano, `25-04-1944`. O PostgreSQL lê uma data assim
conforme a configuração `DateStyle`, e o `insert.sql` começa com `SET datestyle = 'ISO, DMY'`.

### No código

O [database.py](../flask-restful-api/resources/helpers/database.py) roda
`self.connection.execute(db.text(query), parameters or {})` e depois `self.connection.commit()`. O endereço
do engine é só `postgresql+psycopg2://`: a libpq tira o host, o usuário, a senha e o banco de `PGHOST`,
`PGUSER`, `PGPASSWORD` e `PGDATABASE`, que o `tests/run-tests.sh` aponta para o serviço do `compose.yaml`.

## Erros comuns

- **Montar SQL juntando strings.** Um valor com apóstrofo quebra a consulta, e um valor escrito de propósito
  pode mudá-la. A `createPerson` ainda junta o `id` que leu de volta nas suas duas últimas consultas; esse
  `id` é um inteiro vindo do banco, não um valor do cliente.
- **Esquecer o commit.** Sem ele, as inserções parecem certas na conexão que as fez e somem quando ela fecha.
- **Confiar num seletor para sempre.** Um raspador que não acha nada não imprime nada: confira o que ele acha
  contra uma página gravada.
- **Um prefixo e uma rota sem a barra entre eles.** A rota responde num endereço que ninguém pede.

## Confira

1. O que `DELETE /api/Hello` recebe, e por que não 404?
2. Acrescente um elemento `a` da classe `feed-post-link` ao `tests/pages/g1.globo.com.html` e rode os
   testes. Que arquivo esperado muda, e como?
3. Como fica a consulta da `createPerson` para uma pessoa sem `title`?
4. Acrescente um recurso em `/api/People` cujo `get` devolva o que a `getAllPersons` devolve. Que estado o
   `POST /api/People` recebe então?

## Referências

Os ISBNs, os DOIs e onde cada entrada foi conferida estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).

- FIELDING, R. T.; TAYLOR, R. N. Principled design of the modern Web architecture. ACM Transactions on
  Internet Technology, 2(2), 115–150, 2002. Para o REST e as suas restrições.
- FIELDING, R.; NOTTINGHAM, M.; RESCHKE, J. (ed.). RFC 9110: HTTP Semantics. 2022. As seções 9.3.1 (GET),
  9.3.3 (POST) e 15.5.6 (405 Method Not Allowed).
- GRINBERG, M. Flask Web Development. 2. ed. O'Reilly, 2018. Para o Flask, os blueprints e a fábrica de
  aplicação.
- A documentação do Flask 3.1, do Flask-RESTful 0.3.10, do Flask-SQLAlchemy 3.1, do SQLAlchemy 2.1, do
  Requests 2.34, do Beautiful Soup 4 e do PostgreSQL 17, para cada chamada usada aqui.
