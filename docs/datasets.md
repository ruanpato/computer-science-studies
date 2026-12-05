# Datasets

No dataset is committed to this repository. A work that needs one registers it in `datasets.toml` at the
root, and `tools/fetch_dataset.py` downloads it into `data/<name>/`, a folder that Git ignores, and checks
its SHA-256.

## Registering a dataset

```toml
[datasets.<name>]
url = "https://..."          # where the file is downloaded from
sha256 = "..."               # the SHA-256 of that file, 64 hexadecimal characters
licence = "..."              # the licence, as its publisher names it
source = "https://..."       # the page that states the terms of use
file = "..."                 # optional: the name to save it under; the last part of the URL by default
kaggle = "..."               # optional: the Kaggle competition whose data this is; the file is fetched by hand
```

The data of a Kaggle competition can be downloaded only with a Kaggle account that accepted the rules of
the competition. Its entry has `kaggle`, with the name of the competition, and its `url` is the data page.
The script downloads nothing for such an entry. It checks the file if the file is already in
`data/<name>/`. If not, it says how to get the file, from the page or with the Kaggle command-line client,
and goes on without failing.

Before registering a dataset, read its terms. If they do not allow the file to be downloaded by a script
or used in a public repository of study projects, do not register it, and ask.

## Fetching

```sh
uv run tools/fetch_dataset.py --list        # every dataset, with its licence and its terms
uv run tools/fetch_dataset.py <name>        # download it and check it
uv run tools/fetch_dataset.py <name> --force   # replace a file whose checksum differs
```

With Python 3.11 or newer, `python3 tools/fetch_dataset.py` works the same way. The script shows the licence
before downloading, keeps the file only when its checksum matches, and never replaces a file that is
already there with different content unless `--force` is given. Inside a container, the download needs a
work with `network = true` in its `work.toml`.

A work whose dataset has not been fetched says how to fetch it, and its tests leave out what needs the file.
Before `./run --all test`, fetch every dataset once to test everything; the names come from `--list`:

```sh
uv run tools/fetch_dataset.py $(uv run tools/fetch_dataset.py --list | cut -d' ' -f1)
```

On Windows PowerShell:

```powershell
uv run tools/fetch_dataset.py @(uv run tools/fetch_dataset.py --list | ForEach-Object { ($_ -split ' ')[0] })
```

## Registered datasets

