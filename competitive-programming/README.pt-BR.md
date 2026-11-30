[English](README.md) · **Português**

# Programação competitiva

Soluções para problemas de juízes online, escritas no treino para competições de programação como a ICPC, e um
índice delas por técnica. Cada linguagem das soluções do URI Online Judge é um trabalho, com as suas soluções,
as entradas guardadas para elas e as saídas gravadas a partir delas; um script compila cada solução e a roda
nas suas entradas.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [uri-online-judge/c](uri-online-judge/c/README.pt-BR.md) | 27 soluções em C: condições e laços, cadeias de caracteres, teoria dos números | `c-cpp` |
| [uri-online-judge/cpp](uri-online-judge/cpp/README.pt-BR.md) | 22 soluções em C++ para os primeiros problemas do juiz: entrada, saída e aritmética | `c-cpp` |
| [uri-online-judge/pascal](uri-online-judge/pascal/README.pt-BR.md) | 17 soluções em Free Pascal para os mesmos primeiros problemas | `c-cpp` |
| [uri-online-judge/python](uri-online-judge/python/README.pt-BR.md) | 30 soluções em Python para os primeiros problemas do juiz, com condições e fórmulas | `python` |
| [techniques](techniques/README.pt-BR.md) | as soluções desta área e de técnicas avançadas de programação, indexadas por técnica | `python` |

Cada solução tem no nome o número do seu problema no juiz, e a tabela dela liga esse número à página do
problema. O [README do URI Online Judge](uri-online-judge/README.pt-BR.md) lista os quatro trabalhos juntos.
As soluções das doze listas de problemas de técnicas avançadas de programação estão em
[algoritmos e estruturas de dados](../algorithms-and-data-structures/advanced-programming-techniques/README.pt-BR.md).
`brazilian-finals/` e `codeforces/` têm um README cada e ainda nenhuma solução.

Na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/c test     # compila cada solução em C e a roda nas suas entradas
./run competitive-programming/techniques test             # confere que o índice cobre todas as soluções
./run --all test                                          # testa todos os trabalhos do repositório
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Resolver problemas de juiz](notes/judge-problems.pt-BR.md) | os formatos da entrada de um juiz, a saída exata e as frações binárias, a divisão inteira e a divisão gulosa em cédulas, a soma dos dígitos e o resto por 3, e testar a solução em entradas próprias |

Os livros estão nas [referências de programação competitiva](../docs/references/competitive-programming.md).
