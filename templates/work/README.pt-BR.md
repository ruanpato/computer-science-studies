[English](README.md) · **Português**

<!--
Modelo do README de um trabalho. Troque cada {{campo}} e apague estes comentários.
Mantenha as seções nesta ordem. Tire "Além do enunciado" e "Créditos" quando não se aplicarem.
Regras: diga o que o trabalho pede com as suas palavras (nunca copie o texto de um enunciado); não fale de
nota, prova, semestre ou turma; cite pessoas só em "Créditos", de forma neutra.
O conteúdo é o mesmo do README.md, seção por seção.
-->

# {{Título do trabalho}}

{{Duas ou três frases: o que é, o que faz e o que dá para aprender com ele.}}

| | |
|---|---|
| Área | [{{Nome da área}}]({{link relativo para o README.pt-BR.md da área}}) |
| Linguagem e ferramentas | {{por exemplo: C99, Make}} |
| Roda em | `{{imagem da toolchain, por exemplo: c-cpp}}`{{, mais os serviços de que precisa, se houver}} |

## O que pede

<!-- Em trabalho de disciplina: o que o trabalho pede, nas palavras deste README. Em estudo: a pergunta que ele responde. -->

{{Uma descrição curta do problema, seguida dos requisitos em lista.}}

- {{requisito}}
- {{requisito}}

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução]({{link relativo para docs/running.pt-BR.md}}) explica a preparação da primeira vez):

```sh
./run {{caminho/do/trabalho}} test     # compila e roda os testes
./run {{caminho/do/trabalho}} run      # roda o programa
./run {{caminho/do/trabalho}} demo     # roda uma sessão roteirizada, sem entrada
./run {{caminho/do/trabalho}} shell    # abre um terminal na mesma imagem
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | {{pacotes}} | `{{comando}}` |
| macOS | {{pacotes}} | `{{comando}}` |
| Windows | {{pacotes}} | `{{comando}}` |

### Exemplo

```text
{{Uma sessão curta e real: o comando e o que ele imprime.}}
```

## Conceitos

{{Um resumo das ideias que o trabalho usa: cada algoritmo ou estrutura em duas ou três frases, com a
complexidade quando ela importa. Fórmulas em LaTeX e diagramas em Mermaid.}}

A explicação completa está em [{{título da nota de conceitos}}]({{link relativo para a nota}}).

## Testes

{{O que os testes cobrem, como estão organizados e como ler uma falha.}}

```sh
./run {{caminho/do/trabalho}} test
```

## Limitações

- {{O que não faz, defeitos conhecidos, entradas que não trata.}}

## Além do enunciado

<!-- Só quando o trabalho vai além do que foi pedido. Um item por acréscimo: o que é e como experimentar. -->

- {{acréscimo}}: {{como experimentar}}

## Créditos

<!-- Só em trabalho em grupo. Uma lista neutra de quem participou; nenhum comentário sobre quem fez o quê. -->

- {{Nome}}

## Referências

<!-- Só entradas conferidas (ISBN ou DOI) e que estão nas referências da área. -->

- {{Autor. Título. Edição, editora, ano.}} Veja as [referências de {{área}}]({{link relativo para docs/references/<área>.md}}).
