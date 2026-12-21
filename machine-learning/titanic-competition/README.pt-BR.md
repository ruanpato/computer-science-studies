[English](README.md) · **Português**

# Competição Titanic no Kaggle

Uma solução de ponta a ponta da competição de introdução "Titanic - Machine Learning from Disaster" do
Kaggle: quem sobreviveu ao naufrágio, previsto a partir da lista de passageiros. O trabalho descreve as
listas, deriva atributos do nome, da família e da cabine, compara oito modelos por validação cruzada
estratificada em pipelines do scikit-learn com sementes fixas, e grava o arquivo de envio com um comando,
conferido contra o formato antes de ser enviado. Cada envio fica registrado em [submissions.md](submissions.md).

| | |
|---|---|
| Área | [Aprendizado de máquina](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.10 ou mais novo; scikit-learn, NumPy, SciPy e matplotlib; ruff; unittest |
| Roda em | `python` |

O Python e o scikit-learn deixam o trabalho ao lado dos modelos clássicos do
[estudo de aprendizado de máquina](../../self-study/machine-learning/README.pt-BR.md), e o mesmo pacote roda
dentro do notebook que as regras da competição pedem no Kaggle. Ele aplica a prática de validação que o
[estudo de validação de modelos](../../self-study/machine-learning/model-validation/README.pt-BR.md) cobre:
folds estratificados, cada passo ajustado dentro dos folds, e uma estimativa aninhada para um modelo
ajustado por busca.

## O que pede

Construir um classificador de sobrevivência com os dados da competição e levá-lo pelo processo de envio do
Kaggle.

- ler as regras da competição antes de começar e segui-las: uma conta por pessoa, um limite diário de envios,
  nada de rotular à mão, nada de conhecimento externo sobre quem sobreviveu;
- baixar os dados com um script que usa as credenciais do Kaggle do mantenedor, guardadas fora do
  repositório, e conferir um checksum; nunca versionar os dados;
- explorar os dados, com gráficos da sobrevivência pelas variáveis principais;
- preencher os campos vazios, codificar as categorias e derivar atributos como o tamanho da família e o
  pronome de tratamento no nome;
- comparar vários modelos com validação cruzada estratificada em pipelines do scikit-learn;
- gravar o arquivo de envio com um comando e conferi-lo contra o formato esperado;
- enviar pela conta do mantenedor só depois de perguntar, fazer um commit antes de cada envio e registrar o
  seu score público com a data, já que o Kaggle tira os scores do placar depois de dois meses;
- compartilhar o mesmo código como um notebook público da competição no Kaggle.

## Como rodar

### Os arquivos da competição

Os arquivos pertencem à competição, e as regras dela permitem usá-los só para a competição e para trabalho
acadêmico não comercial, e não repassá-los; por isso eles não estão no repositório, nem nenhuma linha deles.
Eles vêm como `titanic.zip`, de 34.877 bytes, com `train.csv` (891 passageiros com o resultado), `test.csv`
(418 passageiros sem ele) e `gender_submission.csv` (um envio de exemplo). Para obtê-los, entre na competição
no Kaggle (a página pede que se aceitem as regras) e então:

```sh
# baixe titanic.zip da página Data da competição e, a partir da raiz do repositório:
uv run --no-project machine-learning/titanic-competition/fetch.py --zip CAMINHO/titanic.zip

# ou, com o token da API do Kaggle configurado como o cliente do Kaggle documenta, fora do repositório:
uv run --no-project machine-learning/titanic-competition/fetch.py
```

O `fetch.py` roda no host, não no contêiner. Sem `--zip`, ele chama `kaggle competitions download -c
titanic` do pacote `kaggle` 2.2.5 pelo `uvx`, que baixa esse pacote e as suas dependências do PyPI; o script
nunca lê o token. Ele guarda o zip em `data/titanic/`, que o Git ignora, só quando os SHA-256 de `train.csv`
e `test.csv` são os de [datasets](../../docs/datasets.md), e o programa os confere de novo antes de cada
leitura. `fetch.py --check` confere o arquivo que está lá.

Sem os arquivos, `--synthetic` usa o Gravy Boat: 600 passageiros inventados com resultado e 300 sem, sorteados
por [`titanic/synthetic.py`](titanic/synthetic.py) a partir de uma regra de sobrevivência inventada. Os testes
e a demo não precisam de mais nada; os testes que leem os arquivos da competição rodam quando eles foram
baixados.

### Em contêiner

A partir da raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira
configuração):

