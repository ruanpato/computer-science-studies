[English](README.md) · **Português**

# Engenharia de software e gestão de projetos

Um sistema de agendamento para uma clínica veterinária, de 2019: páginas em PHP sobre um banco MariaDB, em
que clientes se cadastram e funcionários veem os seus agendamentos e relatórios. O texto das páginas e as
linhas de exemplo estão em português; os nomes de arquivo, o esquema e os comentários estão em inglês. Cada
pasta abaixo é um trabalho, com o seu README e os seus testes. A segunda documenta a primeira e a testa
contra os requisitos dela. A terceira é um estudo de caso de um projeto em equipe feito com Scrum, também de
2019.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [veterinary-clinic](veterinary-clinic/README.pt-BR.md) | um sistema web em PHP e MariaDB: cadastro com conferência do CPF, login com hash de senha e sessões, os agendamentos e relatórios de um funcionário, e um esquema relacional com chaves estrangeiras | `node`, com o serviço `web` |
| [veterinary-clinic-documentation](veterinary-clinic-documentation/README.pt-BR.md) | os documentos desse sistema em texto ao lado do código: requisitos com identificadores, casos de uso, um plano de teste, e casos de teste que uma pessoa e um navegador seguem pelas mesmas frases, com os resultados gravados e uma tabela de rastreabilidade | `node`, com o serviço `web` |
| [scrum-case-study](scrum-case-study/README.pt-BR.md) | o relato de um projeto em equipe de 2019 feito com Scrum: visão, papéis, backlog, sprints, revisão e retrospectiva, com as estimativas contra o tempo real e um burndown que ficou parado e caiu de uma vez | `python` |

Da raiz do repositório:

```sh
./run software-engineering/veterinary-clinic test    # sobe o serviço web, confere o estilo e roda os testes gravados e de ponta a ponta
./run software-engineering/veterinary-clinic run     # carrega o banco com os dados de exemplo e mostra o endereço da página de login
./run software-engineering/veterinary-clinic-documentation test    # confere os documentos e roda todos os casos de teste no sistema
./run software-engineering/veterinary-clinic-documentation demo    # segue um requisito da sua frase até o navegador
./run software-engineering/scrum-case-study test     # confere o estudo de caso contra os dados dele
./run --stop-services                                # para o serviço no fim
```

Enquanto o serviço `web` roda, a página de login fica em
<http://127.0.0.1:8080/software-engineering/veterinary-clinic/login.php>, só nesta máquina; os
funcionários `teste` e `corujinha` entram com a senha `local-only`. No PowerShell do Windows, use
`.\run.ps1` com os mesmos argumentos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Requisitos, modelo de dados e testes de um sistema web](notes/requirements-data-model-and-tests.pt-BR.md) | casos de uso, a passagem de um modelo conceitual para tabelas e a redundância que ela pode esconder, sessões, hashes de senha e consultas com valores vinculados, os dígitos verificadores do CPF, e testes em três níveis ligados aos casos de uso |
| [Requisitos testáveis, rastreabilidade e casos de teste](notes/testable-requirements-and-traceability.pt-BR.md) | como escrever um requisito que pode ser testado, como ligá-lo a casos de uso e casos de teste e achar o que falta, classes de equivalência e valores de fronteira, e casos de teste que um programa lê do documento |
| [Scrum, estimativas e burndown](notes/scrum.pt-BR.md) | as peças do Scrum e o que mudou entre os guias de 2017 e de 2020, a definição de pronto, o *planning poker*, o erro com sinal e o absoluto das estimativas, e a fila de revisão que o burndown não vê |

Os livros e manuais estão nas [referências de engenharia de software](../docs/references/software-engineering.md).
