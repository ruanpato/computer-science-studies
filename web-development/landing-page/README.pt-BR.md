[English](README.md) · **Português**

# Landing page

A [página pessoal](../personal-page/README.pt-BR.md) com mais uma lista no fim, "Dons e talentos", com
círculos em vez de quadrados. O texto está em português.

| | |
|---|---|
| Área | [Desenvolvimento web](../README.pt-BR.md) |
| Linguagem e ferramentas | HTML e CSS; prettier e html-validate |
| Roda em | `node`, com o serviço `web` |

## O que pede

- Estender a página pessoal numa página que apresenta o seu autor, com uma lista de pontos fortes depois dos
  interesses.

## Conteúdo

| Arquivo | O que mostra |
|---|---|
| [assignment-1.html](assignment-1.html) | tudo o que a página pessoal mostra, e a lista "Dons e talentos" com cinco itens |

A página guarda o seu estilo num elemento `style` no `head`, com as mesmas classes da página pessoal.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run web-development/landing-page test     # sobe o serviço web e confere a página
./run web-development/landing-page run      # confere que ela carrega e imprime o endereço
./run --stop-services                       # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

A página não precisa de servidor: abra `assignment-1.html` num navegador, a partir do arquivo. Para rodar as
conferências de forma nativa, veja [o README da área](../README.pt-BR.md#nativo).

| Sistema | Requisitos | Abrir a página |
|---|---|---|
| Linux | um navegador | abrir `assignment-1.html` pelo gerenciador de arquivos ou pelo navegador |
| macOS | um navegador | o mesmo |
| Windows | um navegador | o mesmo |

### Exemplo

```text
$ ./run web-development/landing-page run
The pages of landing-page are served; open them in a browser:
  http://127.0.0.1:8080/web-development/landing-page/assignment-1.html
./run --stop-services stops the web service.
```

## Conceitos

- **Listas.** As duas listas definem o seu marcador com `list-style-type`: quadrados para os interesses,
  círculos para os pontos fortes.
- **Estrutura e apresentação**, como na página pessoal: blocos com classes no lugar de títulos que continham
  figuras, tabelas e listas.

A explicação completa está em [HTML, CSS e formulários](../notes/html-css-and-forms.pt-BR.md).

## Testes

```sh
./run web-development/landing-page test
```

A conferência de formatação com o prettier, a validação com o html-validate e o teste das páginas, que
carrega a página e a sua foto e a compara com o seu retrato em
[../tests/expected/landing-page](../tests/expected/landing-page/). Os
[testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam cada script.

## Limitações

- A página repete a página pessoal em vez de reaproveitá-la, então uma mudança numa tem de ser feita nas duas.
- A foto é o [placeholder.svg](../placeholder.svg), e o telefone de contato está escrito com zeros.
