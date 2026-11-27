[English](README.md) · **Português**

# Página pessoal

Uma página pessoal em HTML: informações gerais ao lado de uma foto, uma tabela de trabalhos com o assunto e
a descrição de cada um, e uma lista de interesses. O texto está em português. A
[landing page](../landing-page/README.pt-BR.md) é a mesma página com mais uma lista.

| | |
|---|---|
| Área | [Desenvolvimento web](../README.pt-BR.md) |
| Linguagem e ferramentas | HTML e CSS; prettier e html-validate |
| Roda em | `node`, com o serviço `web` |

## O que pede

- Escrever uma página sobre si mesmo: informações gerais, os trabalhos feitos até então numa tabela e uma
  lista de interesses.

## Conteúdo

| Arquivo | O que mostra |
|---|---|
| [personal-page.html](personal-page.html) | "Informações gerais" com um nome, um telefone de contato escrito com zeros e a formação, uma foto, a tabela "Trabalhos" com sete trabalhos e a lista "Interesses" |

A página guarda o seu estilo num elemento `style` no `head`: as classes `size-2`, `size-3` e `size-4` dão aos
blocos o tamanho e o peso de títulos, e `centered`, `right` e `tenth` posicionam o texto e a foto.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run web-development/personal-page test     # sobe o serviço web e confere a página
./run web-development/personal-page run      # confere que ela carrega e imprime o endereço
./run --stop-services                        # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

A página não precisa de servidor: abra `personal-page.html` num navegador, a partir do arquivo. Para rodar
as conferências de forma nativa, veja [o README da área](../README.pt-BR.md#nativo).

| Sistema | Requisitos | Abrir a página |
|---|---|---|
| Linux | um navegador | abrir `personal-page.html` pelo gerenciador de arquivos ou pelo navegador |
| macOS | um navegador | o mesmo |
| Windows | um navegador | o mesmo |

### Exemplo

```text
$ ./run web-development/personal-page run
The pages of personal-page are served; open them in a browser:
  http://127.0.0.1:8080/web-development/personal-page/personal-page.html
./run --stop-services stops the web service.
```

## Conceitos

- **Estrutura e apresentação.** A página usava títulos para ter texto grande e em negrito; agora usa blocos
  com classes que mantêm essa aparência, já que um título não pode conter uma figura, uma tabela ou uma lista.
- **Tabelas.** A tabela tem cabeçalho, corpo e um rodapé vazio, nessa ordem.

A explicação completa está em [HTML, CSS e formulários](../notes/html-css-and-forms.pt-BR.md), com esta
página como exemplo resolvido.

## Testes

```sh
./run web-development/personal-page test
```

A conferência de formatação com o prettier, a validação com o html-validate e o teste das páginas, que
carrega a página e a sua foto e a compara com o seu retrato em
[../tests/expected/personal-page](../tests/expected/personal-page/). O link para outro site é listado e não é
seguido. Os [testes compartilhados](../README.pt-BR.md#testes-compartilhados) explicam cada script.

## Limitações

- A foto é o [placeholder.svg](../placeholder.svg) no lugar da que a página mostrava, e o telefone de contato
  está escrito com zeros.
- O cabeçalho da tabela ocupa seis colunas, enquanto as linhas têm três.
