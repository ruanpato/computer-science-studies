[English](README.md) · **Português**

# Síntese de fala: do gTTS e do pyttsx3 ao Coqui TTS e ao Piper

Vozes que dizem textos em português, e um jeito de compará-las. O Bip-Bop é um sintetizador de formantes escrito do zero,
com regras da escrita aos sons e alguns ressonadores. O Piper e um modelo do Coqui TTS são vozes neurais que rodam no
processador, sem internet. O pyttsx3 usa a voz do sistema, e o gTTS, um serviço do Google. Todas dizem as mesmas vinte
frases, e três reconhecedores escrevem o que entenderam.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), fala (TTS e STT) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy e SciPy; piper-tts 1.8.0, ONNX Runtime 1.32.0 e pyttsx3 2.99 para as outras vozes; gTTS 2.5.4 fora do contêiner; matplotlib para os arquivos SVG; ruff; unittest |
| Roda em | `python`, com vozes e reconhecedores buscados por `tools/fetch_dataset.py` |

O Python tem um pacote para cada ferramenta, e os dois trabalhos vizinhos que este usa estão escritos nele: o de
[processamento de sinais](../signal-processing/README.pt-BR.md) dá o ressonador, o espectrograma e os arquivos WAV, e o de
[reconhecimento](../recognition/README.pt-BR.md) dá os ouvintes e a taxa de erro.

A pasta
[Comandos de voz para o divisor de tropas](../../algorithms-basics/py_implementations/voice_recognition/README.pt-BR.md)
tem um plano que cita o gTTS e o pyttsx3. Este trabalho roda ferramentas desse tipo por si sós; ele não implementa o plano.

## O que pede

Um estudo que responde quais ferramentas falam português, quais funcionam sem internet, quão rápida é cada uma e o quanto
ela é entendida.

- conferir a licença de cada ferramenta e de cada voz, e buscá-las com um script que confere a soma;
- um script por ferramenta, que diz as mesmas frases em português em arquivos WAV;
- o tempo de síntese e o fator de tempo real de cada uma;
- a qualidade, por um protocolo de escuta e transcrevendo o que foi dito;
- um sintetizador escrito do zero, comparado com uma referência nos mesmos dados.

## Como rodar

### Num contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira vez):

