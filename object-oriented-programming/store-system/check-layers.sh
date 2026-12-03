#!/bin/sh
# Checks that the classes of the store keep to their layers, by compiling one layer at a time against
# the layers below it only:
#
#   1. domain: the products, the people, the sales and their rules; no console and no files
#   2. files:  reading and writing files; no console
#   3. menus:  every other class, with the console
#
# A class of the domain that uses a menu, or a class that uses the console outside the menus, fails here.
# It builds into build/layers of the area.
set -u
cd "$(dirname "$0")"
out=../build/layers
domain="Money Require Table Priced Printable StockChange StockObserver StockObservers LowStockAlert
    StockLog Product Drink ReturnableDrink Snack ProductData ProductFactory Catalog Customer Employee
    Company PricingPolicy RegularPrices PercentOff NoCoins Sale Totals ProductTotal SalesReport Store
    StoreException UnknownProductException DuplicateProductException InsufficientStockException InvalidValueException InvalidNameException InvalidPriceException
    InvalidQuantityException"
files="PriceList Fields SalesCsv StoreFile StoreFileException TextFile"

sources() { for class in "$@"; do printf '%s.java ' "$class"; done; }

# layer <name> <layers it may use> <class>...
layer() {
    name=$1 below=$2
    shift 2
    # shellcheck disable=SC2046
    javac -encoding UTF-8 -Xlint:all -Werror -implicit:none -sourcepath "$out/none" -cp "$below" \
        -d "$out/$name" $(sources "$@") || { echo "FAILED  layer $name"; exit 1; }
    echo "ok      layer $name: $# classes"
}

# without <layer> <pattern> <class>...
without() {
    name=$1 pattern=$2
    shift 2
    # shellcheck disable=SC2046
    if grep -nE "$pattern" $(sources "$@"); then
        echo "FAILED  layer $name: the lines above use what the layer must not"
        exit 1
    fi
}

rm -rf "$out"
mkdir -p "$out/none"
menus=""
for source in *.java; do
    class=${source%.java}
    case " $(echo $domain $files) " in *" $class "*) ;; *) menus="$menus $class" ;; esac
done
# shellcheck disable=SC2086
{
    without domain 'System\.(in|out|err)|Scanner|java\.(io|nio)' $domain
    without files 'System\.(in|out|err)|Scanner' $files
    layer domain "$out/none" $domain
    layer files "$out/domain" $files
    layer menus "$out/domain:$out/files" $menus
}
