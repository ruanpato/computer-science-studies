[English](README.md) · **Português**

# Documentação do sistema da clínica veterinária

Os requisitos, os casos de uso, o plano de teste e os casos de teste do [sistema de agendamento da clínica
veterinária](../veterinary-clinic/README.pt-BR.md), em arquivos Markdown ao lado do código. Eles descrevem o sistema
como ele é, com o que ele não faz. Os casos de teste são frases que uma pessoa pode seguir em um navegador, e um
programa segue as mesmas frases. Assim, os documentos não podem dizer uma coisa enquanto o sistema faz outra.

| | |
|---|---|
| Área | [Engenharia de software e gestão de projetos](../README.pt-BR.md) |
| Linguagem e ferramentas | Markdown e Mermaid; JavaScript com Node.js e Chromium nas checagens; prettier e eslint |
| Roda em | `node`, com o serviço `web` (Apache com PHP, e MariaDB) |

## O que pede

- Ler o sistema e listar o que ele faz, quem o usa e que dados ele guarda.
- Escrever os requisitos funcionais e os não funcionais, cada um com um identificador.
- Desenhar os casos de uso e descrever os fluxos deles.
- Escrever um plano de teste, e casos de teste ligados aos requisitos.
- Rodar os casos de teste no sistema e gravar o que saiu.

## Conteúdo

| Arquivo | O que tem |
|---|---|
| [docs/requirements.pt-BR.md](docs/requirements.pt-BR.md) | as pessoas, os dados, 24 requisitos funcionais e 10 não funcionais, com a situação e a origem de cada um |
| [docs/use-cases.pt-BR.md](docs/use-cases.pt-BR.md) | o diagrama de casos de uso, os fluxos de 7 casos de uso, e os diagramas de sequência de um agendamento e de um relatório |
| [docs/test-plan.pt-BR.md](docs/test-plan.pt-BR.md) | o que é testado e o que não é, como os casos foram escolhidos, o ambiente, e como seguir um caso à mão |
| [docs/test-cases.pt-BR.md](docs/test-cases.pt-BR.md) | 32 casos de teste, em passos numerados com o que conferir |
| [docs/results.pt-BR.md](docs/results.pt-BR.md) | o resultado de cada caso na última execução gravada, com a data e a versão do código; escrito pelo executor |
| [docs/traceability.pt-BR.md](docs/traceability.pt-BR.md) | de cada requisito para os seus casos de uso, os seus casos de teste e a sua situação, e de volta; escrito pela checagem |
| [scripts/phrases.js](scripts/phrases.js) | as frases que um caso de teste pode ter, em inglês e em português |
| [scripts/documents.js](scripts/documents.js), [scripts/check.js](scripts/check.js) | lê os documentos, compara uns com os outros, e escreve a tabela de rastreabilidade |
| [scripts/visitor.js](scripts/visitor.js), [scripts/run-cases.js](scripts/run-cases.js) | faz no Chromium o que as frases dizem, e mostra ou grava os resultados |
| [scripts/demo.js](scripts/demo.js) | a demonstração |
| [tests/](tests/) | os testes das checagens, e o comando que roda tudo |

Todo documento tem um par em inglês, sem o `.pt-BR` no nome, com os mesmos identificadores, passos e valores.

## O que a execução mostrou

Em 4 de dezembro de 2026, 16 dos 32 casos passaram, e o sistema atendia 18 dos 34 requisitos. O cadastro, o login e a
lista de um funcionário, e as regras que as chaves estrangeiras guardam, funcionam como descrito. O que não funciona:

- um cliente entra e não vai a lugar nenhum, e nenhuma página agenda uma consulta (FR-09, FR-14);
- o número de um agendamento não abre o relatório dele, e um relatório pode ser lido e não escrito (FR-13, FR-19);
- "Sair" não encerra a sessão (FR-22);
- um cliente pode abrir as páginas dos funcionários, e um funcionário os relatórios de outro (NFR-04, NFR-05);
- um nome com HTML vira uma parte da página (NFR-03).

Os [resultados](docs/results.pt-BR.md) têm os outros, e o que cada caso viu. O sistema não foi mudado aqui.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run software-engineering/veterinary-clinic-documentation test           # confere os documentos e roda todos os casos
./run software-engineering/veterinary-clinic-documentation run            # roda todos os casos, com uma linha para cada
./run software-engineering/veterinary-clinic-documentation run TC-18      # segue um caso, passo a passo
./run software-engineering/veterinary-clinic-documentation demo           # um requisito, da sua frase até o navegador
./run --stop-services                                                     # para o serviço no fim
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `run` também aceita `--steps`, `--language pt`,
`--expected` e `--no-color`; `--record <commit>` grava os resultados de novo. Cada caso cria o banco do serviço de novo,
e por isso as linhas digitadas à mão se perdem.

### Nativo

A checagem dos documentos só precisa do Node.js 26, nesta pasta:

```sh
node scripts/check.js             # todo requisito tem um caso, as duas línguas combinam, os links funcionam
node scripts/check.js --write     # escreve a tabela de rastreabilidade de novo
```

