[English](README.md) · **Português**

# Soluções do URI Online Judge em Pascal

Soluções em Pascal para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação. Cada arquivo tem o número do seu problema no nome.

| | |
|---|---|
| Área | Programação competitiva |
| Linguagem e ferramentas | Free Pascal, Make |
| Roda em | `c-cpp` |

## Organização

- `<problema>.pas`: a solução.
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
| 1009 | Salary with bonus | 3 | 3 | um comentário no código registra o veredito Wrong Answer 5% do juiz |
| 1010 | Simple calculate | 3 | 3 |  |
| 1011 | Sphere | 3 | 3 |  |
| 1012 | Area | 2 | 2 |  |
| 1014 | Consumption | 3 | 3 |  |
| 1015 | Distance between two points | 3 | 3 |  |
| 1016 | Distance | 3 | 3 |  |
| 1017 | Fuel spent | 3 | 3 |  |
| 2808 |  | 2 | 2 | usa as mesmas entradas da solução em C da 2808 |

As entradas de 1013 e de 1018 a 1021 não têm solução em Pascal nesta pasta. Os nomes são os que estão nos
comentários das soluções em C++ dos mesmos problemas. Não foram conferidos no site do juiz. O que uma solução
imprime é o formato de saída que o problema pede, então as palavras impressas ficam em português quando o
problema é em português; os nomes no código estão em inglês.

## Como rodar

`make` compila todas as soluções em `build/` com os avisos ligados e para em qualquer aviso, e `make test`
também roda cada solução que tem saída gravada e compara o que ela imprime com essa saída.

Em container, na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/pascal test
```

Nativo, nesta pasta:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `fpc` e `make` do gerenciador de pacotes | `make test` |
| macOS | Free Pascal (`brew install fpc`) e GNU coreutils, para o `timeout` | `make test` |
| Windows | WSL, com os requisitos do Linux | `make test` |

Uma solução com a sua entrada: `make build/1001 && build/1001 < in/1001in0`.

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

## Limitações

- As saídas gravadas descrevem o que cada solução imprime hoje; não foram conferidas no juiz.
- As soluções leem a entrada como o problema a dá e não a conferem, então uma entrada em outro formato dá
  resultados sem sentido.
