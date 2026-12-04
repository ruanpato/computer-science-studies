#!/bin/sh
# Turns the drawings of a folder into images: frame-000.dot becomes frame-000.svg, and so on, with Graphviz. Then it
# writes frames.html, one page with all of them inside, which goes through the steps and needs no network.
#
#   sh render.sh <folder>
set -eu
here=$(dirname "$0")

fail() {
    echo "error: $1" >&2
    exit 1
}
html() { # a text for HTML
    sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g; s/"/\&quot;/g'
}

[ "$#" -eq 1 ] || fail "the command is: sh render.sh <folder>, with the folder that was given to --dot"
folder=$1
[ -e "$folder/frame-000.dot" ] || fail "$folder has no frame-000.dot; write the drawings with --dot $folder first"
command -v dot > /dev/null || fail "dot was not found; install Graphviz, or use the container"

count=0
for drawing in "$folder"/frame-[0-9][0-9][0-9].dot; do
    dot -Tsvg -o "${drawing%.dot}.svg" "$drawing" || fail "Graphviz could not draw $drawing"
    count=$((count + 1))
done

# The first two lines of a drawing are comments with the title and the caption.
{
    sed '/<!-- frames -->/,$d' "$here/page.html"
    printf '<h1>%s</h1>\n' "$(sed -n '1s|^// ||p' "$folder/frame-000.dot" | html)"
    for drawing in "$folder"/frame-[0-9][0-9][0-9].dot; do
        caption=$(sed -n '2s|^// ||p' "$drawing" | html)
        printf '<figure><img alt="%s" src="data:image/svg+xml;base64,' "$caption"
        base64 < "${drawing%.dot}.svg" | tr -d '\n'
        printf '"><figcaption>%s</figcaption></figure>\n' "$caption"
    done
    sed '1,/<!-- frames -->/d' "$here/page.html"
} > "$folder/frames.html"

echo "Drew $count image$([ "$count" -eq 1 ] || echo s) in $folder. $folder/frames.html goes through them."
