**English** · [Português](README.pt-BR.md)

# Speech: text to speech and speech to text

Studies of speech technology, from the signal up: how a recording becomes the features that recognisers
use, how speech is recognised, and how it is synthesised. Each folder below is a work of its own, with its
README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [signal-processing](signal-processing/README.md) | WAV files, the FFT, the spectrogram, pre-emphasis and filters, the mel filter bank and MFCCs, with deltas and pitch, each written with NumPy and compared with SciPy and librosa; synthetic signals and six recordings of spoken digits | `python` |
| [recognition](recognition/README.md) | two offline recognisers of Portuguese, Vosk and Whisper, on the same recordings: a word error rate with its alignment, text normalisation at four levels, bootstrap intervals and real-time factors, a command that transcribes a WAV file, and what each one writes when nobody speaks; the error rate compared with JiWER | `python`, with models and recordings fetched by `tools/fetch_dataset.py` |
| [synthesis](synthesis/README.md) | a formant synthesiser from scratch, from Portuguese spelling to phones by rules and to sound by resonators, beside a Brazilian voice of Piper and the Portuguese model of Coqui TTS, offline, with scripts for pyttsx3 and gTTS; the same twenty sentences, with real-time factors, a check of each file, the word error rate of three recognisers, spectrograms side by side, a blind listening session and a command that reads a text file aloud; the rules compared with eSpeak NG | `python`, with voices and recognisers fetched by `tools/fetch_dataset.py` |

The ideas are explained in [Speech signal processing](../notes/speech-signal-processing.md), in
[Speech recognition and its error rate](../notes/speech-recognition.md) and in
[Speech synthesis](../notes/speech-synthesis.md), and the references are in the
[self-study references](../../docs/references/self-study.md).
