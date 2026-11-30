[English](README.md) · **Português**

# Engenharia de software e gestão de projetos

Um sistema de agendamento para uma clínica veterinária, de 2019: páginas em PHP sobre um banco MariaDB, em
que clientes se cadastram e funcionários veem os seus agendamentos e relatórios. O texto das páginas e as
linhas de exemplo estão em português; os nomes de arquivo, o esquema e os comentários estão em inglês. A
pasta abaixo é um trabalho, com o seu README, os seus testes e um comando que o carrega com dados de
exemplo fictícios.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [veterinary-clinic](veterinary-clinic/README.pt-BR.md) | um sistema web em PHP e MariaDB: cadastro com conferência do CPF, login com hash de senha e sessões, os agendamentos e relatórios de um funcionário, e um esquema relacional com chaves estrangeiras | `node`, com o serviço `web` |

Da raiz do repositório:

```sh
./run software-engineering/veterinary-clinic test    # sobe o serviço web, confere o estilo e roda os testes gravados e de ponta a ponta
./run software-engineering/veterinary-clinic run     # carrega o banco com os dados de exemplo e mostra o endereço da página de login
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

Os livros e manuais estão nas [referências de engenharia de software](../docs/references/software-engineering.md).