```sh
./run machine-learning/titanic-competition test                  # ruff e todos os testes
./run machine-learning/titanic-competition demo                  # sete cenas, sem entrada
./run machine-learning/titanic-competition run describe          # as listas, campos vazios, sobrevivência por variável
./run machine-learning/titanic-competition run plots             # gráficos SVG em build/plots/
./run machine-learning/titanic-competition run features          # os atributos dos passageiros escritos à mão
./run machine-learning/titanic-competition run compare           # oito modelos, 5 folds repetidos 5 vezes
./run machine-learning/titanic-competition run ablation          # quais atributos ajudam a floresta aleatória
./run machine-learning/titanic-competition run tune              # busca aleatória do boosting, estimativa aninhada
./run machine-learning/titanic-competition run curve             # curva de aprendizado da floresta aleatória
./run machine-learning/titanic-competition run explain           # importância por permutação e erros por grupo
./run machine-learning/titanic-competition run predict --model boosting   # build/submission-boosting.csv
./run machine-learning/titanic-competition run validate build/submission-boosting.csv
./run machine-learning/titanic-competition run notebook --model boosting  # build/kaggle/titanic-competition.ipynb
./run machine-learning/titanic-competition run log               # os envios registrados, e quantos cabem hoje
./run machine-learning/titanic-competition shell                 # um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Todo comando aceita `--no-color` (ou a
variável `NO_COLOR`); os que leem dados aceitam `--synthetic` para o Gravy Boat ou `--data CAMINHO` para outro
`titanic.zip` ou uma pasta com `train.csv` e `test.csv`; os que fazem validação cruzada aceitam `--folds`,
`--repeats`, `--seed` (67 por padrão) e `--jobs`. `python -m titanic --help` lista tudo.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.10 ou mais novo e `pip install numpy scipy scikit-learn matplotlib`; ruff para as verificações de formato e lint | `python3 -m titanic compare`, `python3 -m titanic demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou `uv` | `uv run --no-project --with scikit-learn --with matplotlib python -m titanic compare` e o mesmo com `-m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, scikit-learn 1.9.1, NumPy
2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6). No host rodaram só `fetch.py --zip` e `fetch.py
--check`, com o Python 3.12 pelo `uv`; o download pelo cliente do Kaggle não rodou, já que os arquivos foram
baixados da página Data. O código usa `OneHotEncoder(sparse_output=...)`, que o scikit-learn tem desde a
versão 1.2; versões mais antigas não foram testadas.

### Exemplo

A comparação nos arquivos da competição (`run compare`, uns 13 segundos):

```text
Models on the passenger lists of the Kaggle competition
stratified 5-fold cross-validation, repeated 5 times, seed 67; engineered features; accuracy on each validation fold

