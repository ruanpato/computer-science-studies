[English](README.md) · **Português**

# Desenvolvimento web

As primeiras páginas web, de 2017: HTML e CSS escritos à mão, uma página pessoal em duas versões, as telas de
um projeto de front-end e um formulário de contato enviado a um script PHP. O texto das páginas está em
português; os nomes de arquivos, as classes, os nomes dos campos e os comentários estão em inglês, e todas
as páginas e folhas de estilo são válidas.

| | |
|---|---|
| Área | Desenvolvimento web |
| Linguagem e ferramentas | HTML, CSS, PHP; prettier, html-validate, csstree-validator e php-cs-fixer; Apache com PHP no serviço `web` |
| Roda em | `node`, mais o serviço `web` |

## O que pede

- Escrever as primeiras páginas à mão: títulos, parágrafos, listas, uma tabela, imagens e links.
- Escrever uma página pessoal com informações gerais, uma tabela de trabalhos e uma lista de interesses.
- Estilizar um formulário de contato com CSS e enviá-lo a um script PHP no servidor.
- Desenhar as telas de um site: uma página inicial com um campo de busca e formulários de cadastro e de
  login.

## Conteúdo

| Pasta | Assunto | Arquivos |
|---|---|---|
| [html-basics](html-basics/) | primeiras páginas: títulos, parágrafos, listas, uma tabela, imagens e links | 2 páginas |
| [personal-page](personal-page/) | uma página pessoal com uma tabela de trabalhos e uma lista de interesses | 1 página |
| [landing-page](landing-page/) | a mesma página pessoal com mais uma lista | 1 página |
| [forms-and-php](forms-and-php/) | um formulário de contato estilizado com CSS e enviado a um script PHP | 1 página, 1 folha de estilo, 1 script |
| [front-end-project](front-end-project/) | as telas de um site: uma página inicial com um campo de busca e formulários de cadastro e de login | 4 páginas, 5 folhas de estilo |

| Arquivo | O que é |
|---|---|
| `html-basics/index.html` | "Um código monstro": títulos de três níveis e parágrafos de Lorem Ipsum, grandes, riscados e em letra miúda |
| `html-basics/basic.html` | uma página com uma lista de navegação, listas ordenadas e não ordenadas, uma tabela, imagens e links para outros sites |
| `personal-page/personal-page.html` | informações gerais, uma tabela de trabalhos com o assunto e a descrição de cada um, e uma lista de interesses |
| `landing-page/assignment-1.html` | a página pessoal com uma lista de pontos fortes no fim |
| `forms-and-php/form.html` | um formulário de contato (nome, e-mail, assunto, mensagem) cujo botão envia para o `program.php` |
| `forms-and-php/program.php` | imprime "Hello World" em letras feitas de `#`, 123 vezes; não lê os campos do formulário |
| `front-end-project/home.html` | a página inicial: um cabeçalho com um campo de busca e um link para cadastro ou login |
| `front-end-project/sign-up-log-in.html` | um formulário de cadastro e um de login na mesma página |
| `front-end-project/log-in.html`, `sign-up.html` | os formulários de login e de cadastro, cada um na sua página |

As fotos e as outras imagens que as páginas mostravam não estão no repositório. Cada página mostra o
[placeholder.svg](placeholder.svg), um retângulo cinza, no lugar delas, e os favicons também apontam para ele.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run web-development test     # sobe o serviço web, confere a formatação, valida e carrega cada página
./run --stop-services          # para o serviço no fim
```

Enquanto o serviço `web` roda, as páginas ficam em <http://127.0.0.1:8080/web-development/>, por exemplo
<http://127.0.0.1:8080/web-development/forms-and-php/form.html>. Ele serve o repositório inteiro, só para
leitura, e só nesta máquina. No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

As páginas HTML abrem direto no navegador, a partir do arquivo. O formulário precisa do PHP para
responder: na raiz do repositório, sirva-o com o servidor embutido do PHP e abra os mesmos endereços na
porta 8000.

| Sistema | Requisitos | Servir as páginas |
|---|---|---|
| Linux | `php-cli` do gerenciador de pacotes | `php -S 127.0.0.1:8000` |
| macOS | PHP do Homebrew (`brew install php`) | `php -S 127.0.0.1:8000` |
| Windows | PHP de [windows.php.net](https://windows.php.net/download/), no `PATH` | `php -S 127.0.0.1:8000` |

Com o servidor rodando, `python3 web-development/tests/check_pages.py http://127.0.0.1:8000` roda o teste
das páginas contra ele. As conferências de formatação e de validação precisam do Node.js, com as
ferramentas da [imagem node](../containers/node/web-tools/package.json), e do php-cs-fixer: nesta pasta,
`npm ci --prefix ../containers/node/web-tools` e depois, com `../containers/node/web-tools/node_modules/.bin`
no `PATH`, `sh tests/check_style.sh` e `sh tests/validate.sh`. Esses comandos foram conferidos dentro das
imagens de container, e não no macOS nem no Windows.

