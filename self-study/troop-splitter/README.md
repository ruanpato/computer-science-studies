**English** · [Português](README.pt-BR.md)

# Troop splitter

A Python script that reads the troops of an army from `troops.in`, asks how many commanders there are and
shares every troop among them by integer division, the remainder going to the first commander. It was
started for the strategy game Rise of Kingdoms, and shows quotient and remainder at work.

| | |
|---|---|
| Area | [Self-study](../README.md) |
| Language and tools | Python 3, ruff |
| Runs in | `python` |

## What it asks

Split an army among commanders so that each one gets a part of every troop.

- read the troops from `troops.in`, one per line as `kind-name-quantity-level`, and list them with their
  total;
- read the number of commanders;
- give each commander the quotient of every troop and the first commander the remainder too;
- print a table with the troops of the first commander and one with those of each other commander, by
  level, with their totals.

The sample file has twelve troops of the game, in Portuguese: infantry, cavalry, archers and siege at
levels 1 to 3, 334243 in all.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run self-study/troop-splitter test             # check the format, the lint and five runs
echo 3 | ./run self-study/troop-splitter run     # share troops.in among three commanders
./run self-study/troop-splitter shell            # open a shell in the python image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. Without the `echo`, the script waits for the
number at the prompt `Number of commanders:`.

### Natively

In this folder, which holds `troops.in`:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3 from the package manager; `ruff` for the tests | `echo 3 \| python3 troops.py`, and `sh tests/run-tests.sh` |
| macOS | Python 3 from [python.org](https://www.python.org/downloads/) or Homebrew | `echo 3 \| python3 troops.py` |
| Windows | Python 3 from [python.org](https://www.python.org/downloads/) | `echo 3 \| py troops.py` |

The script uses only the standard library and opens `troops.in` in the current folder. The tests call the
interpreter as `python`. The commands were checked on Linux, inside the container, and not on macOS or
Windows.

### Example

The end of a run with three commanders, after the list of troops and the blank lines that clear the screen:

```text
$ echo 3 | python3 troops.py
 |Infantry         |Cavalry                |Archers                |Siege

|   Commander 1                           |

1|Guerreiro 5712 |Tropeiro 5229 |Atirador 6143 |Aríete 6143
2|Espadachim 11279 |Cavalaria Ligeira 12712 |Arqueiro 11897 |Arcubalista 14822
3|Lanceiro 10792 |Cavalaria Pesada 9551 |Arqueiro Composto 9453 |Mangonel 7688
| Total = 111421

| Other Commanders                      |

1|Guerreiro 5710 |Tropeiro 5229 |Atirador 6142 |Aríete 6141
2|Espadachim 11279 |Cavalaria Ligeira 12711 |Arqueiro 11897 |Arcubalista 14821
3|Lanceiro 10792 |Cavalaria Pesada 9550 |Arqueiro Composto 9452 |Mangonel 7687
| Total = 111411
```

## Concepts

- **Quotient and remainder.** $a = k \cdot q + r$ with $0 \le r < k$; in Python, `a // k` and `a % k`. The
  first commander gets $q + r$ of each troop and the others $q$, so no troop is lost and the first one has
  at most $k - 1$ more of each.
- **Sorting by a key.** Each table lists the troops of a commander sorted by level with
  `sorted(..., key=Troop.get_level)`, four to a row, one row per level.

The full explanation, with the three-commander split worked out, is in
[subsets, sequences and fair shares](../notes/subsets-sequences-and-shares.md#sharing-by-integer-division).

## Tests

`tests/run-tests.sh` compares with `tests/expected/`:

- `format` and `lint`: the script follows `ruff format` and passes `ruff check` with the settings of
  [ruff.toml](ruff.toml);
- `commanders-0` to `commanders-3`: the whole output for 0 to 3 commanders, with a `|` at the end of each
  line, and the exit status;
- `empty-file`: with an empty `troops.in`, the script says `Empty file.` and stops.

```sh
./run self-study/troop-splitter test
```

A failed check prints the difference between the expected file and what the script printed.

## Limitations

- Only the first commander and one of the others are shown, since the others all get the same.
- The first commander may get up to $k - 1$ more of each troop; spreading the remainder one by one, or by
  the level of the troops as planned, is not written.
- The commanders are named by number, and their capacity and level are fixed at 100000 and never used.
- The script prints 200 blank lines to clear the screen before the tables.
- `troops.in` is read from the current folder, by that name only; a line that does not have four fields
  separated by `-`, or input that is not a number, stops the script with a `ValueError`.
- The graphical interface in Kivy and the voice commands that were planned have no code. The voice part is
  described in [voice commands](../algorithms-basics/py_implementations/voice_recognition/README.md).

## References

- Python 3.14 documentation, binary arithmetic operations, for `//` and `%`.

Where and when it was checked is in the [self-study references](../../docs/references/self-study.md).
