[English](testable-requirements-and-traceability.md) · **Português**

# Requisitos testáveis, rastreabilidade e casos de teste

Um requisito é útil quando alguém consegue mostrar que o sistema o atende ou não. Este texto vai de uma frase que pode
ser testada até os casos que a testam: como escrever a frase, como ligá-la ao resto, como escolher poucos valores entre
todos os que poderiam ser digitados, e como deixar um programa seguir os mesmos passos de uma pessoa. Os exemplos são do
sistema de agendamento de uma clínica veterinária.

**Antes de ler:** o que são um requisito, um caso de uso e um teste de ponta a ponta, como em [Requisitos, modelo de
dados e testes de um sistema web](requirements-data-model-and-tests.pt-BR.md). **Neste repositório:**
[veterinary-clinic-documentation](../veterinary-clinic-documentation/README.pt-BR.md), que documenta o
[veterinary-clinic](../veterinary-clinic/README.pt-BR.md).

## Um requisito que pode ser testado

Um requisito é **testável** quando existe um procedimento finito, com um resultado claro, que diz se o sistema o atende.
"O sistema é seguro" não tem nenhum. "Sem um login, a lista de agendamentos leva à página de login" tem um: abrir a
página sem um login e olhar.

### Como funciona

1. Ponha uma coisa em cada requisito. Com um "e" no meio, metade dele pode ser verdade.
2. Diga o que se vê de fora: uma página, uma mensagem, uma linha do banco. Como o código faz isso é projeto.
3. Troque cada palavra de opinião (rápido, fácil, seguro) por algo que se conta ou se compara.
4. Dê a ele um identificador que nunca muda e nunca é usado de novo, mesmo quando o requisito é abandonado. Os outros
   documentos apontam para o identificador, e assim a frase pode ser melhorada.
5. Pergunte como ele seria testado. Quando não há resposta, volte ao passo 2.

### Exemplo resolvido

| Primeira versão | O que está errado | Versão testável |
|---|---|---|
| O cadastro confere o CPF. | confere o quê, e o que acontece depois? | Um CPF sem onze dígitos, com onze dígitos iguais ou com os dígitos verificadores errados é recusado, com a mensagem "CPF inválido.". |
| O sistema é seguro. | nenhum procedimento diz sim ou não | Um funcionário só lê os relatórios dos próprios agendamentos. O login troca o identificador da sessão. (E outros, cada um sozinho.) |
| O `appointments.php` usa uma consulta preparada. | é o como, e não o quê | O que se digita nunca muda uma consulta SQL. |

### Quando o sistema já existe

Os requisitos costumam vir antes do código. Em um sistema sem documentos, eles são lidos do código, e a dificuldade é
que o código diz o que o sistema *faz*, com os seus defeitos, e não o que ele *deveria fazer*. O segundo aparece no que
o sistema promete: um item do menu, um botão, uma mensagem, um comentário, uma coluna de uma tabela. Um link para uma
página que não existe é um requisito que não é atendido. Por isso cada requisito ganha mais dois dados: a **origem**,
onde ele foi lido, e a **situação**, atendido ou não atendido.

## Rastreabilidade

**Rastreabilidade** é conseguir ir de um requisito ao que depende dele, e voltar. Seja $R$ o conjunto de requisitos e
$C$ o conjunto de casos de teste. As ligações são uma relação $T \subseteq R \times C$, em que $(r, c) \in T$ quer dizer
que o caso $c$ confere o requisito $r$. Dela saem três perguntas que um programa responde:

```math
\text{não coberto} = \{\, r \in R : \nexists\, c \in C,\ (r, c) \in T \,\}
```

```math
\text{sem motivo} = \{\, c \in C : \nexists\, r \in R,\ (r, c) \in T \,\}
```

```math
\text{atendido}(r) \iff r \text{ é coberto} \ \land\ \forall c \in C,\ (r, c) \in T \Rightarrow c \text{ passa}
```

A condição do meio da última importa. Sem ela, um requisito que ninguém testa seria atendido, porque "todos os seus
casos passam" é verdade quando não há nenhum.

### Como funciona

Escreva cada ligação uma vez, do lado em que é mais fácil mantê-la, e calcule o outro sentido. Aqui cada caso de teste e
cada caso de uso cita os seus requisitos, e a tabela é gerada.

```text
leia os requisitos R, os casos de uso U e os casos de teste C
para cada x em U e em C:
    acuse x quando ele não cita nada, ou cita algo que não está em R
para cada r em R:
    acuse r quando nenhum u em U o cita, ou nenhum c em C o cita
    acuse r quando a situação escrita não é atendido(r)
escreva a tabela a partir dos mesmos dados
```

### Exemplo resolvido

Três requisitos da clínica e os seus casos:

