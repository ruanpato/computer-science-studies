**English** · [Português](README.pt-BR.md)

# Speech: text to speech and speech to text

Studies of speech technology, from the signal up: how a recording becomes the features that recognisers
use, how speech is recognised, and later how it is synthesised. Each folder below is a work of its own, with its
README, its `work.toml` and its tests.

| Work | What it shows | Runs in |
|---|---|---|
| [signal-processing](signal-processing/README.md) | WAV files, the FFT, the spectrogram, pre-emphasis and filters, the mel filter bank and MFCCs, with deltas and pitch, each written with NumPy and compared with SciPy and librosa; synthetic signals and six recordings of spoken digits | `python` |
| [recognition](recognition/README.md) | two offline recognisers of Portuguese, Vosk and Whisper, on the same recordings: a word error rate with its alignment, text normalisation at four levels, bootstrap intervals and real-time factors, a command that transcribes a WAV file, and what each one writes when nobody speaks; the error rate compared with JiWER | `python`, with models and recordings fetched by `tools/fetch_dataset.py` |

The ideas are explained in [Speech signal processing](../notes/speech-signal-processing.md) and in
[Speech recognition and its error rate](../notes/speech-recognition.md), and the references are in the
[self-study references](../../docs/references/self-study.md).
