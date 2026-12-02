import io
import sys

from ptindex.cli import main

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8")  # also when Windows writes to a file
sys.exit(main())