```sh
./run self-study/speech/synthesis test                        # o ruff e os 53 testes
./run self-study/speech/synthesis demo                        # seis cenas, cada uma conferida
./run self-study/speech/synthesis run list                    # as vozes, e o que está em data/
./run self-study/speech/synthesis run phones "O queijo custa R$ 4,50." --espeak   # os sons, ao lado dos do eSpeak NG
./run self-study/speech/synthesis run speak samples/sentences.txt --voice piper   # lê um arquivo de texto em build/speech.wav
./run self-study/speech/synthesis run compare                 # confere, mede e transcreve o que os scripts escreveram
./run self-study/speech/synthesis run score build/compare.json --worst 3          # as tabelas de novo, com as piores frases
./run self-study/speech/synthesis run score samples/invented.json                 # uma comparação inventada, sem vozes
./run self-study/speech/synthesis run spectrogram 5           # a mesma frase por cada voz, uma embaixo da outra
./run self-study/speech/synthesis run spectrogram 5 --svg build/five.svg          # o mesmo, como figura
./run self-study/speech/synthesis run blind                   # prepara uma sessão de escuta às cegas em build/blind
./run self-study/speech/synthesis run tally                   # conta os pontos dela
./run self-study/speech/synthesis shell                       # um shell na imagem python, para os scripts abaixo
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `--voice` escolhe uma voz, e `--no-color` (antes do
comando) ou a variável `NO_COLOR` desliga as cores; `python -m synthesis --help` lista os comandos. O `speak` lê um arquivo
de texto desta pasta, ou a entrada padrão com `-` no shell.

As vozes estão registradas em [`datasets.toml`](../../../datasets.toml) e descritas, com as licenças, em
[os datasets](../../../docs/datasets.md) (em inglês). Busque-as uma vez, a partir da raiz, fora do contêiner (134 MB, e
mais 124 MB para os reconhecedores do `compare`):

```sh
uv run tools/fetch_dataset.py piper-cadu-voice piper-cadu-config coqui-pt-voice coqui-pt-tokens
uv run tools/fetch_dataset.py vosk-small-pt whisper-tiny whisper-base
```

Depois disso nada usa a rede, que os contêineres do `./run` não têm. Sem os arquivos, os testes das vozes reais e as duas
últimas cenas da demonstração são pulados, e dizem o que buscar.

### Um script por ferramenta

Cada script diz as frases de [`samples/sentences.txt`](samples/sentences.txt) em `build/voices/<voz>/`, com um arquivo WAV
para cada uma e um `run.json` com os tempos. O Git ignora a pasta.

| Ferramenta | Script, a partir desta pasta | Sem internet | Licença do código | A voz e a licença dela |
|---|---|---|---|---|
| Bip-Bop, deste trabalho | `python scripts/bip_bop.py` | sim | MIT, como o repositório | regras, nenhuma gravação |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) 1.8.0 | `python scripts/piper_voice.py` | sim | GPL-3.0-or-later | `pt_BR-cadu-medium`, 63 MB, CC0 |
| [Coqui TTS](https://github.com/idiap/coqui-ai-TTS), o modelo dele em ONNX | `python scripts/coqui_onnx.py` | sim | MIT (ONNX Runtime); a biblioteca do Coqui é MPL-2.0 e não roda aqui | `tts_models/pt/cv/vits`, 71 MB, BSD-3-Clause; a conversão não declara nenhuma |
| [pyttsx3](https://github.com/nateshmbhat/pyttsx3) 2.99 | `python scripts/pyttsx3_voice.py` | sim | MPL-2.0 | a do sistema: eSpeak NG (GPL-3.0) no Linux, SAPI 5 no Windows |
| [gTTS](https://github.com/pndurette/gTTS) 2.5.4 | `uv run scripts/gtts_voice.py --send` | **não** | MIT | a do Google Tradutor, por um serviço que não é documentado |

- Os quatro primeiros rodam no shell do contêiner e aceitam `--repeat` e `--threads`.
- O Piper está vivo no repositório acima. O anterior, `rhasspy/piper`, com a licença MIT, está arquivado. Este trabalho
  importa o pacote e não o distribui.
- O Coqui TTS está vivo no fork do Idiap; o último commit do original é de agosto de 2024. Só o modelo roda aqui, convertido
  por outra pessoa, então a velocidade é a do modelo no ONNX Runtime e não a da biblioteca.
- O gTTS **envia cada frase ao Google**. Sem `--send`, o script mostra as frases e para. Ele roda fora do contêiner, e o
  `compare` transforma em WAV os arquivos MP3 que ele salva. O gTTS não tem vínculo com o Google, e o serviço pode mudar ou
  recusar.

A voz do pyttsx3 no contêiner é a `pt-br` do eSpeak NG 1.52.0, nas 200 palavras por minuto que o pyttsx3 ajusta. A chamada
dele que roda uma frase pode voltar antes de o eSpeak NG terminá-la, então este trabalho espera o fim.

O script do gTTS enviou as vinte frases **uma vez**, em 03/12/2026, do Windows. Os testes nunca enviam nada: eles o rodam sem
`--send`, e contra um pacote próprio que se recusa a falar.

### Nativamente

| Sistema | O que precisa | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy`; `piper-tts==1.8.0` para o Piper e para a comparação com o eSpeak NG, e ele traz o ONNX Runtime para o modelo do Coqui; `pyttsx3==2.99` e o eSpeak NG para a voz do sistema; `soundfile` para ler os arquivos MP3 do gTTS; matplotlib para `--svg`; `vosk==0.3.45` e `pywhispercpp==1.5.1` para os reconhecedores; ruff para as conferências de formato e lint | `python3 -m synthesis demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo; o pyttsx3 usa as vozes do sistema | os mesmos |
| Windows | o mesmo, no PowerShell, ou o uv; o pyttsx3 usa o SAPI 5 | `uv run --no-project --with numpy --with scipy python -m synthesis demo` e `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests`; some `--with piper-tts` para as vozes neurais |

O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, piper-tts 1.8.0, ONNX Runtime 1.32.0,
pyttsx3 2.99 com o eSpeak NG 1.52.0, ruff 0.17.6), com os arquivos em `data/` e sem eles. No Windows, com o Python
3.12.15, o NumPy 2.5.5 e o SciPy 1.18.1 e nenhum dos outros pacotes, os testes que não precisam deles passaram e 9 foram
pulados, e a demonstração passou com quatro cenas. As vozes que usam um pacote não foram rodadas fora do contêiner, menos
o gTTS, e nada foi rodado no Linux ou no macOS fora dele.

### Exemplo

```text
$ ./run self-study/speech/synthesis run phones "O pato pediu um café." --espeak
u
p 'a t u
p e dj 'i w
ũ
k a f 'é .

