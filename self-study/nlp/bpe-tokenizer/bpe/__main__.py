import sys

from bpe.cli import main

if __name__ == "__main__":
    # The same bytes on every system: UTF-8, and a line feed alone at the end of a line.
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    sys.exit(main())
