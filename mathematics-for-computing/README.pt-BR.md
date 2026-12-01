[English](README.md) · **Português**

# Matemática para computação

A matemática com que as outras áreas do repositório calculam, escrita como código e conferida com uma
biblioteca de referência. Cada pasta abaixo é um trabalho, com o seu README, o seu `work.toml` e os seus
testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [linear-algebra](linear-algebra/README.pt-BR.md) | o pacote `linear_algebra` e uma ferramenta de terminal: eliminação de Gauss com pivoteamento parcial, impressa etapa por etapa; LU com determinantes e inversas; Cholesky; QR por reflexões de Householder; mínimos quadrados pelas equações normais e por QR; o método da potência, a iteração inversa e a deflação; números de condição com as matrizes de Hilbert e de Läuchli; cada rotina comparada com o NumPy em matrizes aleatórias, e cronometrada contra ele | `python` |

Da raiz do repositório:

```sh
./run mathematics-for-computing/linear-algebra test                                        # ruff e os 103 testes
./run mathematics-for-computing/linear-algebra demo                                        # nove cenas, cada uma conferida com o NumPy
./run mathematics-for-computing/linear-algebra run solve examples/potion-shop.txt --steps   # a eliminação, etapa por etapa
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README do trabalho dá os comandos
nativos.

Os trabalhos desta área são escritos em Python com NumPy, a linguagem dos trabalhos de aprendizado de máquina
que se apoiam neles: o pacote `linear_algebra` é feito para ser importado pela [regressão linear](../self-study/machine-learning/linear-regression/README.pt-BR.md) e pela análise
de componentes principais dos estudos de aprendizado de máquina.

## Conceitos

| Texto | O que explica |
|---|---|
| [Álgebra linear no computador](notes/linear-algebra.pt-BR.md) | a eliminação de Gauss e por que ela pivoteia, LU com determinantes e inversas, números de condição e estabilidade regressiva, mínimos quadrados pelas equações normais, Cholesky e QR de Householder, e autovalores pelo método da potência, pela iteração inversa e pela deflação, com um exemplo resolvido de cada um nas matrizes de exemplo |

Os livros e artigos estão nas
[referências de matemática para computação](../docs/references/mathematics-for-computing.md).
