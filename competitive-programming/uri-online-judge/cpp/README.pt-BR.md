[English](README.md) · **Português**

# Soluções do URI Online Judge em C++

22 soluções em C++ para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o nome do número do seu problema, e um script compila cada solução e a roda nas
entradas guardadas ao lado.

| | |
|---|---|
| Área | [Programação competitiva](../../README.pt-BR.md) |
| Linguagem e ferramentas | C++17; GCC, Make, clang-format e Valgrind |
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

- `<problema>.cpp`: a solução do problema com aquele número.
- `in/<problema>in<n>`: uma entrada do problema, numerada a partir de 0.
- `out/<problema>out<n>`: a saída gravada para a entrada de mesmo número. Um problema que não lê nada tem
  saída e não tem entrada.
- `known-warnings.txt` e `known-memory-errors.txt`: os arquivos que podem compilar com avisos e os problemas
  que podem falhar no Valgrind; os dois estão vazios. `unfinished.txt` lista os problemas cuja solução está
  inacabada: 1022.

O número é o que o juiz dá ao problema, então o mesmo problema tem o mesmo número em todas as linguagens dos
[trabalhos do URI Online Judge](../README.pt-BR.md) e no [índice de
técnicas](../../techniques/README.pt-BR.md).

### Os problemas

O nome é o que está escrito no comentário da solução e não foi conferido no site do juiz; "O que a solução
faz" foi lido no código. As duas últimas colunas contam as entradas e as saídas gravadas.

