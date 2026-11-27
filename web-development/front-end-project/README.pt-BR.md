[English](README.md) · **Português**

# Projeto de front-end

As telas de um site, em HTML e CSS: uma página inicial com um campo de busca e um link para cadastro ou
login, uma página com os dois formulários, e os formulários de login e de cadastro cada um na sua página. As
telas não têm script: elas mostram a disposição, e os seus botões ainda não fazem nada.

| | |
|---|---|
| Área | [Desenvolvimento web](../README.pt-BR.md) |
| Linguagem e ferramentas | HTML e CSS; prettier, html-validate e csstree-validator |
| Roda em | `node`, com o serviço `web` |

## O que pede

- Dispor a página inicial de um site, com um cabeçalho, um campo de busca, um logotipo e um link para
  cadastro ou login.
- Dispor os formulários de cadastro e de login, juntos numa página e cada um numa página própria.

## Conteúdo

| Arquivo | O que mostra | Folha de estilo |
|---|---|---|
| [home.html](home.html) | o cabeçalho com o campo de busca, o logotipo e o link "Sign Up/Login" | `style.css` |
| [sign-up-log-in.html](sign-up-log-in.html) | o formulário de cadastro ("Inscreva-se") e o de login lado a lado | `style.css` |
| [log-in.html](log-in.html) | o formulário de login: e-mail, senha e um botão | `log-in.css` |
| [sign-up.html](sign-up.html) | o formulário de cadastro: nome, e-mail, senha e um botão | `sign-up.css` |

[home.css](home.css) e [sign-up-log-in.css](sign-up-log-in.css) são versões anteriores da `style.css` que
nenhuma página usa.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run web-development/front-end-project test     # sobe o serviço web e confere as quatro páginas
./run web-development/front-end-project run      # confere que elas carregam e imprime os endereços
./run --stop-services                            # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O logotipo das páginas de login e de
cadastro volta para o `home.html`, e o link da página inicial abre o `sign-up-log-in.html`.

### Nativo

As páginas não precisam de servidor: abra `home.html` num navegador, a partir do arquivo. Para rodar as
conferências de forma nativa, veja [o README da área](../README.pt-BR.md#nativo).

| Sistema | Requisitos | Abrir as páginas |
|---|---|---|
| Linux | um navegador | abrir `home.html` pelo gerenciador de arquivos ou pelo navegador |
| macOS | um navegador | o mesmo |
| Windows | um navegador | o mesmo |

### Exemplo

```text
$ ./run web-development/front-end-project run
The pages of front-end-project are served; open them in a browser:
  http://127.0.0.1:8080/web-development/front-end-project/home.html
  http://127.0.0.1:8080/web-development/front-end-project/log-in.html
  http://127.0.0.1:8080/web-development/front-end-project/sign-up-log-in.html
  http://127.0.0.1:8080/web-development/front-end-project/sign-up.html
./run --stop-services stops the web service.
```

## Conceitos

- **Disposição com CSS.** `float` e `inline-block` põem o campo de busca e o logotipo lado a lado, e
  `margin: auto` com uma largura centraliza um bloco.
- **Classes em kebab-case.** As classes, como `input-search`, `log-sign` e `all-content`, descrevem a parte da
  tela que estilizam.
- **O idioma de uma página.** `home.html` e `sign-up-log-in.html` declaram `lang="pt-BR"`, e as páginas de
  login e de cadastro, cujos campos estão em inglês, `lang="en"`.

A explicação completa está em [HTML, CSS e formulários](../notes/html-css-and-forms.pt-BR.md).

## Testes

```sh
./run web-development/front-end-project test
```

A conferência de formatação com o prettier, a validação das quatro páginas e das cinco folhas de estilo, e o
teste das páginas, que carrega cada página com a sua folha de estilo, o logotipo e o favicon, segue os links
entre as páginas e compara cada uma com o seu retrato em
[../tests/expected/front-end-project](../tests/expected/front-end-project/). Os
[testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam cada script.

## Limitações

- Os formulários não têm elemento `form` nem script, então os botões não fazem nada, e o campo de busca não
  busca nada.
- `log-in.html` tem o título "M8 - Sign Up", como `sign-up.html`.
- `home.css` e `sign-up-log-in.css` não são usadas por nenhuma página, e a classe `avvs` delas não é usada
  por nenhuma página.
- As margens à esquerda dos formulários de login e de cadastro são fixas em pixels, então os formulários só
  parecem centralizados numa tela de certa largura.
- O projeto é completado num trabalho posterior.
