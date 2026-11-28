[English](README.md) · **Português**

# Tabela hash com encadeamento

Uma tabela hash de inteiros com oito posições, em que os valores que caem na mesma posição formam uma lista
encadeada, e um menu para inserir, buscar e listar.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `hash_table.c` | Insere um valor no fim do encadeamento da posição dele, busca um valor na posição dele e lista todas as posições. |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run algorithms-and-data-structures/data-structures test     # compila e testa a área
./run algorithms-and-data-structures/data-structures shell    # um terminal na imagem
```

Nesse terminal, cada comando dos exemplos abaixo compila um programa e o roda.

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativo

Em `algorithms-and-data-structures/data-structures`:

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/hashing/hash_table && build/hashing/hash_table` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/hashing/hash_table && build/hashing/hash_table` |
| Windows | WSL, com os requisitos do Linux | `make build/hashing/hash_table && build/hashing/hash_table` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`hash_table.c`:

```text
$ make -s build/hashing/hash_table && build/hashing/hash_table < tests/hashing/hash_table/chain-in-one-bucket.in | grep -A3 'Key \[3\]'
Key [3] = 3
11
19
```

## Conceitos

Um valor $x$ vai para a posição $h(x) = ((x \bmod 8) + 8) \bmod 8$, o resto da divisão por 8 trazido de volta
para 0 a 7, já que em C o resto de um valor negativo é negativo. Valores com a mesma posição ficam encadeados
numa lista, então uma busca só olha o encadeamento de uma posição. Com $n$ valores espalhados em $m = 8$
posições, um encadeamento tem em média o fator de carga $\alpha = \frac{n}{m}$ valores; quando todos caem na
mesma posição, a tabela é uma lista só.

```mermaid
flowchart LR
    t["table[8]"] --> k0["0"] & k3["3"] & k5["5"] & k7["7"]
    k3 --> v3["3"] --> v11["11"] --> v19["19"] --> n3["NULL"]
    k5 --> vm3["-3"] --> n5["NULL"]
    k0 --> n0["NULL"]
    k7 --> n7["NULL"]
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Inserir | $\Theta(1)$ | $\Theta(1 + \alpha)$ | $\Theta(n)$ | $\Theta(1)$ |
| Buscar | $\Theta(1)$ | $\Theta(1 + \alpha)$ | $\Theta(n)$ | $\Theta(1)$ |
| Listar todas as posições | $\Theta(n + m)$ | $\Theta(n + m)$ | $\Theta(n + m)$ | $\Theta(1)$ |

$n$ é o número de elementos. A inserção percorre o encadeamento da posição dela duas vezes, para imprimi-lo e
para chegar ao fim dele. As médias supõem que os valores se espalham por igual nas posições. A tabela ocupa
espaço $\Theta(n + m)$.

A explicação completa está em [Ordenação e busca](../../notes/sorting-and-searching.pt-BR.md), que acompanha
os baldes dos testes `chain-in-one-bucket` e `negative-value`.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/hashing/`, compara o que ele imprime com a saída
gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `hash_table/insert-search-list`: insere 3 e 5, lista as posições, acha o 3 e não acha o 4.
- `hash_table/chain-in-one-bucket`: põe 3, 11 e 19 na posição 3 e os lista.
- `hash_table/search-in-a-chain`: acha o 11 na posição 3 e não acha o 19 nem o 4.
- `hash_table/negative-value`: põe o -3 na posição 5 e o acha.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- A tabela tem oito posições fixas e não cresce.
- A inserção imprime os valores que já estão na posição antes de acrescentar o novo, e aceita valores
  repetidos.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- SANTOS, C. S.; AZEREDO, P. A. Tabelas: organização e pesquisa. Bookman, 2008. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
