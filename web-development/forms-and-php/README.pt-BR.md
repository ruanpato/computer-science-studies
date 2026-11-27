[English](README.md) · **Português**

# Formulário de contato e PHP

Um formulário de contato estilizado com CSS, cujo botão envia os seus quatro campos a um script PHP no
servidor. O script responde com "Hello World" desenhado em letras de `#`, 123 vezes. O texto do formulário
está em português.

| | |
|---|---|
| Área | [Desenvolvimento web](../README.pt-BR.md) |
| Linguagem e ferramentas | HTML, CSS e PHP; prettier, html-validate, csstree-validator e php-cs-fixer; Apache com PHP no serviço `web` |
| Roda em | `node`, com o serviço `web` |

## O que pede

- Escrever um formulário de contato com nome, e-mail, assunto e mensagem, e estilizá-lo com CSS.
- Enviar o formulário a um script PHP que responde no servidor.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [form.html](form.html) | o formulário `my-form`, enviado ao `program.php`, com os campos `name`, `email`, `subject` e `message` |
| [form.css](form.css) | a caixa escura do formulário, os rótulos à esquerda dos campos e o botão vermelho |
| [program.php](program.php) | imprime "Hello World" em letras de `#`, 123 vezes |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run web-development/forms-and-php test     # sobe o serviço web, confere o formulário e o envia
./run web-development/forms-and-php run      # confere que ele carrega e imprime o endereço
./run --stop-services                        # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Com o serviço rodando, abra o endereço que
o `run` imprime, preencha o formulário e aperte "Enviar".

### Nativo

O formulário precisa do PHP para responder: na raiz do repositório, sirva-o com o servidor embutido do PHP
e abra <http://127.0.0.1:8000/web-development/forms-and-php/form.html>. Para rodar as conferências de forma
nativa, veja [o README da área](../README.pt-BR.md#nativo).

| Sistema | Requisitos | Servir o formulário |
|---|---|---|
| Linux | `php-cli` do gerenciador de pacotes | `php -S 127.0.0.1:8000` |
| macOS | PHP do Homebrew (`brew install php`) | `php -S 127.0.0.1:8000` |
| Windows | PHP de [windows.php.net](https://windows.php.net/download/), no `PATH` | `php -S 127.0.0.1:8000` |

O servidor embutido foi conferido dentro da imagem de container, e não no macOS nem no Windows.

### Exemplo

A ida e volta do formulário, enviado pelo `curl` ao serviço web, mostra as primeiras letras da resposta:

```text
$ ./run web-development/forms-and-php run
The pages of forms-and-php are served; open them in a browser:
  http://127.0.0.1:8080/web-development/forms-and-php/form.html
./run --stop-services stops the web service.
$ curl -s -d 'name=Ada&email=ada&subject=Oi&message=Teste' http://127.0.0.1:8080/web-development/forms-and-php/program.php | head -7
#   #        #  #          #   #   #          #     #  #
#   #        #  #          #  # #  #          #     #  #
#   #   ##   #  #   ##      # # # #   ##   ## #   ###  #
#####  #  #  #  #  #  #     # # # #  #  #  #  #  #  #  #
#   #  ####  #  #  #  #     # # # #  #  #  #  #  #  #  #
#   #  #     #  #  #  #     # # # #  #  #  #  #  #  #
#   #   ###  #  #   ##       #   #    ##   #  #   ###  #
```

## Conceitos

- **Formulários.** O formulário indica o `program.php` no seu `action`; com `method="post"`, o navegador envia
  cada campo com o seu `name` no corpo da requisição.
- **Scripts no servidor.** O serviço web roda o `program.php` e devolve o que ele imprime; ele nunca envia o
  código do script.
- **Seletores de CSS e o modelo de caixa.** `div.box label span` estiliza os nomes dos campos, e os
  comentários da `form.css` dão a ordem dos quatro valores de `padding`.

A explicação completa está em [HTML, CSS e formulários](../notes/html-css-and-forms.pt-BR.md).

## Testes

```sh
./run web-development/forms-and-php test
```

A conferência de formatação da página, da folha de estilo e do script, com o prettier e o php-cs-fixer; a
validação do `form.html` e da `form.css`; e o teste das páginas, que carrega o formulário e a sua folha de
estilo, compara o formulário com o seu retrato, preenche cada campo, envia como um navegador faria e compara
a resposta do `program.php` com [o seu retrato](../tests/expected/forms-and-php/program.php.txt). Os
[testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam cada script.

## Limitações

- O `program.php` ignora os campos e sempre imprime o mesmo texto. As quebras de linha só aparecem no
  código-fonte da página, porque o navegador lê a saída como HTML e junta as linhas.
- O campo `email` aceita qualquer texto: é um campo de texto, não um campo de e-mail, e nada o confere.
