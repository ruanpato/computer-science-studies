#!/bin/sh
# Plays one session of the store three times: at a terminal, at a terminal with NO_COLOR set, and with
# the output in a file. Only the first one may have colours: titles in cyan, what was done in green and
# problems in red. The command script, of util-linux, makes the terminal. Run it after build.sh.
set -u
cd "$(dirname "$0")/.."
folder=build/store-system-colours
mkdir -p "$folder"
escape=$(printf '\033')
program="java -Duser.language=en -Duser.country=US -cp build/store-system Program"
session() { printf '%s\n' 1 2 Corote 10 2 Corote 999 0 5 2 0 0; }

session | env -u NO_COLOR script -qec "$program" /dev/null > "$folder/terminal"
session | NO_COLOR=1 script -qec "$program" /dev/null > "$folder/no-color"
session | env -u NO_COLOR $program > "$folder/file"

for output in terminal no-color file; do
    if ! grep -qF 'Exiting...' "$folder/$output"; then
        echo "FAILED  the session $output did not reach its end"
        exit 1
    fi
done
for line in '1;36m|   Totals per product|' '32m|   Sale made.|' '31m|   Less in stock than requested.|'; do
    if ! grep -qF "$escape[$line" "$folder/terminal"; then
        echo "FAILED  the session at a terminal should have a line $line"
        exit 1
    fi
done
for output in no-color file; do
    if grep -q "$escape\[[0-9;]*m" "$folder/$output"; then
        echo "FAILED  the session $output should have no colour"
        exit 1
    fi
done
echo "ok      colours at a terminal only, and not with NO_COLOR"
