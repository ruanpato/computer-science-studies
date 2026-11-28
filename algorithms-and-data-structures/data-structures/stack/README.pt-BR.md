[English](README.md) · **Português**

# Pilhas

Duas pilhas guardadas em vetores: uma de caracteres que inverte as palavras de uma frase, e uma de produtos
com menu para empilhar, desempilhar e listar.

| | |
|---|---|
| Área | [Estruturas de dados](../README.pt-BR.md) |
| Linguagem e ferramentas | C11; GCC, Make e Valgrind |
| Roda em | `c-cpp` |

## O que pede

| Arquivo | O que faz |
|---|---|
| `reverse_words.c` | Lê uma frase e inverte cada palavra no lugar: empilha as letras de uma palavra e as desempilha por cima dela no espaço seguinte. |
| `product_stack.c` | Uma pilha de produtos (código, nome, preço) com uma capacidade lida no início, e um menu para empilhar, desempilhar e listar do topo para a base. |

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
| Linux | `gcc` e `make` do gerenciador de pacotes | `make build/stack/reverse_words && build/stack/reverse_words` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) | `make build/stack/reverse_words && build/stack/reverse_words` |
| Windows | WSL, com os requisitos do Linux | `make build/stack/reverse_words && build/stack/reverse_words` |

Os comandos nativos foram conferidos no Linux, dentro do container, e não no macOS nem no Windows.

### Exemplos

Cada comando compila o programa e o roda com uma entrada gravada, na pasta da área. As saídas foram tiradas
com `TERM=dumb`, em que os menus não limpam a tela; `grep`, `sed`, `head` e `tail` só escolhem as linhas que
mostram o resultado.

`reverse_words.c`:

```text
$ make -s build/stack/reverse_words && echo "hello stack world" | build/stack/reverse_words
Sentence:
olleh kcats dlrow
```

`product_stack.c`:

```text
$ make -s build/stack/product_stack && build/stack/product_stack < tests/stack/product_stack/push-pop-list.in | sed -n '/(Top)/,/(base)/p' | head -n 11
-------------(Top)--------------
-Product 1:
-Code: 20
-Name: Infinite coffee
-Price: 9.99
--------------------------------
-Product 0:
-Code: 10
-Name: Rubber duck
-Price: 3.50
-------------(base)-------------
```

## Conceitos

Uma pilha devolve primeiro o último elemento que recebeu. Num vetor ela só precisa do índice do topo: empilhar
escreve em `top + 1` e sobe o topo, e desempilhar lê em `top` e desce o topo; `top = -1` quer dizer pilha
vazia. Inverter uma palavra é empilhar as letras dela e desempilhá-las, já que elas saem na ordem oposta.

```mermaid
flowchart TB
    top["top = 2"] --> s2
    subgraph stack ["items (vetor)"]
        s2["items[2] (empilhado por último)"] --- s1["items[1]"] --- s0["items[0] (empilhado primeiro)"]
    end
```

### Complexidade

| Operação | Melhor | Médio | Pior | Espaço extra |
|---|---|---|---|---|
| Empilhar | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Desempilhar | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ | $\Theta(1)$ |
| Listar os $n$ produtos | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(1)$ |
| Inverter as palavras de uma frase de $n$ caracteres | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ | $\Theta(n)$ |

$n$ é o número de elementos. A pilha de produtos ocupa o espaço da capacidade inteira desde o início, e a
pilha de caracteres tem lugar para os 1123 caracteres da frase.

A explicação completa está em [Estruturas lineares](../../notes/linear-structures.pt-BR.md), com a inversão de
palavras como exemplo resolvido de pilha.

## Testes

Cada caso roda o programa com uma entrada gravada em `tests/stack/`, compara o que ele imprime com a saída
gravada e o roda no Valgrind; o [README da área](../README.pt-BR.md#testes) descreve como.

- `reverse_words/reverse-words`: inverte as três palavras de uma frase.
- `reverse_words/one-word`: inverte uma frase de uma palavra.
- `reverse_words/long-word`: inverte uma palavra de 151 letras.
- `product_stack/push-pop-list`: empilha dois produtos numa pilha de dois, tem um terceiro recusado, lista,
  desempilha até esvaziar e tem mais um desempilhamento recusado.

```sh
./run algorithms-and-data-structures/data-structures test
```

## Limitações

- `reverse_words.c` inverte uma palavra quando vem depois dela um espaço ou o fim da linha, então a última
  palavra de uma frase sem quebra de linha no fim fica como está.
- `product_stack.c` mantém no fim de cada nome a quebra de linha que o `fgets` lê.
- Os programas leem com `scanf` e não conferem o que ele devolve, então uma entrada que não é número dá
  resultados sem sentido.

## Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. Algoritmos: teoria e prática. 3. ed. Elsevier, 2012. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
- ZIVIANI, N. Projeto de algoritmos com implementações em Pascal e C. 2. ed. Thomson, 2004. Veja as [referências de algoritmos e estruturas de dados](../../../docs/references/algorithms-and-data-structures.md).
