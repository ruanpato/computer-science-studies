[English](README.md) · **Português**

# Divisor de tropas

Um script em Python que lê as tropas de um exército do `troops.in`, pergunta quantos comandantes há e
divide cada tropa entre eles pela divisão inteira, com o resto indo para o primeiro comandante. Foi começado
para o jogo de estratégia Rise of Kingdoms, e mostra quociente e resto em ação.

| | |
|---|---|
| Área | [Estudo por conta própria](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3, ruff |
| Roda em | `python` |

## O que pede

Dividir um exército entre comandantes de modo que cada um receba uma parte de cada tropa.

- ler as tropas do `troops.in`, uma por linha no formato `tipo-nome-quantidade-nível`, e listá-las com o seu
  total;
- ler o número de comandantes;
- dar a cada comandante o quociente de cada tropa, e ao primeiro também o resto;
- imprimir uma tabela com as tropas do primeiro comandante e uma com as de cada um dos outros, por nível,
  com os seus totais.

O arquivo de exemplo tem doze tropas do jogo, em português: infantaria, cavalaria, arquearia e cerco nos
níveis 1 a 3, 334243 ao todo.

## Como rodar

### Em container

Na raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) explica a preparação da primeira vez):

```sh
./run self-study/troop-splitter test             # confere o formato, o lint e cinco execuções
echo 3 | ./run self-study/troop-splitter run     # divide o troops.in entre três comandantes
./run self-study/troop-splitter shell            # abre um terminal na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Sem o `echo`, o script espera o número
no aviso `Number of commanders:`.

### Nativo

Nesta pasta, que tem o `troops.in`:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | Python 3 do gerenciador de pacotes; `ruff` para os testes | `echo 3 \| python3 troops.py`, e `sh tests/run-tests.sh` |
| macOS | Python 3 do [python.org](https://www.python.org/downloads/) ou do Homebrew | `echo 3 \| python3 troops.py` |
| Windows | Python 3 do [python.org](https://www.python.org/downloads/) | `echo 3 \| py troops.py` |

O script usa só a biblioteca padrão e abre o `troops.in` da pasta atual. Os testes chamam o interpretador como
`python`. Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows.

### Exemplo

O fim de uma execução com três comandantes, depois da lista de tropas e das linhas em branco que limpam a
tela:

```text
$ echo 3 | python3 troops.py
 |Infantry         |Cavalry                |Archers                |Siege

|   Commander 1                           |

1|Guerreiro 5712 |Tropeiro 5229 |Atirador 6143 |Aríete 6143
2|Espadachim 11279 |Cavalaria Ligeira 12712 |Arqueiro 11897 |Arcubalista 14822
3|Lanceiro 10792 |Cavalaria Pesada 9551 |Arqueiro Composto 9453 |Mangonel 7688
| Total = 111421

| Other Commanders                      |

1|Guerreiro 5710 |Tropeiro 5229 |Atirador 6142 |Aríete 6141
2|Espadachim 11279 |Cavalaria Ligeira 12711 |Arqueiro 11897 |Arcubalista 14821
3|Lanceiro 10792 |Cavalaria Pesada 9550 |Arqueiro Composto 9452 |Mangonel 7687
| Total = 111411
```

## Conceitos

- **Quociente e resto.** $a = k \cdot q + r$ com $0 \le r < k$; em Python, `a // k` e `a % k`. O primeiro
  comandante recebe $q + r$ de cada tropa e os outros $q$, então nenhuma tropa se perde e o primeiro tem no
  máximo $k - 1$ a mais de cada uma.
- **Ordenar por uma chave.** Cada tabela lista as tropas de um comandante ordenadas por nível com
  `sorted(..., key=Troop.get_level)`, quatro por linha, uma linha por nível.

A explicação completa, com a divisão entre três comandantes resolvida, está em
[subconjuntos, sequências e partilhas](../notes/subsets-sequences-and-shares.pt-BR.md#partilhar-pela-divisão-inteira).

## Testes

O `tests/run-tests.sh` compara com `tests/expected/`:

- `format` e `lint`: o script segue o `ruff format` e passa no `ruff check` com as configurações do
  [ruff.toml](ruff.toml);
- `commanders-0` a `commanders-3`: a saída inteira para 0 a 3 comandantes, com um `|` no fim de cada linha, e
  o código de saída;
- `empty-file`: com um `troops.in` vazio, o script diz `Empty file.` e para.

```sh
./run self-study/troop-splitter test
```

Uma conferência que falha mostra a diferença entre o arquivo esperado e o que o script imprimiu.

## Limitações

- Só aparecem o primeiro comandante e um dos outros, já que os outros recebem todos o mesmo.
- O primeiro comandante pode receber até $k - 1$ a mais de cada tropa; espalhar o resto um a um, ou pelo nível
  das tropas como estava planejado, não foi escrito.
- Os comandantes têm números como nome, e a capacidade e o nível deles ficam fixos em 100000 e nunca são usados.
- O script imprime 200 linhas em branco para limpar a tela antes das tabelas.
- O `troops.in` é lido da pasta atual, só com esse nome; uma linha que não tenha quatro campos separados por
  `-`, ou uma entrada que não seja um número, para o script com um `ValueError`.
- A interface gráfica em Kivy e os comandos de voz que estavam planejados não têm código. A parte de voz está
  descrita em [comandos de voz](../algorithms-basics/py_implementations/voice_recognition/README.pt-BR.md).

## Referências

- Documentação do Python 3.14, operações aritméticas binárias, para `//` e `%`.

Onde e quando ela foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