model           mean     std     min     max  training      gap  seconds  what
------------  ------  ------  ------  ------  --------  -------  -------  -----------------------------------------------------------
boosting      0.8319  0.0267  0.7809  0.8764    0.9087  +0.0768      4.1  gradient boosting, 200 trees of depth 3, learning rate 0.05
forest        0.8276  0.0307  0.7709  0.8933    0.8750  +0.0474      6.7  random forest, 300 trees of depth at most 7
logistic      0.8272  0.0319  0.7598  0.8933    0.8387  +0.0115      0.5  logistic regression, L2 penalty, C = 1
svm           0.8263  0.0310  0.7709  0.8876    0.8471  +0.0208      0.8  support vector machine, RBF kernel, C = 1
tree          0.8139  0.0273  0.7765  0.8764    0.8620  +0.0480      0.4  decision tree, depth at most 5
knn           0.8110  0.0331  0.7528  0.8764    0.8350  +0.0240      0.5  k nearest neighbours, k = 15, on scaled features
sex-majority  0.7868  0.0282  0.7416  0.8315    0.7868  +0.0000      0.0  the most common outcome of each sex in the training rows
majority      0.6162  0.0024  0.6124  0.6180    0.6162  +0.0000      0.0  always the most common outcome of the training rows
```

Os seis modelos ficam a uns dois pontos uns dos outros, e o desvio padrão entre os folds é de uns três
pontos, então a ordem dos quatro primeiros não é decidida por esses folds; eles superam a regra "as mulheres
sobrevivem" por 2,4 a 4,5 pontos.

## A análise

`run describe` conta, sobre a lista de treino; aqui aparece cada grupo de cinco passageiros ou mais.

- **Campos vazios.** A idade está vazia para 177 de 891 passageiros na lista de treino e 86 de 418 na de
  teste, a cabine para 687 e 327, o porto para 2 e 0, e a tarifa para 0 e 1.
- **Sobrevivência.** 342 de 891 passageiros sobreviveram (38,4%).

| Variável | Taxa de sobrevivência por grupo |
|---|---|
| sexo | mulheres 74,2% (314), homens 18,9% (577) |
| classe do bilhete | 1ª 63,0% (216), 2ª 47,3% (184), 3ª 24,2% (491) |
| título | Mr 15,7% (517), Mrs 79,4% (126), Miss 70,3% (185), Master 57,5% (40), Rare 34,8% (23) |
| idade | 0–11: 57,4% (68), 12–17: 48,9% (45), 18–29: 35,1% (271), 30–44: 42,3% (215), 45–59: 40,4% (89), 60+: 26,9% (26), desconhecida: 29,4% (177) |
| família | sozinho 30,4% (537), 2 a 4: 57,9% (292), 5 ou mais: 16,1% (62) |
| porto | Cherbourg 55,4% (168), Queenstown 39,0% (77), Southampton 33,7% (644) |
| cabine | conhecida 66,7% (204), desconhecida 30,0% (687) |
| convés | B 74,5% (47), C 59,3% (59), D 75,8% (33), E 75,0% (32), A 46,7% (15), F 61,5% (13) |

O sexo e a classe carregam a maior parte; o título acrescenta a idade ao sexo (Master é um menino), uma idade
desconhecida vem com uma taxa menor, e 176 das 204 cabines conhecidas são da primeira classe, então o convés
quase só repete a classe. `run plots` desenha um gráfico SVG por variável e um das idades dos sobreviventes e
dos outros, em `build/plots/`.

## Atributos

O `FeatureBuilder` transforma as dez colunas brutas em onze atributos, e o seu `fit` aprende a preencher os
campos vazios só com as linhas de treino, então a validação cruzada os aprende de novo em cada parte de
treino:

| Atributo | De | Como |
|---|---|---|
| `pclass`, `sex` | classe, sexo | como categorias |
| `age` | idade, nome | uma idade vazia recebe a idade mediana do título do passageiro nas linhas de treino |
| `age_missing` | idade | 1 quando a idade estava vazia |
| `fare` | tarifa, classe | $\log(1 + \text{tarifa})$; uma tarifa vazia recebe a tarifa mediana da classe |
| `embarked` | porto | um porto vazio recebe o mais comum |
| `title` | nome | o pronome de tratamento entre a vírgula e o ponto: Mr, Mrs (e Mme), Miss (e Mlle, Ms), Master, e Rare para todos os outros |
| `family_size` | irmãos e cônjuges, pais e filhos | as duas contagens mais um |
| `family` | o mesmo | sozinho, pequena (2 a 4), grande (5 ou mais) |
| `cabin_known`, `deck` | cabine | se há uma cabine escrita, e a letra da primeira |

O `make_encoder` então escala os números para média 0 e variância 1 e codifica as categorias em one-hot;
uma categoria que o `fit` não viu vira só zeros. `run ablation` mede cada atributo: a floresta aleatória cai
de 0,8276 para 0,8211 com os sete atributos básicos, e a regressão logística de 0,8272 para 0,7944; sem o
título elas perdem 0,9 e 1,5 ponto, enquanto tirar o tipo de família ou o convés as move menos de meio ponto
para um lado ou para o outro.

## Conceitos

- **Pipelines e vazamento**: cada passo que aprende dos dados (preenchimento, escala, codificação, o modelo)
  fica num único `Pipeline`, para que a validação cruzada o ajuste só nos folds de treino e o fold de
  validação continue não visto.
- **k-fold estratificado**: os passageiros são embaralhados e cortados em $k$ folds que mantêm a fração de
  sobreviventes; cada fold é medido por um modelo ajustado nos outros $k-1$, e repetir com outros
  embaralhamentos dilui um corte de sorte. A estimativa é a média $\bar a = \frac{1}{kr}\sum a_i$ das $kr$
  acurácias dos folds.
- **Linhas de base**: a classe majoritária (61,6%) e a maioria de cada sexo (78,7%) dizem quanto um modelo
  acrescenta.
- **Validação cruzada aninhada**: uma busca que escolhe o melhor de muitos ajustes pelos mesmos folds que o
  medem é otimista; repetir a busca inteira dentro de cada fold externo dá uma estimativa em dados que a busca
  nunca viu.
- **Curvas de aprendizado e importância por permutação**: a acurácia conforme os folds de treino crescem, e
  a queda da acurácia quando uma coluna é embaralhada entre os passageiros de um fold de validação.

A explicação completa, com exemplos resolvidos sobre os passageiros escritos à mão, está em
[Aprendizado supervisionado numa tabela](../notes/supervised-learning-on-a-table.pt-BR.md).

## Testes

`tests/run-tests.sh` roda `ruff format --check`, `ruff check` e os 85 testes de `tests/` com unittest, 79 sem
os arquivos da competição e 6 que os leem:

- `test_data.py`: o leitor das listas sobre os passageiros escritos à mão de
  [samples/gravy-boat.csv](samples/gravy-boat.csv) (campos vazios, tipos, linhas ruins com os seus números de
  linha), e a conferência de um zip ou de uma pasta contra os SHA-256;
- `test_features.py`: títulos e os seus grupos, tipos de família, conveses, as medianas que o `fit` aprende,
  e o preenchimento de um passageiro novo com o que o `fit` aprendeu e só com isso;
- `test_models.py`: cada pipeline a partir das colunas brutas, folds estratificados, "a mesma semente dá os
  mesmos scores", um preenchimento aprendido de novo em cada parte de treino, a ablação, a busca, a curva de
  aprendizado, a importância por permutação e os erros fora do fold, na viagem inventada;
- `test_submission.py`: o arquivo gravado e cada jeito de um arquivo quebrar o formato;
- `test_log.py`: [submissions.md](submissions.md) segue o seu formato, e linhas quebradas são apontadas;
- `test_notebook.py`: o notebook para o Kaggle traz o pacote byte a byte;
- `test_note.py`: os exemplos resolvidos do texto de conceitos, nas duas línguas, contra o programa;
- `test_fetch.py`: o `fetch.py` confere um zip pelos arquivos de dentro, sem rede;
- `test_cli.py`: cada comando de ponta a ponta, os erros que dizem o que fazer, e a demo, que "roda sem
  entrada e passa em todas as suas verificações";
- `test_competition.py` (com os arquivos baixados): as contagens que este README relata, a validação cruzada e
  os bytes do envio reproduzíveis, um envio válido, e o notebook rodado do começo ao fim nos arquivos da
  competição.

Uma falha mostra o teste e a diferença; `build/unit.txt` guarda a execução inteira.

```sh
./run machine-learning/titanic-competition test
```

## Envios

Cada envio é um passo remoto pela conta do mantenedor, feito só com o sim do mantenedor para aquele envio.
Antes dele, `run predict` mostra o score da validação cruzada e o SHA-256 do arquivo e confere o seu formato,
e `run log` diz quantos envios do dia as regras ainda permitem. Depois dele, a data, o modelo, o assunto do
commit de onde o arquivo saiu, o SHA-256 e o score público vão para [submissions.md](submissions.md). O
SHA-256 identifica o arquivo, já que o mesmo código, os mesmos dados e a mesma semente gravam os mesmos bytes
de novo, enquanto o hash de um commit muda quando o histórico é rebaseado.

O primeiro envio, o gradient boosting com acurácia de 0,8319 na validação cruzada, fez 0,76315 na parte
pública da lista de teste, quase sete pontos abaixo e mais que o dobro da dispersão dos folds. A parte
pública tem algumas centenas de passageiros, então o score muda uma fração de ponto a cada passageiro; uma
diferença desse tamanho também diz que a lista de treino não é uma amostra perfeita da lista de teste, o que
uma validação cruzada sobre a lista de treino não consegue ver.

## O notebook no Kaggle

As regras pedem que o código compartilhado em público seja compartilhado também no Kaggle, num notebook da
competição. `run notebook --model boosting` grava `build/kaggle/titanic-competition.ipynb`: a sua primeira
célula grava este pacote, byte a byte, na pasta de trabalho, e as células seguintes rodam `describe`, `compare`
e `predict` sobre os arquivos da competição em `/kaggle/input`, gravando `submission.csv`. Quem publica é o
mantenedor: um notebook da competição (a aba Code dela) com o conteúdo deste arquivo, rodado no Kaggle e
salvo como versão pública. O código é MIT, como o resto deste repositório, e o notebook no Kaggle fica sob a
licença Apache 2.0, como todo notebook público de lá. As regras aceitam as duas: pedem uma licença reconhecida
pela Open Source Initiative que não limite o uso comercial.

O notebook deste trabalho no Kaggle é o
[Titanic: features, cross-validation and submission](https://www.kaggle.com/code/ruanpato/titanic-features-cross-validation-and-submission).
A versão 2 rodou lá em 21 de dezembro de 2026 (UTC), do início ao fim em 82 segundos, com o Python 3.13 e sem
acelerador nem internet. Os arquivos da competição estavam em `/kaggle/input/competitions/titanic`; o `compare`
deu ao boosting uma acurácia média de 0,8317 (desvio padrão 0,0265), contra 0,8319 (0,0267) no contêiner, e o
`submission.csv` saiu com o SHA-256 do envio 1 do [submissions.md](submissions.md).

## Limitações

- Os arquivos da competição não estão no repositório, pelas regras dela; quem roda o trabalho precisa de uma
  conta do Kaggle que tenha entrado na competição.
- A lista de teste é pequena: 418 passageiros, dos quais o score público usa uma parte, então um passageiro a
  mais ou a menos certo mexe o score em cerca de meio ponto; as diferenças entre os melhores modelos são
  menores que isso.
- As acurácias dos folds dividem passageiros, então o seu desvio padrão não é o erro da média, e a comparação
  não testa se um modelo é melhor que outro.
- Nenhum atributo vem do bilhete (passageiros que dividem um) nem do sobrenome (famílias): calculá-los sobre
  as listas de treino e de teste juntas usaria a lista de teste no ajuste.
- A idade de um passageiro sem idade é uma mediana por título, não um modelo de idade.
- A busca cobre um modelo de cada vez, com orçamento de 20 ajustes; a estimativa aninhada é relatada, mas o
  `predict` usa o ajuste padrão.
- O download pelo cliente do Kaggle não rodou; os arquivos deste trabalho vieram da página Data.
- O notebook rodou no Kaggle duas vezes, em 7 e 21 de dezembro de 2026, no ambiente daqueles dias: a acurácia
  média da validação cruzada diferiu da do contêiner na quarta casa decimal e o `submission.csv` saiu igual nas
  duas, mas outras versões de Python ou de scikit-learn lá podem dar outros números.

## Além do enunciado

- **Uma busca de hiperparâmetros com orçamento e semente fixos**, com a sua estimativa aninhada: `run tune`
  (boosting: 0,8306 com o ajuste padrão, 0,8328 para o melhor ajuste nos folds que o escolheram, 0,8316
  aninhada).
- **Uma curva de aprendizado**: `run curve --model boosting`; a diferença entre treino e validação cai de 24
  pontos com 71 passageiros para 8 com 712, enquanto a validação sobe de 0,759 para 0,828.
- **Importância dos atributos e análise de erros**: `run explain --model boosting`. Embaralhar o nome, e com
  ele o título, custa 17 pontos; o sexo sozinho, só 2,5, já que o título também o carrega. Fora do fold, o
  modelo acerta 94,7% das mulheres da primeira classe e 89,6% dos homens da terceira, mas 68,1% das mulheres
  da terceira classe e 59,8% dos homens da primeira, os dois grupos cuja sobrevivência fica mais perto de
  meio a meio.
- **Uma ablação dos atributos**: `run ablation`, o conjunto básico, o conjunto derivado e o conjunto derivado
  sem cada atributo novo.
- **Passageiros inventados com uma regra conhecida**, para testar o pipeline inteiro sem os arquivos da
  competição: `--synthetic`.
- **O notebook montado a partir do próprio pacote**, testado byte a byte e rodado de ponta a ponta:
  `run notebook`.
- **Uma demonstração em sete cenas**, cada uma com a sua verificação:
  `./run machine-learning/titanic-competition demo`.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
- JAMES, G.; WITTEN, D.; HASTIE, T.; TIBSHIRANI, R. An Introduction to Statistical Learning. 2. ed.
  Springer, 2021.
- BREIMAN, L. Random Forests. Machine Learning, 45(1), 2001.
- FRIEDMAN, J. H. Greedy function approximation: a gradient boosting machine. The Annals of Statistics,
  29(5), 2001.
- CORTES, C.; VAPNIK, V. Support-vector networks. Machine Learning, 20(3), 1995.
- COVER, T.; HART, P. Nearest neighbor pattern classification. IEEE Transactions on Information Theory,
  13(1), 1967.
- VARMA, S.; SIMON, R. Bias in error estimation when using cross-validation for model selection. BMC
  Bioinformatics, 7, 2006.
- scikit-learn 1.9: Cross-validation, Tuning the hyper-parameters, Pipelines and composite estimators,
  Permutation feature importance. Kaggle: as regras e a página de dados da competição.

Veja as [referências de aprendizado de máquina](../../docs/references/machine-learning.md) para os ISBNs, DOIs
e links.