| Name | Licence | Terms | Used by |
|---|---|---|---|
| `fsdd-digit-0` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-2` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-3` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-5` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-7` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-9` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `ud-portuguese-bosque` | CC BY-SA 4.0 | [LICENSE.txt of release r2.19](https://github.com/UniversalDependencies/UD_Portuguese-Bosque/blob/r2.19/LICENSE.txt) | [n-gram language models](../self-study/nlp/ngram-models/README.md) and [breaking the substitution cipher](../security/breaking-substitution/README.md): the training file of the Portuguese Bosque treebank of Universal Dependencies, 7,018 sentences of newspaper text from Brazil and Portugal, 11,291,250 bytes; also [part-of-speech tagging](../self-study/nlp/pos-tagging/README.md), which reads its words and tags, and the [byte-pair encoding tokenizer](../self-study/nlp/bpe-tokenizer/README.md), which learns from its sentences, and [word embeddings](../self-study/nlp/word-embeddings/README.md), as the small corpus |
| `ud-portuguese-bosque-dev` | CC BY-SA 4.0 | [LICENSE.txt of release r2.19](https://github.com/UniversalDependencies/UD_Portuguese-Bosque/blob/r2.19/LICENSE.txt) | [part-of-speech tagging](../self-study/nlp/pos-tagging/README.md): the development file of the same treebank, 1,172 sentences, 1,873,903 bytes |
| `ud-portuguese-bosque-test` | CC BY-SA 4.0 | [LICENSE.txt of release r2.19](https://github.com/UniversalDependencies/UD_Portuguese-Bosque/blob/r2.19/LICENSE.txt) | [part-of-speech tagging](../self-study/nlp/pos-tagging/README.md): the test file of the same treebank, 1,167 sentences, 1,819,980 bytes; also the [byte-pair encoding tokenizer](../self-study/nlp/bpe-tokenizer/README.md), which is measured on it |
| `ptwiki-articles-1` | CC BY-SA 3.0 | [the dump of 2022-04-20 at the Internet Archive](https://archive.org/details/ptwiki-20220420) | [word embeddings](../self-study/nlp/word-embeddings/README.md): the first part of the articles of the Portuguese Wikipedia on 20 April 2022, the pages 1 to 105695, as XML with wiki markup compressed with bzip2, 165,969,163 bytes |
| `machado` | Public Domain | [machado.xml of the NLTK data at the commit fetched](https://github.com/nltk/nltk_data/blob/5f09e470fe339e1a119dd174ca284129a3c7a5bb/packages/corpora/machado.xml) | [attention and a small transformer](../self-study/nlp/transformer/README.md): the works of Machado de Assis (1839–1908) as text files in Windows-1252, of which the work reads the ten novels, 6,151,774 bytes |
| `airfoil-self-noise` | CC BY 4.0 | [UCI Machine Learning Repository, Airfoil Self-Noise](https://archive.ics.uci.edu/dataset/291/airfoil+self+noise) | [linear regression three ways](../self-study/machine-learning/linear-regression/README.md): the zip of the UCI page, 60,126 bytes, holding `airfoil_self_noise.dat`, 1503 rows of five features and the target |
| `uci-sentiment-labelled-sentences` | CC BY 4.0 | [UCI Machine Learning Repository, dataset 331](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences) | [text classification](../self-study/nlp/text-classification/README.md): Sentiment Labelled Sentences, 3,000 sentences of reviews from amazon.com, imdb.com and yelp.com, 500 positive and 500 negative from each site, in a zip archive of 84,188 bytes |
| `cbc-covid-news` | CC BY-NC-SA 4.0 | [the Kaggle page of the original, in the Internet Archive on 2021-11-23](http://web.archive.org/web/20211123091215/https://www.kaggle.com/ryanxjhan/cbc-news-coronavirus-articles-march-26) | [preprocessing of a COVID-19 news collection](../machine-learning/covid-news-preprocessing/README.md): 6,788 articles about COVID-19 from cbc.ca, in English, in one CSV file of 34,377,157 bytes; its processed form is the input of the [topics of the COVID-19 news collection](../machine-learning/covid-news-topics/README.md) |
| `wordnet` | WordNet 3.0 licence | [WordNet licence](https://wordnet.princeton.edu/license-and-commercial-use) | [preprocessing of a COVID-19 news collection](../machine-learning/covid-news-preprocessing/README.md): the release WordNet 3.0 of Princeton University, a tar.gz archive of 11,537,239 bytes, read for its index and exception files |
| `titanic` | Kaggle competition rules | [rules of the competition](https://www.kaggle.com/competitions/titanic/rules) | [Titanic competition on Kaggle](../machine-learning/titanic-competition/README.md): `titanic.zip` of the competition, 34,877 bytes, holding `train.csv`, `test.csv` and `gender_submission.csv`; behind a Kaggle login, so it is fetched by hand (`kaggle = "titanic"`) and `tools/fetch_dataset.py` checks it |
| `juristcu-documents` | CC BY 4.0 | [card of JurisTCU at the revision fetched](https://huggingface.co/datasets/LeandroRibeiro/JurisTCU/blob/3315ff726bd0870cf857623a4c88860c9c60ec6a/README.md) | [inverted index for Portuguese](../information-retrieval/inverted-index/README.md), [retrieval models](../information-retrieval/retrieval-models/README.md) and [dense retrieval](../self-study/nlp/dense-retrieval/README.md): `doc.csv`, 16,045 documents in Portuguese from the selected case law of the Brazilian Federal Court of Accounts, 94,482,415 bytes |
| `juristcu-queries` | CC BY 4.0 | [card of JurisTCU at the revision fetched](https://huggingface.co/datasets/LeandroRibeiro/JurisTCU/blob/3315ff726bd0870cf857623a4c88860c9c60ec6a/README.md) | [retrieval models](../information-retrieval/retrieval-models/README.md) and [dense retrieval](../self-study/nlp/dense-retrieval/README.md): `query.csv`, the 150 queries of JurisTCU, 12,573 bytes |
| `juristcu-judgements` | CC BY 4.0 | [card of JurisTCU at the revision fetched](https://huggingface.co/datasets/LeandroRibeiro/JurisTCU/blob/3315ff726bd0870cf857623a4c88860c9c60ec6a/README.md) | [retrieval models](../information-retrieval/retrieval-models/README.md) and [dense retrieval](../self-study/nlp/dense-retrieval/README.md): `qrel.csv`, 2,250 relevance judgements, 15 per query, 74,290 bytes |
| `rslp-portuguese` | Apache-2.0 | [LICENSE.txt of Apache Lucene 10.5.2](https://github.com/apache/lucene/blob/releases/lucene/10.5.2/LICENSE.txt) | [inverted index for Portuguese](../information-retrieval/inverted-index/README.md), [retrieval models](../information-retrieval/retrieval-models/README.md), [search over news headlines](../information-retrieval/headline-search/README.md) and [dense retrieval](../self-study/nlp/dense-retrieval/README.md): `portuguese.rslp`, the 242 rules of the RSLP stemmer, 12,300 bytes |
| `portuguese-stopwords` | BSD-3-Clause | [licence of the Snowball project](https://snowballstem.org/license.html) | [inverted index for Portuguese](../information-retrieval/inverted-index/README.md), [retrieval models](../information-retrieval/retrieval-models/README.md), [search over news headlines](../information-retrieval/headline-search/README.md) and [dense retrieval](../self-study/nlp/dense-retrieval/README.md): `portuguese_stop.txt`, the 203 Portuguese stopwords of Snowball, 4,589 bytes |
| `tsplib-symmetric` | none stated | [TSPLIB, with its FAQ and manual](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/) | [search heuristics for the travelling salesman problem](../metaheuristics/travelling-salesman/README.md): `ALL_tsp.tar.gz`, 111 symmetric instances of TSPLIB and 32 optimal tours, 2,024,677 bytes |
| `vosk-small-pt` | Apache-2.0 | [list of Vosk models](https://alphacephei.com/vosk/models) | [offline speech recognition](../self-study/speech/recognition/README.md): the small Portuguese model of Vosk, `vosk-model-small-pt-0.3.zip`, 32,453,112 bytes |
| `whisper-tiny` | MIT | [card of the whisper.cpp models at the revision fetched](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/README.md) | [offline speech recognition](../self-study/speech/recognition/README.md): the multilingual `tiny` model of Whisper for whisper.cpp, with weights of 5 bits, 32,152,673 bytes |
| `whisper-base` | MIT | [card of the whisper.cpp models at the revision fetched](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/README.md) | [offline speech recognition](../self-study/speech/recognition/README.md): the `base` model, converted in the same way, 59,707,625 bytes |
| `fleurs-pt-br-dev-audio` | CC BY 4.0 | [card of FLEURS at the revision fetched](https://huggingface.co/datasets/google/fleurs/blob/70bb2e84b976b7e960aa89f1c648e09c59f894dd/README.md) | [offline speech recognition](../self-study/speech/recognition/README.md): the recordings of the development part of FLEURS in Brazilian Portuguese, 386 WAV files in a `.tar.gz` of 247,399,617 bytes |
| `fleurs-pt-br-dev-text` | CC BY 4.0 | [card of FLEURS at the revision fetched](https://huggingface.co/datasets/google/fleurs/blob/70bb2e84b976b7e960aa89f1c648e09c59f894dd/README.md) | [offline speech recognition](../self-study/speech/recognition/README.md): the table with the sentence read in each recording, 225,324 bytes |
| `piper-cadu-voice` | CC0-1.0 | [model card of the voice at the revision fetched](https://huggingface.co/rhasspy/piper-voices/blob/670c4b326e8dfbdbbe6c14a9c5f56d4bb93dcd05/pt/pt_BR/cadu/medium/MODEL_CARD) | [speech synthesis](../self-study/speech/synthesis/README.md): the Brazilian voice `pt_BR-cadu-medium` of Piper, a VITS model in ONNX, 63,221,984 bytes |
| `piper-cadu-config` | CC0-1.0 | [model card of the voice at the revision fetched](https://huggingface.co/rhasspy/piper-voices/blob/670c4b326e8dfbdbbe6c14a9c5f56d4bb93dcd05/pt/pt_BR/cadu/medium/MODEL_CARD) | [speech synthesis](../self-study/speech/synthesis/README.md): the configuration of that voice, with its table of phones, 6,256 bytes |
| `coqui-pt-voice` | BSD-3-Clause for the original model; none stated for the conversion | [catalogue of models of Coqui TTS](https://github.com/idiap/coqui-ai-TTS/blob/dev/TTS/.models.json) | [speech synthesis](../self-study/speech/synthesis/README.md): the Portuguese model `tts_models/pt/cv/vits` of Coqui TTS converted to ONNX, 71,024,123 bytes |
| `coqui-pt-tokens` | BSD-3-Clause for the original model; none stated for the conversion | [catalogue of models of Coqui TTS](https://github.com/idiap/coqui-ai-TTS/blob/dev/TTS/.models.json) | [speech synthesis](../self-study/speech/synthesis/README.md): the table of the characters that the model reads, 1,410 bytes |
| `ons-load-curve-2016` | CC BY | [ONS open data portal, Curva de Carga Horária](https://dados.ons.org.br/dataset/curva-carga) | [time series stored in a database](../self-study/machine-learning/time-series/README.md): the mean load of each hour of 2016 in the four subsystems of the Brazilian power system, 1,538,249 bytes |
| `ons-load-curve-2017` | CC BY | [ONS open data portal, Curva de Carga Horária](https://dados.ons.org.br/dataset/curva-carga) | [time series stored in a database](../self-study/machine-learning/time-series/README.md): the mean load of each hour of 2017 in the four subsystems of the Brazilian power system, 1,535,067 bytes |
| `ons-load-curve-2018` | CC BY | [ONS open data portal, Curva de Carga Horária](https://dados.ons.org.br/dataset/curva-carga) | [time series stored in a database](../self-study/machine-learning/time-series/README.md): the mean load of each hour of 2018 in the four subsystems of the Brazilian power system, 1,535,696 bytes |
| `ons-load-curve-2019` | CC BY | [ONS open data portal, Curva de Carga Horária](https://dados.ons.org.br/dataset/curva-carga) | [time series stored in a database](../self-study/machine-learning/time-series/README.md): the mean load of each hour of 2019 in the four subsystems of the Brazilian power system, 1,536,600 bytes |
| `speech-commands-validation` | CC BY 4.0 | [card of Speech Commands at the revision read](https://huggingface.co/datasets/google/speech_commands/blob/57ba463ab37e1e7845e0626539a6f6d0fcfbe64a/README.md) | [keyword spotting](../self-study/speech/keyword-spotting/README.md): the validation part of Speech Commands v0.02, 9,981 recordings of 35 words and one of noise in a `.tar.gz` of 229,117,586 bytes |
| `speech-commands-test` | CC BY 4.0 | [card of Speech Commands at the revision read](https://huggingface.co/datasets/google/speech_commands/blob/57ba463ab37e1e7845e0626539a6f6d0fcfbe64a/README.md) | [keyword spotting](../self-study/speech/keyword-spotting/README.md): the test part, 4,482 recordings of words and 408 of noise in a `.tar.gz` of 112,395,851 bytes |
| `granite-embedding-model` | Apache-2.0 | [LICENSE of the model at the revision fetched](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2/blob/d0638e6c9b1f30388df3fd3187951b547c422883/LICENSE) | [dense retrieval](../self-study/nlp/dense-retrieval/README.md): the model in ONNX that turns a text into 384 numbers, 390,004,608 bytes |
| `granite-embedding-tokenizer` | Apache-2.0 | [LICENSE of the model at the revision fetched](https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2/blob/d0638e6c9b1f30388df3fd3187951b547c422883/LICENSE) | [dense retrieval](../self-study/nlp/dense-retrieval/README.md): its tokenizer, a JSON file of 25,301,672 bytes |
| `qwen2-5-instruct-model` | Apache-2.0 | [LICENSE of the model at the revision fetched](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/7ae557604adf67be50417f59c2c2f167def9a775/LICENSE) | [dense retrieval](../self-study/nlp/dense-retrieval/README.md): the weights of a language model of 494 million numbers, in safetensors, 988,097,824 bytes |
| `qwen2-5-instruct-tokenizer` | Apache-2.0 | [LICENSE of the model at the revision fetched](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/7ae557604adf67be50417f59c2c2f167def9a775/LICENSE) | [dense retrieval](../self-study/nlp/dense-retrieval/README.md): its tokenizer, a JSON file of 7,031,645 bytes |

The six `fsdd-digit-*` entries are single recordings from release v1.0.10 of the Free Spoken Digit Dataset
(FSDD), published on GitHub as `Jakobovski/free-spoken-digit-dataset`: one spoken digit (0, 2, 3, 5, 7 and
9) from each of six speakers, mono 16-bit WAV at 8 kHz, 4 to 11 KB each. The dataset is distributed under
the Creative Commons Attribution-ShareAlike 4.0 International licence; the files are fetched into `data/`
and are not changed.

The three `ud-portuguese-bosque*` entries are the training, development and test files of UD_Portuguese-Bosque,
a treebank of Universal Dependencies, at the tag r2.19: sentences of newspapers from Brazil (CETENFolha) and
Portugal (CETEMPúblico), each word with its part of speech. The licence, Creative Commons
Attribution-ShareAlike 4.0 International, was read in the LICENSE.txt of the tag on 2026-12-02; the files are
fetched into `data/` and are not changed. The citation its README asks for:

- Alexandre Rademaker, Fabricio Chalub, Livy Real, Cláudia Freitas, Eckhard Bick, and Valeria de Paiva.
  Universal Dependencies for Portuguese. In Proceedings of the Fourth International Conference on Dependency
  Linguistics (Depling 2017), pages 197–206, Pisa, 2017. https://aclanthology.org/W17-6523/.

`ptwiki-articles-1` is the file `ptwiki-20220420-pages-articles1.xml-p1p105695.bz2` of a database dump of the
Wikimedia Foundation, kept by the Internet Archive in the item `ptwiki-20220420`; the dumps at
dumps.wikimedia.org are removed after some months. The SHA-1 of the file is the one that the metadata of the item
gives, `3742f5dfef3ce7d7279aeeae407a3baa36828d0c`. The licence, Creative Commons Attribution-ShareAlike 3.0, is
the one that the item states, and was read on 2026-12-02 with the
[licence page of the dumps](https://dumps.wikimedia.org/legal.html), which adds that most of the text is also under
the GNU Free Documentation License. The authors of each article are in its history on
[pt.wikipedia.org](https://pt.wikipedia.org/). The file is fetched into `data/` and is not changed; the work
writes the text without markup into its `build/` folder, which Git ignores.

`machado` is the corpus of that name in the data of NLTK, at the commit `5f09e470fe339e1a119dd174ca284129a3c7a5bb` of
`nltk/nltk_data`: the works of Machado de Assis, with one text file each. Its record, `machado.xml`, read on 2026-12-04, gives the
licence "Public Domain". The list of licences of the same repository says the same and asks the reader to verify it at the
source. The author died in 1908, and the works are his; the headings of the files name the printed edition that they
were digitised from. The SHA-256 was computed from the file fetched on that day, whose Git object name is the one that GitHub
lists for it. The work leaves the headings aside, and no text of the novels is committed.

`airfoil-self-noise` is the Airfoil Self-Noise dataset of the UCI Machine Learning Repository: NASA
measurements of NACA 0012 airfoil blade sections in an anechoic wind tunnel, with the frequency, the angle of
attack, the chord length, the free-stream velocity and the suction-side displacement thickness, and the
scaled sound pressure level in decibels as the target. The UCI page states the Creative Commons Attribution
4.0 International licence; it was read on 2026-11-30, and the zip is fetched from the link of that page and
not changed. The work also checks the SHA-256 of `airfoil_self_noise.dat` inside it,
`74c75fd71783f1e6b71f8a622b993dc592897a97cd689c5090a07147a1b097b3`. The citation the page gives:

- Brooks, T., Pope, D., & Marcolini, M. (1989). Airfoil Self-Noise [Dataset]. UCI Machine Learning
  Repository. https://doi.org/10.24432/C5VW2C.

The entry `uci-sentiment-labelled-sentences` is the archive the UCI page links to, saved as
`sentiment-labelled-sentences.zip`. It holds one text file per site, with a sentence, a tab and its label (1
for positive, 0 for negative) on each line, and a readme that asks to cite the paper of Kotzias, Denil, de
Freitas and Smyth (KDD 2015, DOI 10.1145/2783258.2783380). The licence was read on the UCI page on
2026-11-30. The DataCite record of the dataset reads: Kotzias, Dimitrios. Sentiment Labelled Sentences. UCI
Machine Learning Repository, 2015. https://doi.org/10.24432/C57604.

`cbc-covid-news` is the copy on Zenodo of "COVID-19 Real News Data of CBC News" (version 1.0, DOI
10.5281/zenodo.4722470, file `cbc_news.csv`, MD5 `15b14ae6eb6fd96196f95fb052b01d65`). It reproduces
"COVID-19 News Articles Open Research Dataset", version 3, published on Kaggle by Ryan Han, which is no longer
online. The texts are news articles of CBC collected by a crawler, and they belong to CBC. Zenodo labels the
copy CC BY 4.0, but the Kaggle original was published under CC BY-NC-SA 4.0, as its page in the Internet
Archive shows; the more restrictive licence is the one recorded here. The file is fetched and not changed,
and no text of it is committed: the works report counts, measures and the words of topics. The DataCite
record reads: Rahman, Shagoto; Raihan, M.; Akter,
Laboni; Raihan, Md. Mohsin Sarker. COVID-19 Real News Data of CBC News. Zenodo, 2021.
https://doi.org/10.5281/zenodo.4722470.

`wordnet` is the release WordNet 3.0 of Princeton University. Its licence allows the software and the
database to be used, copied, modified and distributed for any purpose, with the copyright notice kept on every
copy; the archive holds the licence as `WordNet-3.0/LICENSE`. The licence was read on 2026-12-01, in the copy
of its page in the Internet Archive of 2025-01-07. The work reads the archive without unpacking it.

`titanic` is the data of "Titanic - Machine Learning from Disaster", the getting-started competition of
Kaggle (2012, no end date). Its data page gives the licence as "Subject to Competition Rules", and the rules,
read on 2026-12-01, allow the data to be used for non-commercial purposes only, for the competition and for
academic research and education, and ask participants not to publish, redistribute or otherwise make it
available to anyone who has not joined the competition. So nothing from the files is committed: no file, no
row, and no group of fewer than five passengers in the aggregates the work reports. The files are reached
only after logging in and joining the competition, so the entry has `kaggle = "titanic"`:
`tools/fetch_dataset.py titanic` checks the zip in `data/titanic/` and, without it, says how to get it.
`machine-learning/titanic-competition/fetch.py`, run on the host with `uv run --no-project`, takes a zip
downloaded from the data page (`--zip`) or downloads it with the Kaggle client and the user's own API token,
and keeps it only when the files inside have these SHA-256:

| File | Bytes | SHA-256 |
|---|---:|---|
| `train.csv` | 61,194 | `7d118fef8b6ccf7f81111877bc388536f7b1e498a655e3d649d19aaa010e9f6f` |
| `test.csv` | 28,629 | `56023b9948236f3c7a1c9448fcf418b283e109ef177fa8c7e069158dd7dd52b2` |
| `gender_submission.csv` | 3,258 | `7a262a7f4cb807f53911dccc84257ed3976b21b7b50ffc468b58446bff8bb6a4` |

The SHA-256 in `datasets.toml` is that of the zip downloaded from the data page on 2026-12-01. The citation
the competition page gives: Will Cukierski. Titanic - Machine Learning from Disaster.
https://www.kaggle.com/competitions/titanic, 2012. Kaggle.

`juristcu-documents` is `doc.csv` of JurisTCU, at the revision `3315ff726bd0870cf857623a4c88860c9c60ec6a` of
2026-10-16. Each document is a statement of the selected case law of the Tribunal de Contas da União, with the
excerpt of the decision it was taken from and the indexing terms of the court. The card of the dataset, read
on 2026-12-02, says that it is provided under the CC BY 4.0 licence and asks to cite the paper. The decisions
are public and name real people, so no text of the collection is committed, only identifiers and counts. The
citation of the card: Fernandes, L. C.; Ribeiro, L. dos S.; de Castro, M. V. B.; da Silva Pacheco, L. A.; de
Oliveira Sandes, E. F. JurisTCU: a Brazilian Portuguese information retrieval dataset with query relevance
judgments. Language Resources and Evaluation, 60(1), 2026. https://doi.org/10.1007/s10579-025-09881-w.

`juristcu-queries` and `juristcu-judgements` are the other two files of JurisTCU, at the same revision and with
the same licence and citation: `query.csv`, with 50 queries of the search log of the court and 100 written with
a language model, and `qrel.csv`, which gives 15 documents per query a degree of relevance from 0 to 3. The
degrees were given by a language model and reviewed by a person, according to the paper.

`rslp-portuguese` and `portuguese-stopwords` are two files that Apache Lucene 10.5.2 distributes with its
analyser for Portuguese: the rules of RSLP, the stemmer of Orengo and Huyck, under the licence of Lucene, and
the stopword list of the Snowball project, whose first lines state its BSD licence. The licences were read on
2026-12-02. The works read the files and do not change them.

`tsplib-symmetric` is the package of symmetric instances of TSPLIB95, by Gerhard Reinelt, at the Universität
Heidelberg: 111 files `.tsp` and 32 files `.opt.tour`, each compressed with gzip. The main page, the list of
instances, the FAQ and the manual were read on 2026-12-02, and none of them states a licence or terms of use. The
file is fetched from the university and not changed, and no instance is committed: the work has their names, their
numbers of cities and the published optima. The paper about the library: Reinelt, G. TSPLIB—A Traveling Salesman
Problem Library. ORSA Journal on Computing, 3(4), 376–384, 1991. https://doi.org/10.1287/ijoc.3.4.376.

`vosk-small-pt` is a model for the Vosk library, published by Alpha Cephei. Its licence was read in the list of
models on 2026-12-02. That page publishes no SHA-256: the one in `datasets.toml` was computed from the file
downloaded on that day, whose MD5, `458c69371c5a0b9ab6ee8fa417bf89da`, is the one that the publisher gives in
`model-list.json`. The work unpacks the model into its `build/` folder, which Git ignores.

`whisper-tiny` and `whisper-base` are the files `ggml-tiny-q5_1.bin` and `ggml-base-q5_1.bin` of
`ggerganov/whisper.cpp` on Hugging Face, at the revision `5359861c739e955e79d9a303bcbc70fb988958b1`: models of
Whisper, by OpenAI, converted to the format of whisper.cpp with their weights rounded to 5 bits. The card of the
files and the [README of Whisper](https://github.com/openai/whisper#license), which puts code and weights under the
MIT licence, were read on 2026-12-02.

The two `fleurs-pt-br-dev-*` entries are the development part of FLEURS in Brazilian Portuguese, by Google, at the
revision `70bb2e84b976b7e960aa89f1c648e09c59f894dd`: 386 readings of 147 sentences. The card, read on 2026-12-02,
gives the licence Creative Commons Attribution 4.0 International. It does not say how many people read, and the
table marks every reading as male. The sentences are about the news and name real people, so no recording and no
transcript is committed: the work reports counts and rates. The work writes the recordings, converted to 16 bits,
into its `build/` folder. The citation that the card asks for: Conneau, A.; Ma, M.; Khanuja, S.; Zhang, Y.; Axelrod,
V.; Dalmia, S.; Riesa, J.; Rivera, C.; Bapna, A. FLEURS: Few-shot Learning Evaluation of Universal Representations
of Speech. arXiv:2205.12446, 2022. https://arxiv.org/abs/2205.12446.

The two `piper-cadu-*` entries are one voice of `rhasspy/piper-voices` on Hugging Face, at the revision
`670c4b326e8dfbdbbe6c14a9c5f56d4bb93dcd05`. Its model card, read on 2026-12-02, says that the recordings come from the
`voice-datasets` of OHF-Voice and are CC0, as is the voice it was tuned from; the repository of the voices has the MIT
licence. The work runs the voice as it is published.

The two `coqui-pt-*` entries are the files `model.onnx` and `tokens.txt` of `csukuangfj/vits-coqui-pt-cv` on Hugging Face,
at the revision `9092b0c5e3717b6c61ae563cfd98dc86cc536b3a`: a conversion to ONNX of the model `tts_models/pt/cv/vits` of
Coqui TTS, trained on the Portuguese part of Common Voice. The catalogue of Coqui, read on 2026-12-02, gives the
BSD-3-Clause licence to the original model; the page of the conversion states none, so the files are fetched and never
committed. No sound made by a voice is committed either.

The four `ons-load-curve-*` entries are the files of 2016 to 2019 of the hourly load curve (*Curva de Carga Horária*)
published by ONS, the Operador Nacional do Sistema Elétrico, in its open data portal. Each row has a subsystem, an hour of
the clock of Brasília and a load in mean megawatts. The licence was read on 2026-12-04 in the legal notice of the portal:
Creative Commons Attribution (CC BY), without a version, which asks to name ONS as the source and to say what was changed.
The files are fetched and not changed; the work converts the hours to UTC and does not load the hours without a value. ONS
says that published data can be corrected later, so a checksum may stop matching. The credit: Operador Nacional do Sistema
Elétrico (ONS), Curva de Carga Horária, https://dados.ons.org.br/dataset/curva-carga.

The two `speech-commands-*` entries are the validation and the test parts of version 0.02 of Speech Commands, by Pete
Warden, at Google: one second or less of one English word in each file, mono 16-bit WAV at 16 kHz, from 256 people in the
first part and 239 others in the second. They are the archives that the loader of `google/speech_commands` on Hugging
Face downloads. The card, read on 2026-12-04 at the revision `57ba463ab37e1e7845e0626539a6f6d0fcfbe64a`, and the licence
inside each archive give Creative Commons Attribution 4.0 International. The paper says that the people who spoke agreed
to take part first, in a process made so that the recordings could be redistributed freely, and that the number in a file
name is a hash with no link to an account. The card asks not to try to find out who the speakers are. The work reports
counts and rates, and no recording is committed. No SHA-256 is published: the ones in `datasets.toml` were computed from
the files downloaded on that day, whose sizes are those that the server declares. The citation: Warden, P. Speech
Commands: A Dataset for Limited-Vocabulary Speech Recognition. arXiv:1804.03209, 2018. https://arxiv.org/abs/1804.03209.

The two `granite-embedding-*` entries are the files `onnx/model.onnx` and `tokenizer.json` of
`ibm-granite/granite-embedding-97m-multilingual-r2` on Hugging Face, published by IBM, at the revision
`d0638e6c9b1f30388df3fd3187951b547c422883`. The two `qwen2-5-instruct-*` entries are the files `model.safetensors` and
`tokenizer.json` of `Qwen/Qwen2.5-0.5B-Instruct`, published by the Qwen team of Alibaba Cloud, at the revision
`7ae557604adf67be50417f59c2c2f167def9a775`. The Apache License 2.0 was read in the LICENSE file of each one on 2026-12-04. The
files are fetched and not changed, and neither they nor the vectors computed with them are committed.

## Datasets that come with a library

Some datasets are part of a library installed in the images, so nothing is downloaded and nothing is
registered in `datasets.toml`. The work that reads one checks the SHA-256 of the file the library ships, and
stops when it differs.

| Name | File in the library | SHA-256 | Licence | Source | Used by |
|---|---|---|---|---|---|
| Breast Cancer Wisconsin (Diagnostic) | `sklearn/datasets/data/breast_cancer.csv` of scikit-learn 1.9.1 | `fed3eb72d0575ef6192293f5093c6e801b1476b577d0386bf4455504522172ed` | CC BY 4.0 | [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic), DOI 10.24432/C5DW2B | [logistic regression and Naive Bayes](../self-study/machine-learning/logistic-and-naive-bayes/README.md), the case study of [model validation](../self-study/machine-learning/model-validation/README.md), [k-NN, trees and forests](../self-study/machine-learning/trees-and-forests/README.md) and [support vector machines](../self-study/machine-learning/support-vector-machines/README.md) |
| Optical Recognition of Handwritten Digits | `sklearn/datasets/data/digits.csv.gz` of scikit-learn 1.9.1; the test part of the UCI dataset, 1797 of 5620 digits | `09f66e6debdee2cd2b5ae59e0d6abbb73fc2b0e0185d2e1957e9ebb51e23aa22` | CC BY 4.0 | [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), DOI 10.24432/C50P49 | [logistic regression and Naive Bayes](../self-study/machine-learning/logistic-and-naive-bayes/README.md), [k-NN, trees and forests](../self-study/machine-learning/trees-and-forests/README.md), [support vector machines](../self-study/machine-learning/support-vector-machines/README.md) and [k-means, PCA and Gaussian mixtures](../self-study/machine-learning/clustering-and-mixtures/README.md) |

The licences were read on the UCI pages on 2026-11-30. The citations those pages give:

- Wolberg, W., Mangasarian, O., Street, N., & Street, W. (1993). Breast Cancer Wisconsin (Diagnostic)
  [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5DW2B.
- Alpaydin, E. & Kaynak, C. (1998). Optical Recognition of Handwritten Digits [Dataset]. UCI Machine Learning
  Repository. https://doi.org/10.24432/C50P49.