| Problema | Arquivo | Nome | O que a solução faz | Técnica | Entradas | Saídas |
|---|---|---|---|---|---|---|
| [1001](https://judge.beecrowd.com/en/problems/view/1001) | [`1001.cpp`](1001.cpp) | Extremely Basic | soma dois inteiros | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1002](https://judge.beecrowd.com/en/problems/view/1002) | [`1002.cpp`](1002.cpp) | Area of a circle | a área de um círculo pelo raio, com $\pi = 3{,}14159$ | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1003](https://judge.beecrowd.com/en/problems/view/1003) | [`1003.cpp`](1003.cpp) | Simple Sum | soma dois inteiros, em outro formato de saída | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1004](https://judge.beecrowd.com/en/problems/view/1004) | [`1004.cpp`](1004.cpp) | Simple product | multiplica dois inteiros | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1005](https://judge.beecrowd.com/en/problems/view/1005) | [`1005.cpp`](1005.cpp) | Average 1 | a média de dois números com pesos 3,5 e 7,5 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1006](https://judge.beecrowd.com/en/problems/view/1006) | [`1006.cpp`](1006.cpp) | Average 2 | a média de três números com pesos 2, 3 e 5 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1007](https://judge.beecrowd.com/en/problems/view/1007) | [`1007.cpp`](1007.cpp) | Difference | a diferença de dois produtos, $AB - CD$ | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1008](https://judge.beecrowd.com/en/problems/view/1008) | [`1008.cpp`](1008.cpp) | Salary | um pagamento pelas horas e pelo valor da hora | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1009](https://judge.beecrowd.com/en/problems/view/1009) | [`1009.cpp`](1009.cpp) | Salary with bonus | um salário fixo mais 15% das vendas | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1010](https://judge.beecrowd.com/en/problems/view/1010) | [`1010.cpp`](1010.cpp) | Simple calculate | o total de dois itens, cada um a quantidade vezes o preço unitário | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1011](https://judge.beecrowd.com/en/problems/view/1011) | [`1011.cpp`](1011.cpp) | Sphere | o volume de uma esfera pelo raio | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1012](https://judge.beecrowd.com/en/problems/view/1012) | [`1012.cpp`](1012.cpp) | Area | cinco áreas a partir de três números: triângulo, círculo, trapézio, quadrado e retângulo | [Geometria](../../techniques/README.pt-BR.md#geometria) | 2 | 2 |
| [1013](https://judge.beecrowd.com/en/problems/view/1013) | [`1013.cpp`](1013.cpp) | The greatest | o maior de três inteiros, com $\max(a, b) = (a + b + \lvert a - b \rvert) / 2$ | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 2 | 2 |
| [1014](https://judge.beecrowd.com/en/problems/view/1014) | [`1014.cpp`](1014.cpp) | Consumption | uma distância dividida pelo combustível gasto, em km/l | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1015](https://judge.beecrowd.com/en/problems/view/1015) | [`1015.cpp`](1015.cpp) | Distance between two points | a distância entre dois pontos do plano | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1016](https://judge.beecrowd.com/en/problems/view/1016) | [`1016.cpp`](1016.cpp) | Distance | uma distância vezes dois, em minutos | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1017](https://judge.beecrowd.com/en/problems/view/1017) | [`1017.cpp`](1017.cpp) | Fuel spent | o combustível de uma viagem pelo tempo e pela velocidade, a 12 km/l | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1018](https://judge.beecrowd.com/en/problems/view/1018) | [`1018.cpp`](1018.cpp) | Banknotes | divide um valor no menor número de cédulas, de 100 a 1 | [Algoritmos gulosos](../../techniques/README.pt-BR.md#algoritmos-gulosos) | 3 | 3 |
| [1019](https://judge.beecrowd.com/en/problems/view/1019) | [`1019.cpp`](1019.cpp) | Time conversion | segundos em horas, minutos e segundos | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1020](https://judge.beecrowd.com/en/problems/view/1020) | [`1020.cpp`](1020.cpp) | Age in days | dias em anos de 365 dias, meses de 30 e dias | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1021](https://judge.beecrowd.com/en/problems/view/1021) | [`1021.cpp`](1021.cpp) | Banknotes and coins | divide um valor com centavos em cédulas e moedas | [Algoritmos gulosos](../../techniques/README.pt-BR.md#algoritmos-gulosos) | 3 | 3 |
| [1022](https://judge.beecrowd.com/en/problems/view/1022) | [`1022.cpp`](1022.cpp) | TDA Rational | inacabada: lê pares de frações e as imprime de volta | [Matemática: sequências, fórmulas e contagem](../../techniques/README.pt-BR.md#matemática-sequências-fórmulas-e-contagem) | 1 | 0 |

- A 1022 está inacabada e fica como foi escrita: o `scanf` dela tem mais conversões do que argumentos, e ela
  imprime um caractere que nunca recebeu valor. Na sua entrada, termina com falha de segmentação; a checagem
  relata esse caso como observação e segue.

O que uma solução imprime é o formato de saída que o problema pede, então as palavras que ela imprime ficam em
português quando o problema é em português; os nomes no código estão em inglês.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../../docs/running.md) explica a primeira configuração):

```sh
./run competitive-programming/uri-online-judge/cpp test     # compila cada solução e a roda nas suas entradas
./run competitive-programming/uri-online-judge/cpp shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `g++`, `make` e `valgrind` do gerenciador de pacotes | `make test` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) e GNU coreutils, para o `timeout`; o Valgrind não roda nos macOS recentes, e o teste o pula quando ele falta | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com uma das suas entradas: `make build/1001 && build/1001 < in/1001in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Com entradas escritas para este README, nesta pasta:

```text
$ make -s build/1013
$ printf '7 -2 7\n' | build/1013
7 eh o maior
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
quando a solução termina sem erro. Quando o Valgrind está instalado, cada caso também roda nele, com a
checagem de vazamentos. O script imprime uma linha por solução e um resumo:

```text
== cpp
ok      1001.cpp: built; ran on 3 inputs, 3 recorded outputs matched
...
note    1022.cpp (case 0): unfinished, ended with status 139
ok      1022.cpp: built; ran on 1 input, 0 recorded outputs matched, 1 failed (unfinished.txt)
cpp: 22 of 22 solutions built, 22 ran on 62 cases, 0 failed.
```

Uma linha que começa com `FAILED` dá a solução e o caso, e mostra a diferença entre a saída gravada e o que a
solução imprimiu; uma linha que começa com `note` é uma entrada sem solução aqui, ou um caso de uma solução
inacabada.

```sh
./run competitive-programming/uri-online-judge/cpp test
```

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- Os links apontam para as páginas dos problemas no beecrowd; foram escritos a partir do número de cada
  problema e não foram abertos um a um.
- As soluções leem a entrada como o problema a dá e não a conferem, então uma entrada noutro formato dá
  resultados sem sentido.
- A 1022 não resolve o seu problema.

## Referências

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. Veja as [referências de programação
  competitiva](../../../docs/references/competitive-programming.md).
