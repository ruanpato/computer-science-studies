[English](README.md) · **Português**

# Fala: de texto para fala e de fala para texto

Estudos de tecnologia de fala, a partir do sinal: como uma gravação vira as características que os
reconhecedores usam, como a fala é reconhecida e, depois, como é sintetizada. Cada pasta abaixo é um trabalho, com o
seu README, o seu `work.toml` e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [signal-processing](signal-processing/README.pt-BR.md) | arquivos WAV, a FFT, o espectrograma, a pré-ênfase e os filtros, o banco de filtros mel e os MFCC, com deltas e pitch, cada um escrito com NumPy e comparado com o SciPy e o librosa; sinais sintéticos e seis gravações de dígitos falados | `python` |
| [recognition](recognition/README.pt-BR.md) | dois reconhecedores de português sem internet, o Vosk e o Whisper, nas mesmas gravações: uma taxa de erro de palavras com o seu alinhamento, a normalização do texto em quatro níveis, intervalos por bootstrap e fatores de tempo real, um comando que transcreve um arquivo WAV, e o que cada um escreve quando ninguém fala; a taxa de erro comparada com o JiWER | `python`, com modelos e gravações buscados por `tools/fetch_dataset.py` |

As ideias estão explicadas em [processamento de sinais de fala](../notes/speech-signal-processing.pt-BR.md) e em
[reconhecimento de fala e a taxa de erro](../notes/speech-recognition.pt-BR.md), e as referências estão nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
