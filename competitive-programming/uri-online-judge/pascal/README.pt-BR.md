[English](README.md) · **Português**

# Soluções do URI Online Judge em Free Pascal

17 soluções em Free Pascal para problemas do URI Online Judge, hoje beecrowd, escritas no treino para
competições de programação. Cada arquivo tem o nome do número do seu problema, e um script compila cada
solução e a roda nas entradas guardadas ao lado.

| | |
|---|---|
| Área | [Programação competitiva](../../README.pt-BR.md) |
| Linguagem e ferramentas | Free Pascal, Make |
| Roda em | `c-cpp` |

## O que pede

Um problema de juiz online descreve uma tarefa, o formato da entrada e o formato exato da saída. O juiz roda a
solução em entradas que mantém escondidas e a aceita quando cada saída é a esperada, byte a byte. O texto de
cada problema está no site do juiz, ligado ao número dele na tabela abaixo.

- Ler a entrada no formato que o problema dá, que pode ser um caso, uma contagem de casos ou casos até o fim
  da entrada.
- Imprimir exatamente o que o problema pede, com as palavras, os espaços e o número de casas decimais dele.
- Responder dentro do limite de tempo do juiz.

### Arquivos

- `<problema>.pas`: a solução do problema com aquele número.
- `in/<problema>in<n>`: uma entrada do problema, numerada a partir de 0.
- `out/<problema>out<n>`: a saída gravada para a entrada de mesmo número. Um problema que não lê nada tem
  saída e não tem entrada.

O número é o que o juiz dá ao problema, então o mesmo problema tem o mesmo número em todas as linguagens dos
[trabalhos do URI Online Judge](../README.pt-BR.md) e no [índice de
técnicas](../../techniques/README.pt-BR.md).

### Os problemas

O nome é o que está escrito no comentário da solução e não foi conferido no site do juiz; "O que a solução
faz" foi lido no código. As duas últimas colunas contam as entradas e as saídas gravadas.

| Problema | Arquivo | Nome | O que a solução faz | Técnica | Entradas | Saídas |
|---|---|---|---|---|---|---|
| [1001](https://judge.beecrowd.com/en/problems/view/1001) | [`1001.pas`](1001.pas) | Extremely Basic | soma dois inteiros | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1002](https://judge.beecrowd.com/en/problems/view/1002) | [`1002.pas`](1002.pas) | Area of a circle | a área de um círculo pelo raio, com $\pi = 3{,}14159$ | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1003](https://judge.beecrowd.com/en/problems/view/1003) | [`1003.pas`](1003.pas) | Simple Sum | soma dois inteiros, em outro formato de saída | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1004](https://judge.beecrowd.com/en/problems/view/1004) | [`1004.pas`](1004.pas) | Simple product | multiplica dois inteiros | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1005](https://judge.beecrowd.com/en/problems/view/1005) | [`1005.pas`](1005.pas) | Average 1 | a média de dois números com pesos 3,5 e 7,5 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1006](https://judge.beecrowd.com/en/problems/view/1006) | [`1006.pas`](1006.pas) | Average 2 | a média de três números com pesos 2, 3 e 5 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1007](https://judge.beecrowd.com/en/problems/view/1007) | [`1007.pas`](1007.pas) | Difference | a diferença de dois produtos, $AB - CD$ | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1008](https://judge.beecrowd.com/en/problems/view/1008) | [`1008.pas`](1008.pas) | Salary | um pagamento pelas horas e pelo valor da hora | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1009](https://judge.beecrowd.com/en/problems/view/1009) | [`1009.pas`](1009.pas) | Salary with bonus | um salário fixo mais 15% das vendas | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1010](https://judge.beecrowd.com/en/problems/view/1010) | [`1010.pas`](1010.pas) | Simple calculate | o total de dois itens, cada um a quantidade vezes o preço unitário | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1011](https://judge.beecrowd.com/en/problems/view/1011) | [`1011.pas`](1011.pas) | Sphere | o volume de uma esfera pelo raio | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1012](https://judge.beecrowd.com/en/problems/view/1012) | [`1012.pas`](1012.pas) | Area | cinco áreas a partir de três números: triângulo, círculo, trapézio, quadrado e retângulo | [Geometria](../../techniques/README.pt-BR.md#geometria) | 2 | 2 |
| [1014](https://judge.beecrowd.com/en/problems/view/1014) | [`1014.pas`](1014.pas) | Consumption | uma distância dividida pelo combustível gasto, em km/l | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1015](https://judge.beecrowd.com/en/problems/view/1015) | [`1015.pas`](1015.pas) | Distance between two points | a distância entre dois pontos do plano | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1016](https://judge.beecrowd.com/en/problems/view/1016) | [`1016.pas`](1016.pas) | Distance | uma distância vezes dois, em minutos | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1017](https://judge.beecrowd.com/en/problems/view/1017) | [`1017.pas`](1017.pas) | Fuel spent | o combustível de uma viagem pelo tempo e pela velocidade, a 12 km/l | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [2808](https://judge.beecrowd.com/en/problems/view/2808) | [`2808.pas`](2808.pas) |  | se um movimento de uma casa do tabuleiro de xadrez para outra é um movimento de cavalo | [Geometria](../../techniques/README.pt-BR.md#geometria) | 2 | 2 |

- A 1009 tem um comentário com o veredito que o juiz deu a ela, Wrong Answer 5%.
- A 2808 usa as mesmas entradas da solução em C da 2808.
- As entradas de 1013 e de 1018 a 1021 não têm solução em Pascal nesta pasta; a checagem as lista como
  observações.

O que uma solução imprime é o formato de saída que o problema pede, então as palavras que ela imprime ficam em
português quando o problema é em português; os nomes no código estão em inglês.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../../docs/running.md) explica a primeira configuração):

