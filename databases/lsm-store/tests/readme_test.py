"""The numbers of the READMEs are the ones that the programs measure now.

The counts of pages do not depend on the machine, so each row of the tables that lsm_costs prints has to be in README.md,
and in README.pt-BR.md with a comma where the other has a point. The chart has the write amplifications of the table.
"""

import re
import subprocess
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]


def measure(*command: str) -> str:
    return subprocess.run(command, cwd=WORK, capture_output=True, text=True, check=True).stdout


def main() -> None:
    (WORK / "build/index-costs.csv").write_text(measure("build/index_costs", "--csv"), "utf-8")
    printed = measure("build/lsm_costs", "--markdown", "build/index-costs.csv")
    rows = [line for line in printed.splitlines() if re.match(r"\| (leveling |tiering |\d)", line)]
    assert len(rows) == 4 + 4 + 10 + 10 + 8
    amplifications = {
        policy: ", ".join(row.split(" | ")[2] for row in rows if row.startswith(f"| {policy} "))
        for policy in ("leveling", "tiering")
    }
    for name, marks in (("README.md", ""), ("README.pt-BR.md", ".,")):
        text = (WORK / name).read_text("utf-8")
        lines = set(text.splitlines())
        table = str.maketrans(marks, marks[::-1])
        missing = [row.translate(table) for row in rows if row.translate(table) not in lines]
        missing += [values for values in amplifications.values() if f"[{values}]" not in text]
        assert not missing, f"{name} does not have:\n" + "\n".join(missing)
    print(f"ok      the {len(rows)} rows of the tables of both READMEs are the ones measured now")


main()