```mermaid
flowchart LR
    UC3["UC-03 Ver os agendamentos"] --> FR11["FR-11 Lista, do mais recente ao mais antigo"]
    UC3 --> FR12["FR-12 Só os próprios"]
    UC5["UC-05 Ler um relatório"] --> NFR5["NFR-05 Só os próprios relatórios"]
    FR11 --> TC14["TC-14 passa"]
    FR12 --> TC14
    NFR5 --> TC28["TC-28 falha"]
```

O FR-11 e o FR-12 são atendidos pelo mesmo caso. O NFR-05 é a mesma regra do FR-12, em outra página, e não é atendido: o
TC-28 entra como um funcionário e abre o relatório de outro. Quem lê só o FR-12 acha que a regra é cumprida. Quando a
consulta da lista muda, voltar do TC-14 diz quais são os dois requisitos que precisam ser olhados de novo.

### Custo

Com conjuntos, a checagem leva $O(|R| + |U| + |C| + |T|)$. A parte cara é manter as ligações verdadeiras à mão, e é por
isso que elas são escritas uma vez e a tabela vem delas.

### No código

`checkDocuments`, em [documents.js](../veterinary-clinic-documentation/scripts/documents.js), responde às duas primeiras
perguntas, e `checkResults` à terceira. `renderTraceability` escreve a tabela, e `checkResults` a compara com o arquivo,
para que uma tabela velha também falhe.

## Poucos valores que representam muitos

Um campo de onze dígitos pode ter $10^{11}$ valores, e mais quando aceita outras coisas. Ninguém tenta todos. O
**particionamento de equivalência** divide os valores em classes que o sistema tem de tratar igual, e tenta um de cada.
Quando ele trata bem um valor de uma classe, provavelmente faz o mesmo com os outros. A **análise de valor limite**
acrescenta os valores nas bordas das classes, porque uma comparação com o sinal errado (`<` no lugar de `<=`) só erra
ali.

### Como funciona

1. Para cada condição que o requisito cita, escreva a classe dos valores que a cumprem e as classes dos que não cumprem.
2. Para as classes que são aceitas, tente valores que cubram o maior número delas de uma vez.
3. Para cada classe que é recusada, tente um valor que quebre *só* essa condição. Com duas coisas erradas, uma das
   recusas esconde a outra.
4. Onde uma condição é sobre um tamanho ou uma ordem, tente os dois lados da borda.

### Exemplo resolvido

O requisito: um CPF tem onze dígitos, não todos iguais, e os dois últimos são os dígitos verificadores dos outros. Os
dígitos de $\pi$ dão uma base, 314159265, cujos dígitos verificadores são 9 e 0.

| Condição | Classe | Valor | Esperado |
|---|---|---|---|
| todas | válido | `31415926590` | aceito |
| onze dígitos | um a menos, a borda de baixo | `3141592659` | recusado |
| onze dígitos | um a mais, a borda de cima | `314159265900` | recusado |
| primeiro dígito verificador | errado, e o segundo é o que sai dele | `31415926581` | recusado |
| segundo dígito verificador | errado, e o primeiro certo | `31415926591` | recusado |
| não todos iguais | iguais, com os dígitos verificadores certos | `11111111111` | recusado |

A quarta linha mostra o passo 3. Calculado com o 8 errado, o segundo dígito verificador é 1. Com o 0 do CPF válido, os
dois dígitos estariam errados, e um programa que esquece de conferir o primeiro ainda recusaria o valor.