```sh
./run competitive-programming/uri-online-judge/pascal test     # compila cada solução e a roda nas suas entradas
./run competitive-programming/uri-online-judge/pascal shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `fpc` e `make` do gerenciador de pacotes | `make test` |
| macOS | Free Pascal (`brew install fpc`) e GNU coreutils, para o `timeout` | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com uma das suas entradas: `make build/1001 && build/1001 < in/1001in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Com entradas escritas para este README, nesta pasta:

```text
$ make -s build/1001
$ printf '7\n-2\n' | build/1001
X = 5
```

## Conceitos

As soluções usam poucas ideias, muitas vezes: ler a entrada no formato que o problema dá, imprimir números com
um número fixo de casas decimais, dividir um valor com a divisão inteira e o resto, e testar a solução em
entradas próprias antes de enviá-la. O [índice de técnicas](../../techniques/README.pt-BR.md) agrupa as
soluções por técnica.

A explicação completa está em [Resolver problemas de juiz](../../notes/judge-problems.pt-BR.md).

## Testes

O [`../check-solutions.sh`](../check-solutions.sh) compila cada solução e a roda em cada entrada do seu
problema. Um caso com saída gravada passa quando a solução imprime essa saída; um caso sem saída gravada passa
quando a solução termina sem erro. O script imprime uma linha por solução e um resumo:

```text
== pascal
ok      1001.pas: built; ran on 3 inputs, 3 recorded outputs matched
...
ok      2808.pas: built; ran on 2 inputs, 2 recorded outputs matched
note    in/1013in0: an input of problem 1013, which has no solution here
note    in/1013in1: an input of problem 1013, which has no solution here
...
pascal: 17 of 17 solutions built, 17 ran on 49 cases, 0 failed.
```

Uma linha que começa com `FAILED` dá a solução e o caso, e mostra a diferença entre a saída gravada e o que a
solução imprimiu; uma linha que começa com `note` é uma entrada sem solução aqui.

```sh
./run competitive-programming/uri-online-judge/pascal test
```

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- Os links apontam para as páginas dos problemas no beecrowd; foram escritos a partir do número de cada
  problema e não foram abertos um a um.
- As soluções leem a entrada como o problema a dá e não a conferem, então uma entrada noutro formato dá
  resultados sem sentido.
- As soluções em Pascal não rodam no Valgrind.

## Referências

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. Veja as [referências de programação
  competitiva](../../../docs/references/competitive-programming.md).