### Exemplo

```text
$ ./run web-development test
Checking formatting...
All matched files use Prettier code style!
forms-and-php/program.php follows PSR-12
ok      forms-and-php/form.css (valid)
ok      forms-and-php/form.html (valid)
...
ok      personal-page/personal-page.html (valid)

Files that do not validate: none
forms-and-php/form.html: submitted name, email, subject, message to program.php, which ran on the server
9 pages and 5 referenced files checked
not followed (another site): https://www.google.com.br
not followed (another site): https://www.lingscars.com
not followed (another site): https://www.nubank.com.br
every page and every file it references loaded
```

## Conceitos

- **Estrutura e apresentação.** O HTML diz o que cada parte de uma página é, e o CSS como ela aparece: um
  título marca um título, e uma classe com um tamanho de fonte deixa o texto grande. As páginas que usavam
  títulos, `big` e `center` pela aparência agora usam classes estilizadas em CSS.
- **Marcação válida.** Cada elemento aceita certos conteúdos e certos atributos: um título aceita texto e
  elementos de linha, uma lista aceita itens de lista, e a largura de uma imagem é um número de pixels.
- **Formulários.** Um formulário indica no `action` o script que o recebe e envia cada campo com o seu
  `name`; `method="post"` põe os campos no corpo da requisição.

A explicação completa está em [HTML, CSS e formulários](notes/html-css-and-forms.pt-BR.md).

## Testes

```sh
./run web-development test
```

O teste do trabalho roda três scripts:

- [tests/check_style.sh](tests/check_style.sh) confere que as páginas e as folhas de estilo estão formatadas
  pelo prettier e que o `program.php` segue a PSR-12, como o php-cs-fixer a confere; `--fix` os formata.
- [tests/validate.sh](tests/validate.sh) valida cada página com o html-validate, nas regras padrão do
  [.htmlvalidate.json](.htmlvalidate.json), e cada folha de estilo com o csstree-validator. Um arquivo
  listado em `tests/known-invalid.txt`, que está vazio, poderia falhar.
- [tests/check_pages.py](tests/check_pages.py) pede ao servidor web cada página e depois cada arquivo local
  que ela referencia (folhas de estilo, imagens, ícones, outras páginas e os `url(...)` das folhas de
  estilo), e falha em qualquer resposta diferente de 200. Os links para outros sites são listados e não são
  seguidos, porque a rede dos serviços não tem acesso à internet. Ele compara cada página com o seu retrato
  em `tests/expected/`: o título, cada trecho de texto, os atributos `alt`, `title`, `placeholder` e `value` e
  as referências locais. Depois preenche o formulário de contato, envia como um navegador faria e compara a
  resposta do `program.php` com o seu retrato, o que também mostra que o PHP rodou no servidor. `--record`
  grava os retratos.

## Limitações

- O formulário envia os campos, mas o `program.php` os ignora e sempre imprime o mesmo texto. As quebras de
  linha só aparecem no código-fonte da página, porque o navegador lê a saída como HTML.
- As telas de cadastro e de login do projeto de front-end não têm elemento de formulário nem script, então
  os botões não fazem nada. `log-in.html` tem o título "M8 - Sign Up", como `sign-up.html`.
- `front-end-project/home.css` e `sign-up-log-in.css` não são usados por nenhuma página; `home.html` e
  `sign-up-log-in.html` usam a `style.css`.
- Em `html-basics/index.html`, o texto que estava num elemento `blink` mantém a classe `blink`, sem estilo; os
  navegadores já tinham deixado de desenhar o `blink` antes de a página ser escrita.
- A classe `avvs` das folhas de estilo do front-end não é usada por nenhuma página.
- O projeto de front-end é completado num trabalho posterior.
