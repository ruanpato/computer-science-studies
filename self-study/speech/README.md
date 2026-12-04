**English** · [Português](README.pt-BR.md)

# Speech: text to speech and speech to text

Studies of speech technology, from the signal up: how a recording becomes the features that recognisers
use, how speech is recognised, how it is synthesised, and how a few commands are spotted. Each folder
below is a work of its own, with its README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [signal-processing](signal-processing/README.md) | WAV files, the FFT, the spectrogram, pre-emphasis and filters, the mel filter bank and MFCCs, with deltas and pitch, each written with NumPy and compared with SciPy and librosa; synthetic signals and six recordings of spoken digits | `python` |
| [recognition](recognition/README.md) | two offline recognisers of Portuguese, Vosk and Whisper, on the same recordings: a word error rate with its alignment, text normalisation at four levels, bootstrap intervals and real-time factors, a command that transcribes a WAV file, and what each one writes when nobody speaks; the error rate compared with JiWER | `python`, with models and recordings fetched by `tools/fetch_dataset.py` |
| [synthesis](synthesis/README.md) | a formant synthesiser from scratch, from Portuguese spelling to phones by rules and to sound by resonators, beside a Brazilian voice of Piper and the Portuguese model of Coqui TTS, offline, with scripts for pyttsx3 and gTTS; the same twenty sentences, with real-time factors, a check of each file, the word error rate of three recognisers, spectrograms side by side, a blind listening session and a command that reads a text file aloud; the rules compared with eSpeak NG | `python`, with voices and recognisers fetched by `tools/fetch_dataset.py` |
| [keyword-spotting](keyword-spotting/README.md) | ten spoken commands, another word or nobody speaking, from a second of sound: the MFCCs of [signal processing](signal-processing/README.md) into the network of [neural networks from scratch](../../artificial-intelligence/neural-networks/README.md), tested on people that the training never heard, with a confusion matrix, changed copies of the recordings, unknown words that nobody taught, a command for WAV files and a live view; a convolutional network in PyTorch on the same clips, and a language of whistles when there are no recordings | `python`, with recordings fetched by `tools/fetch_dataset.py` |

## How this study began

- **Around 2016.** It began with the wish to understand how voice becomes text and how text becomes voice. The goal was
  to give voice commands to the computer and have it carry out specific tasks. There was code; it was not versioned, and
  it was lost.
- **Roughly 2017 to 2019.** The study went on with other tools. One of them was a speech tool of Mozilla, whose name was
  not kept.
- **June 2019.** A plan about code that had been written and was lost entered this repository:
  [asking aloud](../algorithms-basics/py_implementations/voice_recognition/README.md) how many troops each commander of a
  strategy game has, and hearing the answer. It names SpeechRecognition and PyAudio to listen, and gTTS, pyttsx3 and
  playsound to speak.
- **2026.** Back to the subject, to remember it, to improve, and to see what has changed and what the open source tools of
  today can do: the [signal](signal-processing/README.md), [recognition](recognition/README.md),
  [synthesis](synthesis/README.md) and [voice commands](keyword-spotting/README.md). gTTS and pyttsx3, from the plan, are
  two of the voices compared in the synthesis.

The ideas are explained in [Speech signal processing](../notes/speech-signal-processing.md), in
[Speech recognition and its error rate](../notes/speech-recognition.md), in
[Speech synthesis](../notes/speech-synthesis.md) and in [Keyword spotting](../notes/keyword-spotting.md), and the references
are in the [self-study references](../../docs/references/self-study.md).
