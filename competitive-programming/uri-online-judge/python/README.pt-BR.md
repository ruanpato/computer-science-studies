[English](README.md) · **Português**

# Soluções do URI Online Judge em Python

30 soluções em Python para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições
de programação. Cada arquivo tem o nome do número do seu problema, e um script compila cada solução e a roda
nas entradas guardadas ao lado.

| | |
|---|---|
| Área | [Programação competitiva](../../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3, ruff |
| Roda em | `python` |

## O que pede

Um problema de juiz online descreve uma tarefa, o formato da entrada e o formato exato da saída. O juiz roda a
solução em entradas que mantém escondidas e a aceita quando cada saída é a esperada, byte a byte. O texto de
cada problema está no site do juiz, ligado ao número dele na tabela abaixo.

- Ler a entrada no formato que o problema dá, que pode ser um caso, uma contagem de casos ou casos até o fim
  da entrada.
- Imprimir exatamente o que o problema pede, com as palavras, os espaços e o número de casas decimais dele.
- Responder dentro do limite de tempo do juiz.

### Arquivos

- `<problema>.py`: a solução do problema com aquele número.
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
| [1001](https://judge.beecrowd.com/en/problems/view/1001) | [`1001.py`](1001.py) | Extremely Basic | soma dois inteiros | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1002](https://judge.beecrowd.com/en/problems/view/1002) | [`1002.py`](1002.py) | Area of a circle | a área de um círculo pelo raio, com $\pi = 3{,}14159$ | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1003](https://judge.beecrowd.com/en/problems/view/1003) | [`1003.py`](1003.py) | Simple Sum | soma dois inteiros, em outro formato de saída | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1004](https://judge.beecrowd.com/en/problems/view/1004) | [`1004.py`](1004.py) | Simple product | multiplica dois inteiros | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1005](https://judge.beecrowd.com/en/problems/view/1005) | [`1005.py`](1005.py) | Average 1 | a média de dois números com pesos 3,5 e 7,5 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1006](https://judge.beecrowd.com/en/problems/view/1006) | [`1006.py`](1006.py) | Average 2 | a média de três números com pesos 2, 3 e 5 | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1007](https://judge.beecrowd.com/en/problems/view/1007) | [`1007.py`](1007.py) | Difference | a diferença de dois produtos, $AB - CD$ | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1008](https://judge.beecrowd.com/en/problems/view/1008) | [`1008.py`](1008.py) | Salary | um pagamento pelas horas e pelo valor da hora | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1009](https://judge.beecrowd.com/en/problems/view/1009) | [`1009.py`](1009.py) | Salary with bonus | um salário fixo mais 15% das vendas | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1010](https://judge.beecrowd.com/en/problems/view/1010) | [`1010.py`](1010.py) | Simple calculate | o total de dois itens, cada um a quantidade vezes o preço unitário | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1011](https://judge.beecrowd.com/en/problems/view/1011) | [`1011.py`](1011.py) | Sphere | o volume de uma esfera pelo raio | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [1012](https://judge.beecrowd.com/en/problems/view/1012) | [`1012.py`](1012.py) | Area | cinco áreas a partir de três números: triângulo, círculo, trapézio, quadrado e retângulo | [Geometria](../../techniques/README.pt-BR.md#geometria) | 2 | 2 |
| [1013](https://judge.beecrowd.com/en/problems/view/1013) | [`1013.py`](1013.py) | The greatest | o maior de três inteiros, com $\max(a, b) = (a + b + \lvert a - b \rvert) / 2$ | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 2 | 2 |
| [1014](https://judge.beecrowd.com/en/problems/view/1014) | [`1014.py`](1014.py) | Consumption | uma distância dividida pelo combustível gasto, em km/l | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1015](https://judge.beecrowd.com/en/problems/view/1015) | [`1015.py`](1015.py) | Distance between two points | a distância entre dois pontos do plano | [Geometria](../../techniques/README.pt-BR.md#geometria) | 2 | 2 |
| [1016](https://judge.beecrowd.com/en/problems/view/1016) | [`1016.py`](1016.py) | Distance | uma distância vezes dois, em minutos | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1017](https://judge.beecrowd.com/en/problems/view/1017) | [`1017.py`](1017.py) | Fuel spent | o combustível de uma viagem pelo tempo e pela velocidade, a 12 km/l | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1018](https://judge.beecrowd.com/en/problems/view/1018) | [`1018.py`](1018.py) | Banknotes | divide um valor no menor número de cédulas, de 100 a 1 | [Algoritmos gulosos](../../techniques/README.pt-BR.md#algoritmos-gulosos) | 3 | 3 |
| [1019](https://judge.beecrowd.com/en/problems/view/1019) | [`1019.py`](1019.py) | Time conversion | segundos em horas, minutos e segundos | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1020](https://judge.beecrowd.com/en/problems/view/1020) | [`1020.py`](1020.py) | Age in days | dias em anos de 365 dias, meses de 30 e dias | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 3 | 3 |
| [1021](https://judge.beecrowd.com/en/problems/view/1021) | [`1021.py`](1021.py) | Banknotes and coins | divide um valor com centavos em cédulas e moedas | [Algoritmos gulosos](../../techniques/README.pt-BR.md#algoritmos-gulosos) | 3 | 3 |
| [1035](https://judge.beecrowd.com/en/problems/view/1035) | [`1035.py`](1035.py) |  | aceita quatro inteiros quando um conjunto de condições sobre eles vale | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 2 | 2 |
| [1036](https://judge.beecrowd.com/en/problems/view/1036) | [`1036.py`](1036.py) |  | as raízes de uma equação do segundo grau, ou que não podem ser calculadas | [Matemática: sequências, fórmulas e contagem](../../techniques/README.pt-BR.md#matemática-sequências-fórmulas-e-contagem) | 2 | 2 |
| [1037](https://judge.beecrowd.com/en/problems/view/1037) | [`1037.py`](1037.py) |  | em qual de quatro intervalos de $[0, 100]$ um número cai | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 3 | 3 |
| [1038](https://judge.beecrowd.com/en/problems/view/1038) | [`1038.py`](1038.py) |  | o preço de um pedido pelo código do item e pela quantidade | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 2 | 2 |
| [1040](https://judge.beecrowd.com/en/problems/view/1040) | [`1040.py`](1040.py) |  | uma média ponderada de quatro números e a faixa dela; na faixa do meio, lê um quinto número e imprime a média dos dois | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 4 | 4 |
| [1041](https://judge.beecrowd.com/en/problems/view/1041) | [`1041.py`](1041.py) |  | o quadrante ou o eixo de um ponto do plano | [Geometria](../../techniques/README.pt-BR.md#geometria) | 3 | 3 |
| [2717](https://judge.beecrowd.com/en/problems/view/2717) | [`2717.py`](2717.py) |  | se a soma de dois números cabe num limite | [Ad hoc: condições e laços](../../techniques/README.pt-BR.md#ad-hoc-condições-e-laços) | 2 | 2 |
| [2749](https://judge.beecrowd.com/en/problems/view/2749) | [`2749.py`](2749.py) |  | imprime um quadro fixo de texto; não lê nada | [Entrada, saída e aritmética](../../techniques/README.pt-BR.md#entrada-saída-e-aritmética) | 0 | 1 |
| [2765](https://judge.beecrowd.com/en/problems/view/2765) | [`2765.py`](2765.py) |  | divide uma linha na vírgula | [Cadeias de caracteres](../../techniques/README.pt-BR.md#cadeias-de-caracteres) | 1 | 1 |

- Os nomes de 1001 a 1021 são os dos comentários das soluções em C++ dos mesmos problemas; as outras soluções
  em Python não dão nome ao problema.
- A 1040 tem um comentário dizendo que um valor do quinto número teve de ser tratado à parte para o juiz
  aceitar a solução.
- A 2749 não lê nada; a saída dela está gravada sem entrada.

O que uma solução imprime é o formato de saída que o problema pede, então as palavras que ela imprime ficam em
português quando o problema é em português; os nomes no código estão em inglês.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../../docs/running.md) explica a primeira configuração):

```sh
./run competitive-programming/uri-online-judge/python test     # compila cada solução e a roda nas suas entradas
./run competitive-programming/uri-online-judge/python shell    # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `python3` e `ruff` do gerenciador de pacotes ou pelo `uv tool install ruff` | `sh ../check-solutions.sh . && ruff check . && ruff format --check .` |
| macOS | Python 3, `ruff` e GNU coreutils, para o `timeout` | `sh ../check-solutions.sh . && ruff check . && ruff format --check .` |
| Windows | WSL, com os requisitos do Linux | `sh ../check-solutions.sh . && ruff check . && ruff format --check .` |

Uma solução com uma das suas entradas: `python3 1001.py < in/1001in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplo

Com entradas escritas para este README, nesta pasta:

```text
$ printf '3 -4\n' | python3 1041.py
Q4
$ printf '0 0\n' | python3 1041.py
Origem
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
quando a solução termina sem erro. Depois, `ruff check` e `ruff format --check` conferem o código. O script
imprime uma linha por solução e um resumo:

```text
== python
ok      1001.py: built; ran on 3 inputs, 3 recorded outputs matched
...
ok      2749.py: built; ran on no input, 1 recorded output matched
ok      2765.py: built; ran on 1 input, 1 recorded output matched
python: 30 of 30 solutions built, 30 ran on 80 cases, 0 failed.
```

Uma linha que começa com `FAILED` dá a solução e o caso, e mostra a diferença entre a saída gravada e o que a
solução imprimiu; uma linha que começa com `note` é uma entrada sem solução aqui.

```sh
./run competitive-programming/uri-online-judge/python test
```

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- Os links apontam para as páginas dos problemas no beecrowd; foram escritos a partir do número de cada
  problema e não foram abertos um a um.
- As soluções leem a entrada como o problema a dá e não a conferem, então uma entrada noutro formato dá
  resultados sem sentido.

## Referências

- SKIENA, Steven S.; REVILLA, Miguel A. Programming challenges: the programming contest training manual. New
  York: Springer, 2003. Veja as [referências de programação
  competitiva](../../../docs/references/competitive-programming.md).
