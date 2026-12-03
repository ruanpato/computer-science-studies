#!/bin/sh
# Plays a scripted session of the store without input. Each step says what it shows, types a few
# answers into the menus, prints what the store answers and checks that the answer has the line the
# step is about; a step that does not find it stops the demo with status 1. After the first step,
# the numbered options of the menus are left out of what is printed.
#
# Run it after build.sh; ./run object-oriented-programming/store-system demo builds and runs it.
set -u
cd "$(dirname "$0")/.."
step=0

# play <what the step shows> <text the output must have> <answer>...
play() {
    title=$1 expected=$2
    shift 2
    step=$((step + 1))
    printf '\n=== Step %d. %s\n' "$step" "$title"
    printf '=== Typed: %s\n' "$(printf '%s / ' "$@" | sed 's# / $##')"
    output=$(printf '%s\n' "$@" | sh run-main.sh store-system Program 2>&1)
    if [ "$step" -eq 1 ]; then
        printf '%s\n' "$output" | cat -s
    else
        printf '%s\n' "$output" | grep -v '^|   [0-9]*) ' | cat -s
    fi
    case $output in
        *"$expected"*) printf '=== ok: the store printed "%s"\n' "$expected" ;;
        *)
            printf '=== FAILED: the store should have printed "%s"\n' "$expected" >&2
            exit 1
            ;;
    esac
}

play "Everything in the store, listed through the Printable interface: products, customers, \
employees and the company, each class with a summary of its own." \
    "Employee          Ada Crosby" \
    4 0

play "The same call, priceFor(3), on every product: drinks at the unit price, the returnable \
drink with a deposit on each bottle, snacks three for the price of two." \
    "plus 1.5 deposit a bottle   31.2|" \
    1 6 3 0 0

play "Selling three of the Pastel de Vento charges two of them." \
    "Total: 4 (3 for the price of 2)" \
    1 2 "Pastel de Vento" 3 0 0

play "The prices of the day change while the store is open: at happy hour the same three bottles cost \
20% less, and their deposits stay whole." \
    "Total: 25.86 (20% off, plus 1.5 deposit a bottle)" \
    1 2 "Litrão Estupidamente Gelado" 3 8 2 2 "Litrão Estupidamente Gelado" 3 0 5 1 0 0

play "Someone watches the stock: a warning comes up when a sale takes a product to its last units and \
when it sells out, and the log has the restock that no sale shows." \
    "|   Coxinha de Ontem       0     +20     20|" \
    1 2 "Coxinha de Ontem" 8 2 "Coxinha de Ontem" 4 3 "Coxinha de Ontem" 20 9 0 0

play "A snack registered through the menu is a Product like the others: its data card shows the \
lines of a snack, and the list of everything has a row for it." \
    "filled with nothing at all, 10 in stock" \
    1 1 3 "Empada de Nada" "nothing at all" 10 4.5 5 "Empada de Nada" 0 4 0

play "A sale larger than the stock is refused, and the stock stays as it was." \
    "Quantity in stock: 15|" \
    1 2 Whisky 100 5 Whisky 0 0

play "Mistakes become messages, and the store goes on: a misspelt name, a word where a number \
goes, a sale of zero units and a snack with a negative price." \
    "Product not registered. The price must be a number of 0 or more, not -2.0." \
    1 2 Corrote 2 Corote dez 0 1 3 Bolinho cod 5 -2 0 0

saved=build/store-system-demo-prices.txt
rm -f "$saved"
play "The price table saved to a file, which a try-with-resources block closes." \
    "Price table saved in $saved." \
    1 7 3 "$saved" 0 0
printf '=== The file %s holds:\n' "$saved"
cat "$saved"
if ! grep -q 'Pastel de Vento  *3 for the price of 2  *4|' "$saved"; then
    printf '=== FAILED: %s should have the row of the Pastel de Vento\n' "$saved" >&2
    exit 1
fi

play "The sales are added up: each product has a row with its sales, its units and its total, and the \
refused sale of 999 bottles is in none of them." \
    "3     14   42.8|" \
    1 2 Corote 10 2 "Litrão Estupidamente Gelado" 2 2 Corote 999 2 "Coxinha de Ontem" 2 0 5 2 0 0

play "The same sales grouped in other ways: the three sales of a loaded store by kind and by day, where \
the sale made after midnight is of the next day, and then the largest of them." \
    "|   2026-06-24      1      2     13|" \
    6 2 store-system/tests/files/festa.txt 0 5 3 4 5 1 0 0

play "The products that no sale has: the one with the most money standing still comes first, and the \
bottle of whisky that was just sold is not there." \
    "41  901.59|" \
    1 2 Whisky 1 0 5 6 0 0

store=build/store-system-demo-store.txt
rm -f "$store"
play "Two sales are made and the store is saved to a file before the program closes." \
    "Store with 7 products, 3 customers, 3 employees and 2 sales saved in $store." \
    1 2 "Ovo Colorido" 12 2 Whisky 1 0 6 1 "$store" 0 0
printf '=== The lines of %s with eggs in them:\n' "$store"
grep 'Ovo' "$store"

play "The program is open again, with its sample data: 24 eggs. Loading the file brings back the 12 \
that were left and the two sales." \
    "2     13  310.5|" \
    1 5 "Ovo Colorido" 0 6 2 "$store" 0 1 5 "Ovo Colorido" 0 5 2 0 0

play "A file that someone edited badly is refused with the number of the line, and the open store \
stays as it was." \
    'Line 4: The stock must be a whole number, not "a few".' \
    6 2 store-system/tests/files/broken.txt 0 0

table=build/store-system-demo-sales.csv
rm -f "$table"
play "The sales of a loaded store, exported for a spreadsheet." \
    "Table with 3 sales saved in $table." \
    6 2 store-system/tests/files/festa.txt 3 "$table" 0 0
printf '=== The file %s holds:\n' "$table"
cat "$table"
if [ "$(wc -l < "$table")" -ne 4 ]; then
    printf '=== FAILED: %s should have a header and three sales\n' "$table" >&2
    exit 1
fi

printf '\n=== The %d steps passed.\n' "$step"
