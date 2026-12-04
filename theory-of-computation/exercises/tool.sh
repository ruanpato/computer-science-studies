#!/bin/sh
# Runs a tool of the area: the first word is fa, cfg or tm, and the others go to it.
case "$1" in
fa | cfg | tm)
    tool=$1
    shift
    exec "build/$tool" "$@"
    ;;
esac
if [ -n "$1" ]; then
    echo "'$1' is not one of the tools." >&2
fi
cat >&2 <<'TEXT'
Put the name of a tool first, and then a command as the texts show it after the $:

  fa   finite automata        fa run regular/lake-gate.fa oi ooo
  cfg  grammars and stacks    cfg words --max 8 context-free/bill.grammar
  tm   Turing machines        tm run --trace computability/combo.tm cbbmm

fa help, cfg help and tm help list the commands of each one.
TEXT
exit 2
