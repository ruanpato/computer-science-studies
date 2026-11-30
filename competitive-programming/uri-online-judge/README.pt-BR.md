[English](README.md) · **Português**

# URI Online Judge

Soluções para problemas do URI Online Judge, hoje beecrowd, escritas no treino para competições de
programação como a ICPC. Cada linguagem é um trabalho próprio, com as suas soluções, as suas entradas e as
saídas gravadas a partir delas.

| Trabalho | Soluções | Saídas gravadas | Roda em |
|---|---|---|---|
| [c](c/README.pt-BR.md) | 27 em C | 43 | `c-cpp` |
| [cpp](cpp/README.pt-BR.md) | 22 em C++ | 61 | `c-cpp` |
| [pascal](pascal/README.pt-BR.md) | 17 em Free Pascal | 49 | `c-cpp` |
| [python](python/README.pt-BR.md) | 30 em Python | 80 | `python` |

Na raiz do repositório:

```sh
./run competitive-programming/uri-online-judge/c test
./run competitive-programming/uri-online-judge/cpp test
./run competitive-programming/uri-online-judge/pascal test
./run competitive-programming/uri-online-judge/python test
```

Cada arquivo tem no nome o número do seu problema no juiz, então o mesmo problema em duas linguagens tem o
mesmo número: de 1001 a 1021 estão resolvidos em C++, em Python e, a maior parte, em Pascal. A tabela de cada
trabalho liga o número à página do problema, e as entradas e saídas do problema `<p>` são `in/<p>in<n>` e
`out/<p>out<n>`.

O [`check-solutions.sh`](check-solutions.sh) compila cada solução e a roda nas entradas do seu problema; cada
trabalho o roda na própria pasta no seu teste. Sem argumentos, ele confere as quatro pastas, o que pede GCC,
Free Pascal, Make e Python 3, todos na imagem `c-cpp`:

```sh
./run competitive-programming/uri-online-judge/c shell    # depois, no shell:
sh ../check-solutions.sh                                  # as quatro pastas, uma linha por solução
```

Nativamente, com essas ferramentas instaladas, rode `sh check-solutions.sh` nesta pasta.

O [índice de técnicas](../techniques/README.pt-BR.md) lista estas soluções, e as de técnicas avançadas de
programação, pela técnica que cada uma usa.