ref is eSpeak NG, and hyp the rules of this work
ref: u p a t u p e dj i u ũ k a f é
hyp: u p a t u p e dj i u ũ k a f é

0 of 15 phones differ: 0.0%
```

Uma linha por palavra, com `'` antes da vogal tônica. `dj` é o som de "dia" na maior parte do Brasil, e `é`, a vogal aberta
de "pé".

## A comparação

As frases são vinte, inventadas para este trabalho, com algarismos, dinheiro, uma porcentagem, perguntas e os sons que o
português tem e outras línguas não. Elas têm 163 palavras depois da normalização.

```sh
./run self-study/speech/synthesis shell
# no shell:
for s in bip_bop pyttsx3_voice piper_voice coqui_onnx; do python scripts/$s.py --repeat 5; done
python -m synthesis compare
```

O `compare` pega todas as vozes que têm arquivos. Para incluir o gTTS, rode o script dele fora do contêiner antes.

### Velocidade

O fator de tempo real, o tempo da síntese dividido pela duração do som, nas vinte frases. Cada tempo é a mediana de cinco
rodadas, e o tempo de carregar o modelo está à parte.

| Voz | 1 thread | 4 threads | Carregar o modelo | Duração das 20 frases |
|---|---:|---:|---:|---:|
| Bip-Bop | 0,008 | ele usa uma | nenhum | 66,0 s |
| pyttsx3, com o eSpeak NG | 0,004 | ele usa uma | 0,02 s | 49,3 s |
| Piper | 0,061 | 0,021 | 0,37 s | 57,9 s |
| Coqui, em ONNX | 0,061 | 0,021 | 0,62 s | 49,9 s |

Medido no contêiner num Intel Core i7-13620H de 13ª geração com 16 processadores lógicos, no Windows, com pouca coisa mais
rodando. Com uma thread, as duas vozes neurais falam umas 16 vezes mais rápido que uma pessoa falaria. Elas são o mesmo tipo
de rede, e os fatores são iguais; o Coqui fala mais depressa, então as frases dele levam menos tempo para fazer. O tempo do
Piper inclui transformar o texto em fones, o que o eSpeak NG faz, e o Coqui lê as letras.

O tempo do pyttsx3 é quase todo de espera. Cada frase levou uns 11 ms, e 10 deles são a pausa do laço dele. O eSpeak NG
terminou cada frase entre 1,4 e 2,5 ms depois da chamada, numa rodada.

O gTTS não está na tabela, porque o tempo dele é o da rede e o de um computador do Google. Os vinte pedidos, numa rodada só,
levaram 8,6 s para 85,5 s de som: de 0,32 a 0,65 s cada um, com o MP3 salvo, e sem a pausa de 1 s que o script faz entre eles.
Isso dá um fator de 0,100, numa conexão e num dia.

Todos os arquivos das cinco vozes passaram na conferência: pelo menos 40% acima de −45 dB, sem corte no fundo de escala, e
entre 30 e 250 ms por letra da frase. Um arquivo de silêncio não passa.

### O quanto elas são entendidas

A taxa de erro de palavras de cada reconhecedor em cada voz, no nível `numbers` do normalizador, com o intervalo de 95% de um
bootstrap sobre as frases:

