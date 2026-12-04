[English](README.md) · **Português**

# Desenvolvimento web

As primeiras páginas web, de 2017: HTML e CSS escritos à mão, uma página pessoal em duas versões, um
formulário de contato enviado a um script PHP e as telas de um projeto de front-end. O texto das páginas
está em português; os nomes de arquivos, as classes, os nomes dos campos e os comentários estão em inglês,
e todas as páginas e folhas de estilo são válidas. Cada pasta abaixo é um trabalho próprio, com o seu
README, os seus testes e um comando que o abre.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [html-basics](html-basics/README.pt-BR.md) | primeiras páginas: títulos, parágrafos, listas, uma tabela, imagens e links | `node`, com o serviço `web` |
| [personal-page](personal-page/README.pt-BR.md) | uma página pessoal com uma tabela de trabalhos e uma lista de interesses | `node`, com o serviço `web` |
| [landing-page](landing-page/README.pt-BR.md) | a mesma página pessoal com mais uma lista | `node`, com o serviço `web` |
| [forms-and-php](forms-and-php/README.pt-BR.md) | um formulário de contato estilizado com CSS e enviado a um script PHP | `node`, com o serviço `web` |
| [front-end-project](front-end-project/README.pt-BR.md) | as telas de um site, responsivas e acessíveis: uma página inicial com um campo de busca e formulários de cadastro e de login, com um esquema escuro e uma folha de impressão | `node`, com o serviço `web` |

Na raiz do repositório:

```sh
./run web-development/forms-and-php test    # sobe o serviço web e confere as páginas de um trabalho
./run web-development/forms-and-php run     # confere que elas carregam e imprime os endereços
./run --stop-services                       # para o serviço no fim
```

Enquanto o serviço `web` roda, as páginas ficam em <http://127.0.0.1:8080/web-development/>. Ele serve o
repositório inteiro, só para leitura, e só nesta máquina. No Windows PowerShell, use `.\run.ps1` com os
mesmos argumentos.

A explicação completa está em dois textos: [HTML, CSS e formulários](notes/html-css-and-forms.pt-BR.md), sobre
a estrutura de uma página, marcação válida, CSS e como um formulário envia os seus campos, e
[Páginas responsivas e acessíveis](notes/responsive-and-accessible-pages.pt-BR.md), sobre elementos semânticos,
disposições para cada largura, contraste, o teclado e os erros de um formulário.

Os livros, padrões e manuais estão nas
[referências de desenvolvimento web](../docs/references/web-development.md).

As fotos e as outras imagens que as páginas mostravam não estão no repositório. Cada página mostra o
[placeholder.svg](placeholder.svg), um retângulo cinza, no lugar delas, e os favicons também apontam para ele.

## Testes compartilhados

Os trabalhos compartilham os scripts de [tests](tests/). Cada um recebe a pasta de um trabalho e, sem ela,
age sobre todos; o `work.toml` de cada trabalho os chama por meio de [tests/test-work.sh](tests/test-work.sh)
e de [tests/open.sh](tests/open.sh).

| Script | O que faz |
|---|---|
| [tests/check_style.sh](tests/check_style.sh) | confere que as páginas e as folhas de estilo estão formatadas pelo prettier e que os scripts PHP seguem a PSR-12, como o php-cs-fixer a confere; `--fix` os formata |
| [tests/validate.sh](tests/validate.sh) | valida cada página com o html-validate, nas regras padrão do [.htmlvalidate.json](.htmlvalidate.json), e cada folha de estilo com o csstree-validator; um arquivo listado em `tests/known-invalid.txt`, que está vazio, poderia falhar |
| [tests/check_pages.py](tests/check_pages.py) | carrega cada página do serviço web, com cada arquivo local que ela referencia, compara-a com o seu retrato em `tests/expected/` e envia o formulário de contato; `--work` o limita a um trabalho e `--record` grava os retratos |
| [tests/test-work.sh](tests/test-work.sh) | roda os três scripts acima para um trabalho |
| [tests/open.sh](tests/open.sh) | confere que as páginas de um trabalho carregam e imprime os endereços delas |

O projeto de front-end também tem testes próprios, que abrem as páginas dele no Chromium, e uma `demo`.

Um retrato guarda o título de uma página, cada trecho do seu texto, os seus atributos `alt`, `title`,
`placeholder` e `value` e os arquivos locais que ela referencia, então uma mudança no que a página mostra faz o
teste falhar. Os links para outros sites são listados e não são seguidos, porque a rede dos serviços não tem
acesso à internet.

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
