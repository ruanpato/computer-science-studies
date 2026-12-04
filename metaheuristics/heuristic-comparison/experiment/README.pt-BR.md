[English](README.md) · **Português**

# As execuções por trás da comparação

O experimento que a [pasta acima](../README.pt-BR.md) analisa: oito buscas, 24 mapas, 15 execuções de cada uma, e três arquivos CSV com o
que aconteceu. Um comando os faz outra vez, e o teste compara cada byte.

| | |
|---|---|
| Área | [Meta-heurísticas](../../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.11 ou mais novo, só com a biblioteca padrão; o comando `tsp` do [travelling-salesman](../../travelling-salesman/README.pt-BR.md), em C++17; Make |
| Roda em | `c-cpp` |

É um trabalho à parte porque o `tsp` precisa de um compilador de C++, e a imagem do trabalho em Python não tem nenhum.

## O que pede

- um arquivo que diz o que é rodado, escrito antes das execuções;
- um comando que o roda;
- resultados brutos que qualquer pessoa pode fazer de novo e analisar de outro jeito.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run metaheuristics/heuristic-comparison/experiment test      # roda tudo outra vez, e compara com os arquivos guardados
./run metaheuristics/heuristic-comparison/experiment run       # roda tudo, e escreve os arquivos
./run metaheuristics/heuristic-comparison/experiment shell     # um shell na imagem c-cpp
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. As 2.880 execuções levam cerca de um minuto em 16 processadores que
também faziam outras coisas. Não há `demo`: a interface é a da pasta acima.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | G++ com C++17, Make e Python 3.11 ou mais novo | `make`, e depois `python3 record.py --check` |
| macOS | as ferramentas de linha de comando do Xcode e Python 3.11 ou mais novo | os mesmos |
| Windows | WSL, com os pacotes do Linux | os mesmos |

Os comandos rodaram no contêiner, com GCC 14 e Python 3.13. Nada rodou nativamente.

### Exemplo

```text
$ python3 record.py --check
ok      instances.csv: 24 lines, the same again
ok      runs.csv: 2,880 lines, the same again
ok      curves.csv: 4,800 lines, the same again
```

## Os arquivos

`plan.toml` tem as instâncias, as técnicas, o orçamento, as execuções, as instâncias com curvas e as regras da análise. Os comentários
dele dizem o que cada coisa quer dizer. O nome de uma instância é como fazê-la: `uniform-50-101` é `tsp generate uniform 50 --seed 101`.
Os mapas em si não estão guardados, e `record.py` os escreve em `build/instances/`.

| Arquivo | Linhas | Colunas |
|---|---:|---|
| `instances.csv` | 24 | `instance,kind,cities,seed,bound`, em que nenhum percurso é mais curto do que o limite `bound` (`tsp bound`) |
| `runs.csv` | 2.880 | `instance,cities,technique,seed,budget,reads,candidates,cost,reference,reference_from`, como `tsp compare --csv` escreve; as duas últimas estão vazias, porque os percursos mais curtos não são conhecidos |
| `curves.csv` | 4.800 | `instance,technique,seed,budget_used,cost`, como `tsp compare --curves` escreve: o melhor custo depois de cada vigésimo do orçamento, para duas instâncias |

Outro plano vai em outra pasta:

```sh
python3 record.py --plan my-plan.toml --out build/mine
```

## Conceitos

- **Um plano que vem antes.** Quem vê os resultados sempre consegue achar uma análise que goste deles. O plano é um arquivo, e o histórico
  do repositório o tem antes dos resultados.
- **Execuções que podem ser repetidas.** Uma execução depende da sua instância, técnica, orçamento e semente, e de mais nada: nem do
  número de threads, nem da ordem.

O texto de conceitos dos dois trabalhos é [Comparar heurísticas](../../notes/comparing-heuristics.pt-BR.md).

## Testes

`record.py --check` compila o `tsp` a partir dos fontes do `travelling-salesman`, faz as instâncias, roda tudo em `build/again/` e compara
cada arquivo com o guardado. Quando um arquivo difere, diz quantas linhas de cada técnica diferem.

```sh
./run metaheuristics/heuristic-comparison/experiment test
```

Se o `tsp` mudar o que uma busca faz, este teste falha, e os arquivos, os relatórios e os READMEs da pasta acima precisam acompanhar.

## Limitações

- `annealing` e `ants` chamam `exp` e `pow`, cujo último bit pode depender do processador e da biblioteca matemática. Em x86-64 a checagem
  quer todas as linhas iguais, e elas foram, também com as instruções de multiplicação e soma juntas da glibc desligadas por
  `GLIBC_TUNABLES`. Em outros processadores, linhas só dessas duas técnicas podem diferir, e a checagem diz quantas. Ela não foi rodada
  em nenhum.
- Os arquivos não têm tempos. O orçamento é contado em olhadas numa distância, e o README do `tsp` diz por quê.

## Referências

- REINELT, G. TSPLIB—A Traveling Salesman Problem Library. ORSA Journal on Computing, 3(4), 1991. DOI 10.1287/ijoc.3.4.376. O formato
  das instâncias.
- HOOKER, J. N. Testing heuristics: We have it all wrong. Journal of Heuristics, 1(1), 1995. DOI 10.1007/BF02430364.

Veja as [referências de meta-heurísticas](../../../docs/references/metaheuristics.md).
