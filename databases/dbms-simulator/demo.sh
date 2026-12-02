#!/bin/sh
# A scripted session with the lost and found office of a bus station. It plays by itself, says what each step shows
# and stops with an error at the first step that does not print what it should.
set -eu
cd "$(dirname "$0")"
folder=$(mktemp -d)
trap 'rm -rf "$folder"' EXIT
step=0

show() { # what the step shows, the statements, a line that it has to print
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$1"
    printf '%s\n' "$2" | build/dbms --page-size 256 "$folder/office" > "$folder/out" 2>&1 || {
        cat "$folder/out"
        echo "error: the step failed" >&2
        exit 1
    }
    sed '$d' "$folder/out"
    grep -qF -- "$3" "$folder/out" || { echo "error: the step did not print: $3" >&2; exit 1; }
}

show "A table is a file of pages. These have 256 bytes, so that they fill up soon." \
    "CREATE TABLE lost_items (id INTEGER, item TEXT, story TEXT);
INSERT INTO lost_items VALUES (3, 'tuba', 'plays at night'), (1, 'umbrella', 'black'), (2, 'umbrella', 'black too');
SELECT * FROM lost_items;" \
    "pages read: 1 (0 index, 1 table, 0 values)"

show "Inside the page: the slots grow from the left and the records from the right." \
    ".page lost_items 1" \
    "  [HHHHSSSS.................................cccccccccbbbbbbaaaaaaaa]"

show "The story of the pequi does not fit in a quarter of a page, so it goes to pages of its own, and the row keeps
   their address. A query that does not ask for the story does not read them." \
    "INSERT INTO lost_items VALUES (4, 'jar of pequi', REPEAT('the smell arrived in the next town. ', 20));
.page lost_items 1
SELECT id, item FROM lost_items WHERE id = 4;
SELECT * FROM lost_items WHERE id = 4;" \
    "pages read: 4 (0 index, 1 table, 3 values)"

# 400 flip-flops, in an order that is not the one of their ids.
flip_flops=$(i=0; while [ "$i" -lt 400 ]; do
    [ "$i" -gt 0 ] && printf ', '
    printf "(%d, 'flip-flop', 'size %d')" $((100 + i * 37 % 400)) $((20 + i % 25))
    i=$((i + 1))
done)
step=$((step + 1))
printf '\n== %d. Summer ends, and 400 flip-flops arrive. Without an index, finding one means reading every page.\n\n' "$step"
printf 'INSERT INTO lost_items VALUES %s;\n' "$flip_flops" | build/dbms "$folder/office" | sed '1d;$d'
printf 'SELECT * FROM lost_items WHERE id = 250;\n.tables\n' | build/dbms "$folder/office" | sed '$d'

show "The index on id is a B+ tree: the inner pages only say which way to go, and the leaves have all the keys." \
    "CREATE INDEX ON lost_items (id);
.tree lost_items" \
    "index of lost_items on id: 404 keys"

show "Now the same question needs one page of each level, and the page of the row." \
    "SELECT * FROM lost_items WHERE id = 250;
.compare SELECT * FROM lost_items WHERE id = 250;" \
    "1 row found, by the index on id."

show "The index is not always the best way. A wide range finds its rows all over the table, one page for each row." \
    ".compare SELECT * FROM lost_items WHERE id >= 200;" \
    "Here the full scan is better"

show "The owners of the flip-flops never come, and the office gives them away. The tree gets shorter, the pages go to
   the lists of free ones, and the check reads everything to see that the files still agree." \
    "DELETE FROM lost_items WHERE item = 'flip-flop';
.tree lost_items
.check
SELECT id, item FROM lost_items WHERE id > 0;" \
    "lost_items is right. Rows: 4, pages read: "

step=$((step + 1))
printf '\n== %d. Somebody changes one byte of the file with another program. The checksum of the page notices.\n\n' "$step"
printf 'x' | dd of="$folder/office/lost_items.table" bs=1 seek=500 conv=notrunc 2> "$folder/dd" || {
    cat "$folder/dd"
    exit 1
}
printf 'SELECT * FROM lost_items;\n' | build/dbms "$folder/office" > "$folder/out" && {
    echo "error: a damaged file was used" >&2
    exit 1
}
sed '$d' "$folder/out"
grep -qF 'lost_items.table is damaged: page 1: its checksum is wrong' "$folder/out" || {
    echo "error: the damage was not explained" >&2
    exit 1
}

printf '\nThe demo is over. ./run databases/dbms-simulator run opens the program, and .help lists what it takes.\n'
