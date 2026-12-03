[English](README.md) · **Português**

# Matemática para computação

A matemática com que as outras áreas do repositório calculam, escrita como código e conferida com uma
biblioteca de referência. Cada pasta abaixo é um trabalho, com o seu README, o seu `work.toml` e os seus
testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [linear-algebra](linear-algebra/README.pt-BR.md) | o pacote `linear_algebra` e uma ferramenta de terminal: eliminação de Gauss com pivoteamento parcial, impressa etapa por etapa; LU com determinantes e inversas; Cholesky; QR por reflexões de Householder; mínimos quadrados pelas equações normais e por QR; o método da potência, a iteração inversa e a deflação; números de condição com as matrizes de Hilbert e de Läuchli; cada rotina comparada com o NumPy em matrizes aleatórias, e cronometrada contra ele | `python` |
| [numerical-methods](numerical-methods/README.pt-BR.md) | o pacote `numerical_methods` e uma ferramenta de terminal que lê fórmulas e arquivos de matrizes: bisseção, Newton e o método da secante; Gauss-Seidel com as suas condições de convergência; interpolação nas formas de Lagrange e de Newton; as regras do trapézio e de Simpson; Euler, Runge-Kutta e um passo adaptativo; a ordem de cada um medida ao lado da teórica, e o ponto em que o arredondamento passa a dominar, em oito gráficos; cada maneira de cada método falhar; cada rotina comparada com o SciPy | `python` |
| [discrete-mathematics](discrete-mathematics/README.pt-BR.md) | o pacote `discrete` e uma ferramenta de terminal: permutações, grupos e coeficientes binomiais, listados e contados; seis recorrências e os números de Stirling dos dois tipos ao lado das suas formas fechadas e funções geradoras; três identidades para $n$ pequeno, com as demonstrações por indução no texto; o algoritmo de Euclides, potências e inversos modulares, o teorema chinês do resto, e um RSA pequeno visto número por número | `python` |

Da raiz do repositório:

```sh
./run mathematics-for-computing/linear-algebra test                                        # ruff e os 103 testes
./run mathematics-for-computing/linear-algebra demo                                        # nove cenas, cada uma conferida com o NumPy
./run mathematics-for-computing/linear-algebra run solve examples/potion-shop.txt --steps   # a eliminação, etapa por etapa
./run mathematics-for-computing/numerical-methods test                                     # ruff e os 141 testes
./run mathematics-for-computing/numerical-methods demo                                     # nove cenas, cada uma conferida
./run mathematics-for-computing/numerical-methods run root "cos(x) - x" --start 1          # Newton numa fórmula digitada
./run mathematics-for-computing/discrete-mathematics test                                  # ruff e os 76 testes
./run mathematics-for-computing/discrete-mathematics demo                                  # oito cenas, cada uma conferida
./run mathematics-for-computing/discrete-mathematics run rsa                               # uma chave pequena, uma mensagem e a volta dela
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

Os trabalhos de álgebra linear e de métodos numéricos são escritos em Python com NumPy, a linguagem dos trabalhos de aprendizado de máquina
que se apoiam neles: o pacote `linear_algebra` é feito para ser importado pela [regressão linear](../self-study/machine-learning/linear-regression/README.pt-BR.md) e pela análise
de componentes principais dos estudos de aprendizado de máquina, e pelos métodos numéricos, que tiram dele as soluções diretas a
que as iterações têm que chegar. O de matemática discreta só precisa da biblioteca padrão do Python, porque os inteiros dele não têm
tamanho.

## Conceitos

| Texto | O que explica |
|---|---|
| [Álgebra linear no computador](notes/linear-algebra.pt-BR.md) | a eliminação de Gauss e por que ela pivoteia, LU com determinantes e inversas, números de condição e estabilidade regressiva, mínimos quadrados pelas equações normais, Cholesky e QR de Householder, e autovalores pelo método da potência, pela iteração inversa e pela deflação, com um exemplo resolvido de cada um nas matrizes de exemplo |
| [Métodos numéricos](notes/numerical-methods.pt-BR.md) | a ordem de convergência e o piso que o arredondamento põe embaixo dela, bisseção, Newton e o método da secante, Gauss-Seidel e o raio espectral, as formas de Lagrange e de Newton com o fenômeno de Runge, as regras do trapézio e de Simpson, Euler e Runge-Kutta, problemas rígidos, e a descida do gradiente como o método de Euler, com as fórmulas, os gráficos e um exemplo resolvido de cada um |
| [Contagem, recorrências e indução](notes/counting-and-recurrences.pt-BR.md) | quatro maneiras de tomar $k$ de $n$ coisas, o triângulo de Pascal, como resolver uma recorrência desenrolando, pelas diferenças e incluindo e excluindo, os números de Stirling dos dois tipos, funções geradoras, e demonstrações completas por indução de três identidades, ao lado de um palpite que vale em cinco casos e é falso |
| [Aritmética modular, até um RSA pequeno](notes/modular-arithmetic.pt-BR.md) | o algoritmo de Euclides e a forma estendida dele, inversos, potências por quadrados, o teorema chinês do resto, por que uma mensagem do RSA volta, a decifração em metades, e o que falta a um RSA pequeno |

Os livros e artigos estão nas
[referências de matemática para computação](../docs/references/mathematics-for-computing.md).
