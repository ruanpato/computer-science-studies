[English](README.md) · **Português**

# Raspador de notícias

Um script em Python que pede uma escolha, baixa as páginas iniciais de dois sites brasileiros de notícias e
imprime as manchetes que acha no HTML delas, com o Requests e o Beautiful Soup. Um segundo arquivo esboça as
classes de um leitor de notícias no terminal. O trabalho mostra como um raspador acha dados numa página, e
por que ele quebra quando a página muda.

| | |
|---|---|
| Área | [Estudo por conta própria](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3, Requests, Beautiful Soup 4, ruff |
| Roda em | `python`; os testes leem páginas gravadas e não precisam de rede |

## O que pede

Mostrar as manchetes de sites de notícias no terminal.

- pedir uma escolha e repetir a pergunta até ela ser `br`, em maiúsculas ou minúsculas; `help` imprime as
  escolhas;
- com `br`, baixar as páginas iniciais da BBC em português e do G1;
- achar as manchetes de cada página pela tag e pela classe, e imprimir a primeira linha de cada uma sob o
  nome do site.

O [news.py](news.py) tem o começo de um leitor mais completo: uma classe `News` com manchete, texto e
endereço, uma classe `Site` com a tag e a classe das manchetes e dos textos de um site, cada uma com um id
próprio, e uma função que lista os dois sites.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run self-study/news-scraper test     # confere o formato, o lint e seis execuções em páginas gravadas
./run self-study/news-scraper shell    # abre um terminal na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Os contêineres do `./run` não têm rede,
então o trabalho não declara um comando `run`. No terminal, `echo br | python tests/offline.py headlines.py`
roda o script sobre as páginas de `tests/pages/`.

### Nativo

Nesta pasta, com rede:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3 do gerenciador de pacotes, e depois `python3 -m pip install requests beautifulsoup4` | `python3 headlines.py` |
| macOS | Python 3 do [python.org](https://www.python.org/downloads/) ou do Homebrew, e depois o mesmo `pip` | `python3 headlines.py` |
| Windows | Python 3 do [python.org](https://www.python.org/downloads/), e depois `py -m pip install requests beautifulsoup4` | `py headlines.py` |

A imagem `python` tem as versões de
[containers/python/packages/requirements.txt](../../containers/python/packages/requirements.txt). Os comandos
foram conferidos no Linux, dentro de um contêiner com rede e um ambiente virtual, e não no macOS nem no
Windows.

### Exemplo

Nas páginas gravadas, sem os códigos de escape das cores:

```text
$ echo br | python tests/offline.py headlines.py
Choose
-> ______________________________________________________________________________________________________________

                                          HEADLINES: BBC PORTUGUESE
______________________________________________________________________________________________________________

-> Pato atravessa a avenida e para o trânsito por dez minutos
-> Padaria de Lagoa Torta lança pão de queijo do tamanho de uma melancia
->
-> Prefeitura de Vila Sossego decreta feriado para a soneca
______________________________________________________________________________________________________________

                                             HEADLINES: G1.GLOBO
______________________________________________________________________________________________________________

-> Galinha de Pedra Mole bota ovo em formato de estrela
-> Campeonato de cochilo termina empatado após seis horas
______________________________________________________________________________________________________________
```

As manchetes das páginas gravadas foram inventadas para os testes.

A [busca em manchetes de notícias](../../information-retrieval/headline-search/README.pt-BR.md) lê o que o
`headlines.py` imprime, descreve o formato linha por linha e busca nas manchetes coletadas em vários dias.

## Conceitos

- **Raspagem.** O `requests.get` baixa o HTML, o `BeautifulSoup` o transforma numa árvore, e o `find_all` com
  uma tag e `class_` devolve os elementos das manchetes.
- **Um seletor depende da página.** A tag e a classe são uma escolha do site e mudam quando ele é
  redesenhado; um raspador que não acha nada não imprime nada.
- **Um dublê de teste.** O `tests/offline.py` troca o `requests.get` por uma função que lê `tests/pages/`, e
  os testes dependem só dos arquivos do repositório.

A explicação completa está em [HTTP, raspagem e uma API REST](../notes/http-scraping-and-rest.pt-BR.md#raspar-uma-página).

## Testes

O `tests/run-tests.sh` compara com `tests/expected/`:

- `format` e `lint`: os arquivos seguem o `ruff format` e passam no `ruff check` com as configurações do
  [ruff.toml](ruff.toml);
- `br`, `help-then-br`, `unknown-then-br` e `no-input`: o script sobre as páginas gravadas, para as escolhas
  de `tests/cases/`; cada linha aparece com um `|` no fim e o caractere de escape como `^[`, e um erro pela
  última linha do traceback;
- `news`: o `news.py` roda e não imprime nada;
- `sites`: os campos dos dois sites e de duas notícias montados a partir do `news.py`.

```sh
./run self-study/news-scraper test
```

Uma conferência que falha mostra a diferença entre o arquivo esperado e o que o script imprimiu.

## Limitações

- **As páginas de verdade.** Em 2026-11-30, `https://www.bbc.com/portuguese` respondia, mas não tinha nenhum
  elemento da classe `title-link__title-text`, então o script não imprimiu nenhuma manchete sob BBC; o
  `https://g1.globo.com/` ainda tinha `feed-post-link`, e as manchetes dele saíram. Os seletores são os das
  páginas na época em que o script foi escrito.
- Só `br` baixa alguma coisa: `help` imprime as escolhas, e `us`, `tech`, `$` e qualquer outra resposta fazem
  a pergunta de novo. Sem entrada, o script para com um `EOFError`.
- `clear` e `cls` imprimem 112345 espaços em vez de limpar a tela.
- As cores são escritas como códigos de escape e não podem ser desligadas.
- Só a primeira linha de cada manchete é guardada, então uma manchete que começa com uma quebra de linha sai
  vazia.
- No `news.py`, o segundo site, "G1 Noticias", tem o endereço e os seletores da BBC, e nada usa as classes
  ainda.

## Referências

- Documentação do Requests 2.34, Quickstart.
- Documentação do Beautiful Soup 4, para o `find_all` e o `class_`.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