| Voz | `vosk-small` | `whisper-tiny` | `whisper-base` |
|---|---|---|---|
| gTTS, pela rede | **11,7%** (5,8 a 18,5) | **22,7%** (14,8 a 31,6) | **9,2%** (2,6 a 17,4) |
| Piper | 20,9% (13,0 a 28,7) | 38,7% (26,1 a 51,6) | 28,2% (15,2 a 43,8) |
| Coqui, em ONNX | 41,7% (32,7 a 50,6) | 69,9% (54,8 a 85,8) | 55,2% (45,3 a 65,6) |
| pyttsx3, com o eSpeak NG | 87,7% (80,4 a 94,4) | 101,2% (86,6 a 118,1) | 97,5% (81,0 a 114,3) |
| Bip-Bop | 88,3% (83,7 a 92,9) | 105,5% (87,9 a 126,8) | 96,3% (81,7 a 111,7) |

- Os três reconhecedores põem o gTTS em primeiro, o Piper em segundo e o Coqui em terceiro. O gTTS tem menos erros que o Piper,
  por 9,2 pontos para o Vosk (2,5 a 16,7), 16,0 para o `whisper-tiny` (3,7 a 28,0) e 19,0 para o `whisper-base` (8,3 a 31,7). O
  `whisper-base` escreveu sem erro 13 das 20 frases dele, e 6 das do Piper.
- Entre as vozes que funcionam sem internet, o Piper é a mais entendida. Ele tem menos erros que o Coqui, por 20,9 pontos
  para o Vosk (14,3 a 28,2), 31,3 para o `whisper-tiny` (20,2 a 43,4) e 27,0 para o `whisper-base` (14,1 a 39,1).
- **As duas vozes de formantes quase não são entendidas pelos reconhecedores.** O Vosk acertou 20 das 163 palavras do
  Bip-Bop e 21 das do eSpeak NG, e nenhuma frase inteira de nenhum dos dois. Os erros do Bip-Bop menos os do eSpeak NG têm
  um intervalo com o zero dentro para os três: 0,6 ponto para o Vosk (−7,5 a 8,4), 4,3 para o `whisper-tiny` (−15,9 a
  27,6) e −1,2 para o `whisper-base` (−17,9 a 16,7).
- Isso não faz as duas iguais para uma pessoa. Um reconhecedor que erra quase todas as palavras não separa duas vozes, e ninguém
  as ouviu aqui.
