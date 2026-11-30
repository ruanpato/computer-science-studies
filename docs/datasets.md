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
```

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

## Registered datasets

| Name | Licence | Terms | Used by |
|---|---|---|---|
| `fsdd-digit-0` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-2` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-3` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-5` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-7` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `fsdd-digit-9` | CC BY-SA 4.0 | [FSDD v1.0.10, licence](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/v1.0.10#license) | [speech signal processing](../self-study/speech/signal-processing/README.md) |
| `ud-portuguese-bosque` | CC BY-SA 4.0 | [LICENSE.txt of release r2.19](https://github.com/UniversalDependencies/UD_Portuguese-Bosque/blob/r2.19/LICENSE.txt) | [n-gram language models](../self-study/nlp/ngram-models/README.md): the training file of the Portuguese Bosque treebank of Universal Dependencies, 7,018 sentences of newspaper text from Brazil and Portugal, 11,291,250 bytes |

The six `fsdd-digit-*` entries are single recordings from release v1.0.10 of the Free Spoken Digit Dataset
(FSDD), published on GitHub as `Jakobovski/free-spoken-digit-dataset`: one spoken digit (0, 2, 3, 5, 7 and
9) from each of six speakers, mono 16-bit WAV at 8 kHz, 4 to 11 KB each. The dataset is distributed under
the Creative Commons Attribution-ShareAlike 4.0 International licence; the files are fetched into `data/`
and are not changed.
