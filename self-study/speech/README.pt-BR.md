[English](README.md) · **Português**

# Fala: de texto para fala e de fala para texto

Estudos de tecnologia de fala, a partir do sinal: como uma gravação vira as características que os
reconhecedores usam, como a fala é reconhecida e como é sintetizada. Cada pasta abaixo é um trabalho, com o
seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [signal-processing](signal-processing/README.pt-BR.md) | arquivos WAV, a FFT, o espectrograma, a pré-ênfase e os filtros, o banco de filtros mel e os MFCC, com deltas e pitch, cada um escrito com NumPy e comparado com o SciPy e o librosa; sinais sintéticos e seis gravações de dígitos falados | `python` |
| [recognition](recognition/README.pt-BR.md) | dois reconhecedores de português sem internet, o Vosk e o Whisper, nas mesmas gravações: uma taxa de erro de palavras com o seu alinhamento, a normalização do texto em quatro níveis, intervalos por bootstrap e fatores de tempo real, um comando que transcreve um arquivo WAV, e o que cada um escreve quando ninguém fala; a taxa de erro comparada com o JiWER | `python`, com modelos e gravações buscados por `tools/fetch_dataset.py` |
| [synthesis](synthesis/README.pt-BR.md) | um sintetizador de formantes feito do zero, da escrita do português aos fones por regras e ao som por ressonadores, ao lado de uma voz brasileira do Piper e do modelo português do Coqui TTS, sem internet, com scripts para o pyttsx3 e o gTTS; as mesmas vinte frases, com fatores de tempo real, uma conferência de cada arquivo, a taxa de erro de palavras de três reconhecedores, espectrogramas lado a lado, uma sessão de escuta às cegas e um comando que lê um arquivo de texto em voz alta; as regras comparadas com o eSpeak NG | `python`, com vozes e reconhecedores buscados por `tools/fetch_dataset.py` |

As ideias estão explicadas em [processamento de sinais de fala](../notes/speech-signal-processing.pt-BR.md), em
[reconhecimento de fala e a taxa de erro](../notes/speech-recognition.pt-BR.md) e em
[síntese de fala](../notes/speech-synthesis.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