- Parte dos erros é dos reconhecedores e das frases, em que uma capivara atrasa um ônibus e uma lhama é azul. Depois do
  Piper, o Vosk escreveu "a mais um na praça" para "a lhama azul na praça". Ninguém leu estas frases, então não se sabe
  aqui quantos erros uma voz humana teria. Em outras frases, lidas por pessoas, os mesmos reconhecedores têm [23,9%, 27,3%
  e 14,8%](../recognition/README.pt-BR.md#erros), e esses números não podem ser subtraídos destes.
- O `whisper-base`, que foi o melhor naquelas gravações, perde para o Vosk nas quatro vozes sem internet e não na do
  Google. As frases duram poucos segundos, e o Whisper lê janelas de 30. Se a razão é essa, não foi testado.
- A voz do Google também é a mais lenta: as mesmas frases duram 85,5 s, e 57,9 s com o Piper. Quanto da diferença nos erros vem
  disso, não foi testado.
- Ser entendida não é ser natural. Estes números não dizem nada sobre o quanto uma voz é agradável.

### Quem lê os números

"Cachorro-quente sem salsicha custa R$ 4,50." mostra os front ends. O Bip-Bop e o modelo do Coqui recebem "quatro reais e
cinquenta centavos" do normalizador do [reconhecimento](../recognition/README.pt-BR.md). O Piper recebe a frase como ela é,
e o eSpeak NG lê "real quatro vírgula cinquenta". Os três reconhecedores escreveram "custa real" depois de ouvir o Piper:
eles entenderam a voz, e a voz estava errada. A taxa de erro conta isso contra o Piper, e deve contar. O gTTS também envia a
frase como ela é, e o serviço a lê certo: os três escreveram quatro reais e cinquenta centavos, por extenso ou em
algarismos.

O pyttsx3 também envia a frase como ela é, ao eSpeak NG do Debian. Os fones dele para "R$ 4,50" são os de "real dólar
quatro vírgula cinquenta", uma palavra a mais que na cópia que o Piper traz.

### As regras e o eSpeak NG

Nas vinte frases, com os números por extenso, 14 de 658 fones são diferentes dos do eSpeak NG, **2,1%**: 11 substituições e 3
apagamentos. A maioria são as vogais "e" e "o", abertas ou fechadas, que a escrita não diz. O eSpeak NG é a referência aqui e
não a verdade; ele tem manias próprias.

```sh
python -m synthesis phones --espeak "$(cat samples/sentences.txt)" | tail -1        # no shell do contêiner
```

## O protocolo de escuta

Só pessoas podem dizer se uma voz é natural. **Ninguém ouviu as vozes para este README**, então não há resultado para
mostrar. Para fazer:

1. Gere os arquivos com os scripts acima, e rode `./run self-study/speech/synthesis run blind --sentences 5`. Todas as vozes
   dizem as mesmas 5 frases. Os arquivos recebem números em ordem sorteada e o mesmo nível de pico, e `key.json` diz quem
   falou.
2. Outra pessoa pode prepará-los. Quem ouve não abre `key.json`.
3. Use fones de ouvido e um lugar quieto. Ajuste o volume uma vez, com o primeiro arquivo, e não mexa mais.
4. Ouça cada arquivo no máximo duas vezes, sem ler as frases, e preencha a linha dele em `sheet.csv` com dois números
   inteiros:
   - `understood` (entendida): 5, todas as palavras de primeira; 4, todas as palavras com atenção; 3, uma ou duas palavras
     perdidas; 2, só algumas palavras; 1, nada;
   - `natural`: 5, uma pessoa; 4, quase uma pessoa; 3, claramente uma máquina, e agradável; 2, uma máquina, e cansativa; 1,
     insuportável.
5. Rode `./run self-study/speech/synthesis run tally`, que mostra a média e o erro-padrão de cada voz.

Com mais de uma pessoa ouvindo, prepare uma pasta para cada uma com outros `--seed` e `--out`, para a ordem mudar. O resultado
de uma pessoa só é uma opinião, e as frases ficam conhecidas depois das primeiras vozes: a ordem sorteada espalha isso entre
elas e não elimina.

## Conceitos

- **Front end.** Normalização, escrita em fones, acento tônico e as junções entre palavras. O Bip-Bop faz isso por regras, em
  tempo proporcional ao texto.
- **Síntese por formantes.** Um trem de pulsos na altura da voz, ou ruído, por uma cascata de ressonadores nos formantes de
  cada fone. Uma amostra custa um número fixo de operações.
- **VITS.** Uma rede só dos símbolos às amostras: um codificador de texto, um preditor de durações, um fluxo invertível e um
  decodificador, treinados como um autocodificador variacional condicional contra um discriminador. O Piper e o modelo do
  Coqui são os dois VITS; o Piper lê fones e o Coqui lê letras.
- **Inteligibilidade por um reconhecedor**, com o intervalo por bootstrap sobre as frases, e o **fator de tempo real**.

A explicação completa, com exemplos resolvidos, está em [Síntese de fala](../../notes/speech-synthesis.pt-BR.md).

### Para os próximos trabalhos

- `synthesis.engines.load(name).synthesise(text)` dá as amostras e a taxa delas, com a mesma chamada para todas as vozes;
- `synthesis.batch.read(folder)` dá o que um script escreveu, e `synthesis.check.inspect(speech, text)` diz se é fala;
- `synthesis.compare.run(names, recognisers)` mede vozes com qualquer reconhecedor que tenha `name` e `transcribe`.

## Testes

`tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 53 testes
de `tests/` com o unittest:

- `test_phones.py`: trinta palavras escritas à mão, o "s" sonoro entre palavras, as pausas e os números;
- `test_formants.py`: o primeiro formante de vogais e o lugar dos chiados, medidos nas amostras, a altura de uma pergunta, e as
  mesmas amostras para o mesmo texto;
- `test_batch.py`: a pasta de um script escrita e lida de volta, arquivos MP3 transformados em WAV, a conferência contra
  silêncio, corte e durações erradas, o que o modelo do Coqui recebe, o arquivo inteiro quando o eSpeak NG demora, e as vozes
  reais (pulados sem elas);
- `test_compare.py`: uma voz que assobia e um reconhecedor que repete uma frase, com os erros contados à mão, as regras
  contra o eSpeak NG, com no máximo 3% dos fones diferentes, e um início só do eSpeak NG em cada processo, não importa quem
  precise dele primeiro (pulados sem o Piper);
- `test_listening.py`: cada voz diz cada frase uma vez, o nível não entrega qual é a voz, e os pontos voltam para quem os
  ganhou;
- `test_cli.py`: os relatórios contra `tests/expected/`, um arquivo de texto lido em voz alta, as mensagens para entradas
  erradas, o script do gTTS sem internet, e a demonstração do começo ao fim.

```sh
./run self-study/speech/synthesis test
```

Uma conferência que falha mostra o que o comando dela escreveu, e cada teste diz numa frase o que mostra.

## Limitações

- O Bip-Bop é difícil de entender, como a tabela mostra. Os formantes são valores redondos que ninguém mediu, e os fones dele
  só conhecem os vizinhos por uma transição de 40 ms.
- As regras não distinguem o "e" e o "o" abertos dos fechados, e não conhecem o "x" de "táxi", palavras estrangeiras,
  abreviações nem datas. Elas seguem uma pronúncia do Brasil em que "tia" tem o som de "tchau" e o "s" final não chia.
- Os números são escritos no masculino, então o Bip-Bop e o modelo do Coqui dizem "dois galinhas".
- Vinte frases, com 163 palavras: os intervalos são largos.
- Uma voz de cada ferramenta. Outra voz do Piper, ou outro modelo do Coqui, daria outros números.
- A biblioteca do Coqui TTS não foi rodada. O tempo e a qualidade são os do modelo dela depois de uma conversão, com um front
  end escrito aqui.
- O ruído que as vozes neurais sorteiam tem uma semente fixa, então uma rodada se repete. Outra semente mudaria as palavras que
  os reconhecedores perdem, e isso não foi medido.
- Ninguém ouviu as vozes.
- Os reconhecedores sorteiam números, então o que eles escrevem depende do que ouviram antes. Os mesmos arquivos do Piper
  e do Coqui, ouvidos sem o pyttsx3 antes deles, deram taxas até 1,9 ponto longe das da tabela. A tabela inteira é de uma
  rodada só do `compare`, com as cinco vozes.
- O pyttsx3 foi medido só com o eSpeak NG, numa velocidade. O SAPI 5 e as vozes do macOS não foram rodados.
- O gTTS rodou uma vez. O serviço não tem versão e pode mudar de voz, então os números dele são os de 03/12/2026 e podem não se
  repetir.
- A velocidade foi medida numa máquina só, por um contêiner.
- O `speak` escreve um arquivo WAV e não o toca: um contêiner não tem alto-falante.
- Nenhuma voz aqui é clonada de ninguém, e nada grava um microfone. Nenhum som feito por uma voz está no repositório.

## Além do enunciado

- **Um sintetizador do zero** que funciona sem nenhum modelo, ao lado dos neurais.
- **Três reconhecedores em vez de um**, com intervalos, para a ordem das vozes não depender de quem ouve.
- **Os front ends comparados**: as regras contra o eSpeak NG, fone por fone, e o caso de "R$ 4,50".
- **Um comando que lê um arquivo de texto em voz alta** com qualquer voz que roda sem internet: `run speak <arquivo> --voice
  piper`.
- **Espectrogramas da mesma frase** um embaixo do outro, no terminal e em SVG.
- **A sessão às cegas**: arquivos sem nomes, uma planilha e a contagem.

## Referências

- KLATT, D. H. Software for a cascade/parallel formant synthesizer. The Journal of the Acoustical Society of America,
  67(3), 971–995, 1980.
- KIM, J.; KONG, J.; SON, J. Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech.
  arXiv, 2021.

Cada entrada, com o DOI e onde foi conferida, está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md), com as páginas do Piper, do Coqui TTS, do
pyttsx3, do gTTS e do eSpeak NG.
