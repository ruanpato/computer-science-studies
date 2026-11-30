#!/bin/sh
# Checks the pages of one work of the area and the scripts they run, and compares what each check prints
# with tests/expected/<work>/. The pages are validated, their references listed and loaded from the web
# service; each script runs under Node.js with three.js replaced by recorders (tests/trace.mjs), and its
# trace is compared. No browser is needed, so what a page draws is not checked.
#
#   sh tests/run-tests.sh <work>            check, for example: sh tests/run-tests.sh threejs-scene
#   sh tests/run-tests.sh <work> --record   write the expected files from what the checks print now
set -u
cd "$(dirname "$0")/.."
work=${1:-}
record=no
[ "${2:-}" = --record ] && record=yes
case "$work" in
    threejs-scene)
        pages=threejs-scene/index.html stylesheets=threejs-scene/style.css
        scripts=threejs-scene/script.js modules=threejs-scene/script.js ;;
    threejs-basics)
        pages="threejs-basics/learning-0.html threejs-basics/learning-1.html"
        stylesheets=threejs-basics/style.css
        scripts="threejs-basics/learning-0.js threejs-basics/learning-1.js" modules= ;;
    *)
        echo "usage: sh tests/run-tests.sh threejs-scene|threejs-basics [--record]" >&2
        exit 2 ;;
esac
shared="tests/trace.mjs tests/served.mjs eslint.config.js"
build=$work/build expected=tests/expected/$work
mkdir -p "$build" "$expected"
passed=0 failed=0

check() { # name, description, command...
    name=$1 desc=$2; shift 2
    "$@" > "$build/$name.txt" 2>&1
    if [ "$record" = yes ]; then
        cp "$build/$name.txt" "$expected/$name.txt"
        echo "recorded $name"
    elif diff -u "$expected/$name.txt" "$build/$name.txt" > "$build/diff.txt"; then
        passed=$((passed + 1)); echo "ok      $name: $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $name: $desc"; sed 's/^/        | /' "$build/diff.txt"
    fi
}

# Whether each file follows prettier, with the indentation of the .editorconfig of the repository.
format() {
    for file in $pages $stylesheets $scripts $shared package.json; do
        prettier --check "$file" > /dev/null 2>&1
        case $? in
            0) echo "$file: follows prettier" ;;
            1) echo "$file: does not follow prettier; prettier --write formats it" ;;
            *) echo "$file: prettier cannot parse it" ;;
        esac
    done
}

# What eslint says of each script, in the rules of eslint.config.js, without line numbers.
lint() {
    eslint $scripts $shared > "$build/lint.log" 2>&1
    echo "exit $?"
    sed -e "s#^$(pwd)/##" -e 's/^ *[0-9]*:[0-9]* *//' "$build/lint.log"
}

# What html-validate and csstree-validator say of each file, without line numbers.
validate() {
    for file in $pages; do
        html-validate --formatter text "$file" > "$build/validate.log" 2>&1
        echo "$file: exit $?"
        sed -e "s#^$(pwd)/##" -e 's/^\([^:]*\):[0-9]*:[0-9]*: /\1: /' "$build/validate.log"
    done
    for file in $stylesheets; do
        csstree-validator "$file" > "$build/validate.log" 2>&1
        echo "$file: exit $?"
        sed 's/ at [0-9]*:[0-9]*//' "$build/validate.log"
    done
}

# The title of each page, each file it loads, and each module a module script imports outside comments:
# a local file is present or missing.
references() {
    for file in $pages $modules; do
        echo "$file"
        sed -n 's#.*<title>\(.*\)</title>.*#    title: \1#p' "$file"
        grep -v '^ *//' "$file" | grep -o -e '\(src\|href\)=["'"'"'][^"'"'"']*' -e 'from "[^"]*' |
            sed 's/^[a-z]*=["'"'"']//; s/^from "//' |
            while read -r ref; do
                case "$ref" in
                    http:* | https:*) echo "    $ref: on the web" ;;
                    *) if [ -e "$(dirname "$file")/$ref" ]; then echo "    $ref: present"; else echo "    $ref: missing"; fi ;;
                esac
            done
    done
}

check format "the pages, stylesheets and scripts follow prettier" format
check lint "the scripts pass the rules of eslint.config.js" lint
check validate "the pages follow html-validate:standard and the stylesheets are valid CSS" validate
check references "the title of each page, the files it loads and the modules it imports" references
check served "each page and its local files load from the web service" \
    sh -c "node tests/served.mjs $work; echo \"exit \$?\""
if [ "$work" = threejs-scene ]; then
    check scene "the three.js scene: what it builds, the models it loads, its keys, GUI and frames" \
        sh -c 'node tests/trace.mjs scene threejs-scene/script.js; echo "exit $?"'
    check scene-early-roll "ticking RollX before Pickle Rick loads keeps the frames coming" \
        sh -c 'node tests/trace.mjs scene-early-roll threejs-scene/script.js; echo "exit $?"'
else
    check learning-0 "the first study page: a spinning cube, then the part on groups" \
        sh -c 'node tests/trace.mjs script threejs-basics/learning-0.js; echo "exit $?"'
    check learning-1 "the second study page: the part on groups" \
        sh -c 'node tests/trace.mjs script threejs-basics/learning-1.js; echo "exit $?"'
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
