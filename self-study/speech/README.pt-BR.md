[English](README.md) · **Português**

# Fala: de texto para fala e de fala para texto

Estudos de tecnologia de fala, a partir do sinal: como uma gravação vira as características que os
reconhecedores usam, como a fala é reconhecida, como é sintetizada e como se detectam alguns comandos. Cada pasta
abaixo é um trabalho, com o seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [signal-processing](signal-processing/README.pt-BR.md) | arquivos WAV, a FFT, o espectrograma, a pré-ênfase e os filtros, o banco de filtros mel e os MFCC, com deltas e pitch, cada um escrito com NumPy e comparado com o SciPy e o librosa; sinais sintéticos e seis gravações de dígitos falados | `python` |
| [recognition](recognition/README.pt-BR.md) | dois reconhecedores de português sem internet, o Vosk e o Whisper, nas mesmas gravações: uma taxa de erro de palavras com o seu alinhamento, a normalização do texto em quatro níveis, intervalos por bootstrap e fatores de tempo real, um comando que transcreve um arquivo WAV, e o que cada um escreve quando ninguém fala; a taxa de erro comparada com o JiWER | `python`, com modelos e gravações buscados por `tools/fetch_dataset.py` |
| [synthesis](synthesis/README.pt-BR.md) | um sintetizador de formantes feito do zero, da escrita do português aos fones por regras e ao som por ressonadores, ao lado de uma voz brasileira do Piper e do modelo português do Coqui TTS, sem internet, com scripts para o pyttsx3 e o gTTS; as mesmas vinte frases, com fatores de tempo real, uma conferência de cada arquivo, a taxa de erro de palavras de três reconhecedores, espectrogramas lado a lado, uma sessão de escuta às cegas e um comando que lê um arquivo de texto em voz alta; as regras comparadas com o eSpeak NG | `python`, com vozes e reconhecedores buscados por `tools/fetch_dataset.py` |
| [keyword-spotting](keyword-spotting/README.pt-BR.md) | dez comandos falados, outra palavra ou ninguém falando, a partir de um segundo de som: os MFCC do [processamento de sinais](signal-processing/README.pt-BR.md) na rede das [redes neurais do zero](../../artificial-intelligence/neural-networks/README.pt-BR.md), testada com pessoas que o treino nunca ouviu, com uma matriz de confusão, cópias alteradas das gravações, palavras desconhecidas que ninguém ensinou, um comando para arquivos WAV e uma visão ao vivo; uma rede convolucional no PyTorch nos mesmos trechos, e uma língua de assobios para quando não há gravações | `python`, com gravações buscadas por `tools/fetch_dataset.py` |

## Como este estudo começou

- **Por volta de 2016.** O começo foi a vontade de entender como a voz vira texto e como o texto vira voz. O objetivo era
  dar comandos de voz ao computador e fazê-lo executar tarefas específicas. Houve código, que não foi versionado e se
  perdeu.
- **De 2017 a 2019, mais ou menos.** O estudo seguiu com outras ferramentas. Uma delas foi uma ferramenta de fala da
  Mozilla, cujo nome não ficou guardado.
- **Junho de 2019.** Um plano referente a um código que foi implementado e se perdeu entrou neste repositório:
  [perguntar em voz alta](../algorithms-basics/py_implementations/voice_recognition/README.pt-BR.md) quantas tropas cada
  comandante de um jogo de estratégia tem, e ouvir a resposta. Ele cita o SpeechRecognition e o PyAudio para ouvir, e o
  gTTS, o pyttsx3 e o playsound para falar.
- **2026.** A volta ao assunto, para relembrar, melhorar e ver o que mudou e o que as ferramentas de código aberto de hoje
  conseguem fazer: o [sinal](signal-processing/README.pt-BR.md), o [reconhecimento](recognition/README.pt-BR.md), a
  [síntese](synthesis/README.pt-BR.md) e os [comandos de voz](keyword-spotting/README.pt-BR.md). O gTTS e o
  pyttsx3, que estavam no plano, são duas das vozes comparadas na síntese.

As ideias estão explicadas em [processamento de sinais de fala](../notes/speech-signal-processing.pt-BR.md), em
[reconhecimento de fala e a taxa de erro](../notes/speech-recognition.pt-BR.md), em
[síntese de fala](../notes/speech-synthesis.pt-BR.md) e em
[detecção de palavras-chave](../notes/keyword-spotting.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
