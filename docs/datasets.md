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

None yet.
