[English](test-plan.md) · **Português**

# Plano de teste

Como os [casos de teste](test-cases.pt-BR.md) mostram quais [requisitos](requirements.pt-BR.md) o [sistema de
agendamento](../../veterinary-clinic/README.pt-BR.md) atende, em que eles rodam, e como uma pessoa ou um programa os
segue.

## Objetivo

Cada requisito ganha uma resposta, *atendido* ou *não atendido*, que qualquer pessoa pode obter de novo seguindo os
mesmos passos. Um caso que falha é um resultado do teste e não um problema dele: o sistema é testado como é, e nada nele
muda aqui.

## O que é testado

| Parte | Casos | Nível |
|---|---|---|
| cadastro, login e saída | TC-01 a TC-12, TC-24 e TC-25 | sistema: as páginas e o banco juntos |
| lista de agendamentos e relatório | TC-13 a TC-15, TC-18 a TC-21 e TC-23 | sistema |
| regras que o banco guarda | TC-17 e TC-22 | integração: comandos SQL contra o esquema |
| quem pode abrir o quê | TC-26 a TC-28 | sistema |
| idioma, imagens e rótulos | TC-29 a TC-32 | sistema |

O que não é testado:

- `consultation.php`, que é um layout com textos de exemplo e não tem uma regra para conferir.
- A aparência das páginas. O Bootstrap vem de outro site, e a execução automática passa sem ele.
- A rapidez das páginas, e quantas pessoas podem usá-las ao mesmo tempo.
- Outros navegadores. A execução automática usa o Chromium.
- As funções sozinhas. O estilo e a sintaxe são conferidos pelos
  [testes do sistema](../../veterinary-clinic/README.pt-BR.md#testes), que também gravam o que cada página mostra.

## Como os casos foram escolhidos

- **Pelo menos um caso para cada requisito.** A [tabela de rastreabilidade](traceability.pt-BR.md) mostra quais, e um
  script falha quando um requisito não tem nenhum.
- **Classes de equivalência.** Os valores de um campo são divididos em grupos que o sistema trata do mesmo jeito, e um
  valor de cada grupo é tentado. Para o CPF dos casos TC-01 a TC-04:

  | Classe | Valor | Esperado |
  |---|---|---|
  | onze dígitos com os dígitos verificadores certos | `31415926590` | aceito |
  | o mesmo, com espaços e um sinal | `271 828 182 - 05` | aceito, como `27182818205` |
  | dez dígitos | `3141592659` | recusado |
  | doze dígitos | `314159265900` | recusado |
  | o primeiro dígito verificador está errado, e o segundo é o que sai dele | `31415926581` | recusado |
  | o segundo dígito verificador está errado, e o primeiro está certo | `31415926591` | recusado |
  | onze dígitos iguais, com os dígitos verificadores certos | `11111111111` | recusado |
  | um que um usuário já tem | `31415926590`, de novo | recusado |

- **Valores de fronteira.** Dez e doze dígitos são os vizinhos de onze, onde aparece uma comparação com o sinal errado.
- **O caminho por fora.** Para cada coisa que uma pessoa não pode fazer, um caso tenta: abrir uma página sem login,
  pedir o relatório de outra pessoa, digitar SQL em um campo.
- **Uma coisa de cada vez.** No TC-17, cada comando é o que o TC-15 mostra que funciona, com um valor trocado. Assim, a
  recusa vem desse valor.

## Ambiente

| Parte | O que é usado |
|---|---|
| Sistema | a pasta `software-engineering/veterinary-clinic`, servida pelo serviço `web` do repositório, com Apache e PHP |
| Banco | MariaDB, no serviço `web-db`, carregado com `database.sql`, `sample-data.sql` e a senha `local-only` para todos |
| Navegador | Chromium na execução automática; qualquer um recente à mão, em uma janela de pelo menos 800 pixels de largura, para o menu ficar aberto |

As pessoas e os animais são inventados. Os CPFs dos casos são os dígitos de $\pi$ e de $e$ com os seus dígitos
verificadores, e os dos dados de exemplo têm de um a três dígitos.

### Começo de cada caso

Um banco novo com os dados de exemplo, e um navegador sem o cookie do sistema. Um caso não depende de outro, e pode
rodar sozinho ou em qualquer ordem.

## Como seguir um caso à mão

1. Carregue o banco e suba o sistema. É também assim que se volta ao começo antes do caso seguinte:

   ```sh
   ./run software-engineering/veterinary-clinic run
   ```

2. Abra uma janela anônima do navegador em <http://127.0.0.1:8080/software-engineering/veterinary-clinic/>, e uma nova
   para cada caso. As páginas que os casos citam estão nesta pasta.
3. Siga os passos numerados, em ordem, e olhe o que dizem as linhas embaixo de cada passo.
4. O caso passa quando todas são verdade. Na primeira que não for, o caso falha: anote qual foi, e o que havia no lugar.

Alguns passos precisam de mais do que apertar um botão:

| Passo | Como fazer |
|---|---|
| Entre como `x` | abra `login.php`, preencha "Email" com `x` e "Senha" com `local-only`, e aperte "Entrar" |
| Cadastre `n`, com o CPF `c`, o e-mail `e` e as senhas `p` e `q` | abra `register.php`, preencha "Nome Completo" com `n`, "CPF" com `c`, "Celular" com `12345`, "Data de nascimento" com 3 de fevereiro de 2001, "Email" com `e`, "Senha" com `p` e "Confirmar senha" com `q`, e aperte "Confirmar cadastro" |
| Preencha uma data | do jeito do navegador: `2001-02-03` é o ano, o mês e o dia |
| Rode no banco | em `./run software-engineering/veterinary-clinic shell`, abra `mariadb -h web-db -u study -p study`, com a senha local de [containers/README.pt-BR.md](../../../containers/README.pt-BR.md), digite o comando e um ponto e vírgula. Uma resposta de um caso tem as colunas separadas por uma barra vertical |
| Envie `campo=valor` para `página` | envie um formulário que a página não tem, com as linhas abaixo no console do navegador |
| Copie o valor do cookie | nas ferramentas de desenvolvimento, no armazenamento do site |
| A página declara o idioma, todo campo está ligado ao seu rótulo | nas ferramentas de desenvolvimento, o atributo `lang` de `html`; e aperte cada rótulo, que tem de levar o cursor ao seu campo |

```js
const f = document.body.appendChild(document.createElement("form"));
Object.assign(f, { method: "post", action: "appointments.php" }).append(
  Object.assign(document.createElement("input"), { name: "btn-report", value: "13" }),
);
f.submit();
```

## Como a execução automática os segue

O [executor](../scripts/run-cases.js) lê os passos de [test-cases.pt-BR.md](test-cases.pt-BR.md) ou da versão em inglês,
e não tem uma lista própria. Ele só entende as frases de [phrases.js](../scripts/phrases.js), e para quando um caso diz
outra coisa. Ele acha um campo pelo rótulo e um botão pelo nome, como uma pessoa.

```sh
./run software-engineering/veterinary-clinic-documentation run --language pt                  # todos os casos
./run software-engineering/veterinary-clinic-documentation run --language pt TC-18 TC-24      # dois deles, passo a passo
```

## Os resultados e o que se faz com eles

- O resultado de uma execução está em [results.pt-BR.md](results.pt-BR.md), com a data, o commit e um resumo do código
  em que ela rodou. O executor grava o arquivo com `--record`.
- A situação de cada requisito é escrita por uma pessoa em [requirements.pt-BR.md](requirements.pt-BR.md), e a checagem
  falha quando ela não é o que os resultados dizem.
- `test` roda todos os casos de novo e compara. Ele falha quando um caso que passava falha, e também quando um que
  falhava passa: aí o sistema melhorou, e os documentos têm de dizer isso.
- Quando o código muda, o resumo muda e a checagem pede uma nova gravação.

Para gravar uma execução depois de uma mudança que é de propósito, da raiz do repositório:

```sh
git log -1 --format=%h -- software-engineering/veterinary-clinic ':!*.md'
./run software-engineering/veterinary-clinic-documentation run --record <o commit acima>
./run software-engineering/veterinary-clinic-documentation test
```

## O que pode dar errado

| Risco | O que se faz |
|---|---|
| Um caso falha por causa do caso anterior | cada um começa de um banco novo e sem cookies |
| Um caso passa porque a página está vazia | uma conferência de que algo não está lá vem com uma do que está |
| Os casos em inglês e em português se separam | um script compara os passos pelo significado e pelos valores |
| Um documento diz que um requisito é atendido quando não é | as situações são comparadas com os resultados, e os resultados com uma nova execução |
| A execução depende da internet | os endereços do Bootstrap são bloqueados |
