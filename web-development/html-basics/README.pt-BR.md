[English](README.md) · **Português**

# Fundamentos de HTML

Duas primeiras páginas escritas à mão: "Um código monstro", com títulos e parágrafos de Lorem Ipsum em letra
grande, riscada e miúda, e "Um site básico", com listas, figuras, uma lista de navegação com links para
outros sites e uma tabela. O texto está em português, com as piadas com que foi escrito.

| | |
|---|---|
| Área | [Desenvolvimento web](../README.pt-BR.md) |
| Linguagem e ferramentas | HTML e CSS; prettier e html-validate |
| Roda em | `node`, com o serviço `web` |

## O que pede

- Escrever uma página com títulos de três níveis e parágrafos, e experimentar os elementos que mudam a
  aparência do texto.
- Escrever uma página com uma lista não ordenada e uma ordenada, imagens com legenda, uma lista de navegação
  com links e uma tabela com cabeçalho, corpo e rodapé.

## Conteúdo

| Arquivo | O que mostra |
|---|---|
| [index.html](index.html) | "Um código monstro": Lorem Ipsum em títulos de três níveis, em letra grande, miúda e riscada, com um subscrito e um sobrescrito no fim |
| [basic.html](basic.html) | "Um site básico": dois parágrafos, três figuras, uma lista de cafés, uma lista ordenada escrita como um laço, links para dois sites e uma "Tabela de coisas" |

As duas páginas guardam o seu estilo num elemento `style` no `head`.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run web-development/html-basics test     # sobe o serviço web e confere as duas páginas
./run web-development/html-basics run      # confere que elas carregam e imprime os endereços
./run --stop-services                      # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

As páginas não precisam de servidor: abra `index.html` ou `basic.html` num navegador, a partir do arquivo.
Para rodar as conferências de forma nativa, veja [o README da área](../README.pt-BR.md#nativo).

| Sistema | Requisitos | Abrir as páginas |
|---|---|---|
| Linux | um navegador | abrir `index.html` pelo gerenciador de arquivos ou pelo navegador |
| macOS | um navegador | o mesmo |
| Windows | um navegador | o mesmo |

### Exemplo

```text
$ ./run web-development/html-basics run
The pages of html-basics are served; open them in a browser:
  http://127.0.0.1:8080/web-development/html-basics/basic.html
  http://127.0.0.1:8080/web-development/html-basics/index.html
./run --stop-services stops the web service.
```

## Conceitos

- **A estrutura de uma página.** Um `head` que descreve a página e um `body` com o que ela mostra.
- **Marcação válida.** O texto grande e o riscado usam classes e `s`, e não os obsoletos `big`, `blink` e
  `strike`; o texto dentro dos títulos fica em elementos `span`, que os títulos aceitam.
- **Listas e tabelas.** Uma lista contém itens de lista, e uma tabela tem cabeçalho, corpo e rodapé, nessa
  ordem.

A explicação completa está em [HTML, CSS e formulários](../notes/html-css-and-forms.pt-BR.md).

## Testes

```sh
./run web-development/html-basics test
```

A conferência de formatação com o prettier, a validação com o html-validate e o teste das páginas, que
carrega as duas páginas e a imagem que elas mostram e compara cada uma com o seu retrato em
[../tests/expected/html-basics](../tests/expected/html-basics/). Os links para os dois outros sites são
listados e não são seguidos. Os [testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam
cada script.

## Limitações

- O texto que estava num elemento `blink` mantém a classe `blink`, sem estilo; os navegadores já tinham
  deixado de desenhar o `blink` antes de a página ser escrita.
- As imagens são o [placeholder.svg](../placeholder.svg) no lugar das fotos que a página mostrava.
- A lista ordenada do `basic.html` é um laço de piada, `do{ Wake=1; Sleep=0; }while Wake<2;`, e não código que
  roda.