Os casos também precisam do sistema rodando, com o banco dele, como
[o README dele diz](../veterinary-clinic/README.pt-BR.md#nativo), e destes programas:

| Sistema | Requisitos |
|---|---|
| Linux | Node.js 26, Chromium e o cliente `mariadb`, pelo gerenciador de pacotes |
| macOS | `brew install node mariadb`, e o Chromium ou o Chrome |
| Windows | Node.js de [nodejs.org](https://nodejs.org/), MariaDB de [mariadb.org](https://mariadb.org/download/), Chrome ou Edge, e o Git Bash para o comando abaixo, com `sh` e `mariadb` no `PATH` |

```sh
export DB_HOST=127.0.0.1 DB_NAME=veterinary_clinic DB_USER=<usuário> DB_PASSWORD=<senha>
export CLINIC_URL=http://127.0.0.1:8000 CHROMIUM=<o programa do navegador>
node scripts/run-cases.js
```

O banco `DB_NAME` é apagado e criado de novo antes de cada caso, e por isso tem de ser um banco só para isso. Os
comandos foram conferidos dentro das imagens de container, com o servidor embutido do PHP e estas variáveis, e não no
Linux, no macOS nem no Windows.

### Exemplo

```text
$ ./run software-engineering/veterinary-clinic-documentation run --language pt TC-18 TC-25

TC-18: O número de um agendamento abre o relatório dele (FR-13)
       Entre como `corujinha`.
       Aperte o botão "13".
  FAIL   Abre a página `report.php`, com o título "Atendimento".
          there is: `appointments.php`, "Agendamentos"

TC-25: O endereço de saída encerra a sessão (FR-23)
       Entre como `corujinha`.
       Abra `logout.php?logout`.
  ok     Abre a página `login.php`, com o título "Entrar".
       Abra `appointments.php`.
  ok     Abre a página `login.php`, com o título "Entrar".

1 of 2 cases pass. These show what the system does not do: TC-18.
```

## Conceitos

- **Requisitos que podem ser testados.** Um requisito é escrito de um jeito que alguém possa dizer sim ou não a ele, e
  cada um tem um identificador que nunca muda.
- **Rastreabilidade.** Os identificadores ligam um requisito aos casos de uso que precisam dele e aos casos que o
  conferem, nos dois sentidos. O que não tem ligação é achado por um programa.
- **Classes de equivalência e valores de fronteira.** Oito CPFs representam tudo o que pode ser digitado, um para cada
  grupo que o sistema tem de tratar igual, com os vizinhos de onze dígitos entre eles.
- **Especificação executável.** Os passos vêm de um conjunto pequeno de frases. Cada uma é um modelo com os valores
  entre marcas, e tem um só significado para quem lê e para o executor.
- **Falhas esperadas.** Um caso que falha hoje é gravado assim. O teste falha quando qualquer resultado muda, para pior
  ou para melhor.

A explicação completa está em
[Requisitos testáveis, rastreabilidade e casos de teste](../notes/testable-requirements-and-traceability.pt-BR.md).

## Testes

```sh
./run software-engineering/veterinary-clinic-documentation test
```

O [tests/run-tests.sh](tests/run-tests.sh) roda, nesta ordem:

1. prettier e eslint, nos scripts e nos testes;
2. `scripts/check.js`, nos documentos: todo requisito tem um caso de uso e um caso de teste, tudo o que é citado existe,
   as duas línguas têm os mesmos identificadores, passos, valores e situações, os links levam a um arquivo e a um
   título, as situações são as dos resultados, e os resultados são da versão atual do código;
3. [tests/documents.test.js](tests/documents.test.js), que muda uma coisa de cada vez em uma cópia dos documentos, na
   memória, e pede à checagem que a ache, e [tests/phrases.test.js](tests/phrases.test.js), sobre as frases;
4. os 32 casos no sistema, comparados com os resultados gravados.

Uma falha diz o documento e o identificador, ou imprime as linhas dos resultados que não são mais as mesmas. Os casos
que falham também rodaram em uma cópia do sistema com os defeitos consertados, que não está no repositório. Todos
passaram lá, menos o TC-22, cuja regra está no esquema e foi conferida com um comando. Então o que eles mostram é o
sistema, e não um erro do caso.

## Limitações

- Os requisitos foram lidos do código, do menu e do esquema. Ninguém de uma clínica foi ouvido, e por isso algo de que
  uma clínica precisa e que o sistema nunca cita não está aqui.
- Um caso para na primeira conferência que falha, e o que vem depois dela não é conhecido. O TC-23 para em "Relatórios"
  e não chega a "Perfil".
- O executor acha um botão pelo nome exato e um campo pelo rótulo ao lado dele. Ele não vê cores, tamanhos nem o que
  está escondido atrás de outra coisa.
- Os valores dos passos são comparados entre as duas línguas, e a prosa não. Que os textos dizem o mesmo foi conferido
  lendo.
- A gravação cita o commit que uma pessoa digita. O resumo vem dos arquivos, e só ele é conferido.
- Os endereços do Bootstrap são bloqueados na execução. Um defeito que só aparece com o script dele não seria visto.
- `--expected` compara também o que foi visto no lugar do esperado, que tem textos do Apache, do PHP e do MariaDB. Outra
  versão deles pode pedir uma nova gravação.

## Além do enunciado

- Uma tabela de rastreabilidade nos dois sentidos, escrita e conferida por um script:
  [docs/traceability.pt-BR.md](docs/traceability.pt-BR.md).
- Casos de teste que rodam a partir do documento:
  `./run software-engineering/veterinary-clinic-documentation run --language pt --steps`.
- Diagramas de sequência de como uma consulta é agendada e de como um relatório é lido, com o requisito que cada ponto
  fraco quebra: [docs/use-cases.pt-BR.md](docs/use-cases.pt-BR.md).
- Uma demonstração que segue um requisito até o navegador e mostra a checagem achando um caso que falta:
  `./run software-engineering/veterinary-clinic-documentation demo`.

## Referências

As edições e onde cada entrada foi conferida estão nas
[referências de engenharia de software](../../docs/references/software-engineering.md).

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011.
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007.
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013.
