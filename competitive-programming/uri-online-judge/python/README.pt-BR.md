[English](README.md) · **Português**

# Soluções do URI Online Judge em Python

Soluções em Python para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o número do seu problema no nome.

| | |
|---|---|
| Área | Programação competitiva |
| Linguagem e ferramentas | Python 3, ruff |
| Roda em | `python` |

## Organização

- `<problema>.py`: a solução.
- `in/<problema>in<n>`: uma entrada para a solução, numerada a partir de 0.
- `out/<problema>out<n>`: a saída que a solução imprime para a entrada de mesmo número.

## As soluções

| Problema | Nome | Entradas | Saídas gravadas | Observações |
|---|---|---|---|---|
| 1001 | Extremely Basic | 3 | 3 |  |
| 1002 | Area of a circle | 3 | 3 |  |
| 1003 | Simple Sum | 3 | 3 |  |
| 1004 | Simple product | 3 | 3 |  |
| 1005 | Average 1 | 3 | 3 |  |
| 1006 | Average 2 | 3 | 3 |  |
| 1007 | Difference | 3 | 3 |  |
| 1008 | Salary | 3 | 3 |  |
| 1009 | Salary with bonus | 3 | 3 |  |
| 1010 | Simple calculate | 3 | 3 |  |
| 1011 | Sphere | 3 | 3 |  |
| 1012 | Area | 2 | 2 |  |
| 1013 | The greatest | 2 | 2 |  |
| 1014 | Consumption | 3 | 3 |  |
| 1015 | Distance between two points | 2 | 2 |  |
| 1016 | Distance | 3 | 3 |  |
| 1017 | Fuel spent | 3 | 3 |  |
| 1018 | Banknotes | 3 | 3 |  |
| 1019 | Time conversion | 3 | 3 |  |
| 1020 | Age in days | 3 | 3 |  |
| 1021 | Banknotes and coins | 3 | 3 |  |
| 1035 |  | 2 | 2 |  |
| 1036 |  | 2 | 2 |  |
| 1037 |  | 3 | 3 |  |
| 1038 |  | 2 | 2 |  |
| 1040 |  | 4 | 4 | um comentário no código diz que o caso 4.9 precisou ser tratado para passar |
| 1041 |  | 3 | 3 |  |
| 2717 |  | 2 | 2 |  |
| 2749 |  | 0 | 1 | não lê nada; a saída é gravada sem entrada |
| 2765 |  | 1 | 1 |  |

Os nomes de 1001 a 1021 são os que estão nos comentários das soluções em C++ dos mesmos problemas; as outras
soluções não têm nome. Não foram conferidos no site do juiz. O que uma solução imprime é o formato de saída
que o problema pede, então as palavras impressas ficam em português quando o problema é em português; os nomes
no código estão em inglês.

## Como rodar

O `sh check-outputs.sh` roda cada solução que tem saída gravada e compara o que ela imprime com essa saída, e
o `ruff check .` e o `ruff format --check .` conferem o código; o `./run` roda os três.

Em container, na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/python test
```

Nativo, nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `python3` e `ruff` do gerenciador de pacotes ou pelo `uv tool install ruff` | `sh check-outputs.sh && ruff check . && ruff format --check .` |
| macOS | Python 3, `ruff` e GNU coreutils, para o `timeout` | `sh check-outputs.sh && ruff check . && ruff format --check .` |
| Windows | WSL, com os requisitos do Linux | `sh check-outputs.sh && ruff check . && ruff format --check .` |

Uma solução com a sua entrada: `python3 1001.py < in/1001in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- As soluções leem a entrada como o problema a dá e não a conferem, então uma entrada em outro formato dá
  resultados sem sentido.