A última linha também o mostra. O `12345678900` também seria recusado, mas pelos dígitos verificadores, e a condição dos
dígitos iguais não seria tentada. Onze 1s passam na conta, como mostra [o texto sobre os dígitos
verificadores](requirements-data-model-and-tests.pt-BR.md#um-dígito-verificador-o-cpf), e por isso só aquela condição
pode recusá-los.

Um valor digitado ao acaso é um jeito ruim de achar a classe válida: para cada uma das $10^9$ bases só um dos 100 finais
está certo, e assim um valor de onze dígitos em cem passa.

### O que isto não dá

Uma classe é um palpite sobre o código. Se o código tem um caso especial que o requisito não cita, nenhum valor das
classes o mostra. É por isso que esses valores vêm junto com uma leitura do código, ou com uma medida de quais linhas
rodaram.

## Casos de teste que também são um programa

Um caso de teste escrito tem um começo, passos, e o que esperar depois deles. Uma pessoa consegue segui-lo, e pessoas se
cansam. Um teste automático não se cansa, mas quem não lê o código não sabe o que ele confere, e o documento ao lado
dele envelhece. Em uma **especificação executável**, o documento é o teste: um programa lê os mesmos passos.

### Como funciona

1. Escolha um conjunto pequeno de frases, cada uma com um só significado. `Aperte o botão "{name}".` é um **modelo**: o
   que está entre chaves muda, e o resto não.
2. Transforme cada modelo em uma expressão regular. A parte fixa casa com ela mesma, e cada valor vai até a marca que o
   fecha.
3. Para ler um passo, tente os modelos. O que casa dá o tipo do passo e os valores.
4. Faça o que o tipo diz. Recuse um passo que nenhum modelo lê: pulá-lo faria um caso passar sem conferir.

```mermaid
flowchart LR
    S["Aperte o botão &quot;13&quot;."] --> M{"qual modelo?"}
    M -- "press, name = 13" --> B["ache o botão com este nome<br/>e clique nele no navegador"]
    M -- "nenhum" --> E["pare, e mostre as frases<br/>que existem"]
```

Para duas línguas há dois modelos para cada tipo. Os passos de um caso são então os mesmos em inglês e em português
quando as listas de tipos e valores são iguais, e ninguém precisa comparar a prosa.

### Exemplo resolvido

```text
2. Aperte o botão "13".
   - Abre a página `report.php`, com o título "Atendimento".
```

A primeira linha vira `{ kind: "press", values: { name: "13" } }`, e a segunda
`{ kind: "isPage", check: true, values: { page: "report.php", title: "Atendimento" } }`. O executor clica, espera a
página que vem, se alguma vier, e compara o endereço e o título dela. A página ainda é a `appointments.php`, e por isso
o caso falha nesta conferência, e o relatório tem as duas coisas: o que era esperado e o que havia lá.

### Uma falha que é esperada

Alguns casos falham porque o sistema não atende o requisito, e o sistema não vai ser mudado agora. Apagá-los esconde o
problema. Deixar o teste inteiro falhando esconde o próximo. A saída é gravar o resultado de cada caso e comparar a
próxima execução com a gravação:

| Gravado | Agora | O teste | Por quê |
|---|---|---|---|
| passa | passa | passa | nada mudou |
| passa | falha | **falha** | algo quebrou |
| falha | falha | passa | o defeito é conhecido |
| falha | passa | **falha** | o defeito foi consertado, e os documentos ainda dizem que ele está lá |

A gravação também diz de qual versão do código ela é. Um resumo criptográfico dos arquivos faz isso: quando um byte do
código muda, o resumo muda, e os resultados velhos deixam de ser aceitos.

### Como confiar em um caso que falha

Um caso pode falhar por um erro dele mesmo: o nome errado de um botão, ou uma página que não terminou de carregar. Para
saber, conserte o defeito em uma cópia do sistema e rode o caso nela. Se ele passa, a falha era do sistema. O contrário
também tem de ser tentado: uma conferência como "toda imagem carrega" é verdade em uma página sem imagens, então rode os
casos em uma página vazia e veja se algum passa.

### No código

O [phrases.js](../veterinary-clinic-documentation/scripts/phrases.js) tem os modelos e o `readPhrase`. O
[visitor.js](../veterinary-clinic-documentation/scripts/visitor.js) tem um método para cada tipo, e o `runCase`, que
para na primeira conferência que não é verdade. O `codeDigest`, em
[documents.js](../veterinary-clinic-documentation/scripts/documents.js), faz o resumo.

## Erros comuns

- Escrever como requisito o que o código faz, com os seus defeitos. Aí todo teste passa, e o documento diz que os
  defeitos estão certos.
- Contar requisitos cobertos como se fosse qualidade. Um caso que cita um requisito e não confere quase nada o cobre.
- Duas coisas erradas em um valor inválido: só uma das recusas é tentada.
- Conferir só que algo *não* está na página. Uma página vazia passa.
- Dar um identificador de novo a outro requisito. Os resultados e os commits antigos passam a falar de outra coisa.
- Deixar um caso usar o que o anterior deixou. Sozinho, ou em outra ordem, ele falha.

## Confira

1. "A lista mostra os agendamentos rápido" é testável? Escreva uma versão que seja.
2. Um requisito não tem caso de teste, e uma ferramenta diz que ele é atendido. Que parte da definição foi esquecida?
3. A duração de um agendamento seria de 15 a 120 minutos. Que valores você tentaria, e por que cada um?
4. Siga o TC-28 à mão, como diz o [plano de teste](../veterinary-clinic-documentation/docs/test-plan.pt-BR.md). Que
   linha do `report.php` teria de mudar para ele passar? O que
   `./run software-engineering/veterinary-clinic-documentation test` diria depois da mudança, e que arquivos você teria
   de atualizar?
5. Mude um valor em uma das línguas de `docs/test-cases.md` e rode `node scripts/check.js`. O que ele acha?

## Referências

- PRESSMAN, R. S. Engenharia de software: uma abordagem profissional. 7. ed. AMGH, 2011. Engenharia de requisitos, e as
  técnicas para projetar casos de teste.
- SOMMERVILLE, I. Engenharia de software. 8. ed. Pearson Prentice Hall, 2007. Requisitos, a validação e a gestão deles,
  e teste de software.
- WAZLAWICK, R. S. Engenharia de software: conceitos e práticas. Elsevier, 2013. Requisitos, casos de uso e teste, em um
  livro mais curto.

As entradas estão nas [referências de engenharia de software](../../docs/references/software-engineering.md).
