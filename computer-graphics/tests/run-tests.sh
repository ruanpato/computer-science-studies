#!/bin/sh
# Checks the pages of one work of the area and the scripts they run: the format, the lint and the markup of
# each file are compared with tests/expected/<work>/. The page of the scene is then opened in a browser without a
# window, with the tests of the work itself. The study scripts run under Node.js with three.js replaced by
# recorders (tests/trace.mjs), and their traces are compared, so what those pages draw is not checked.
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
        scripts="$(echo threejs-scene/*.js threejs-scene/*.mjs threejs-scene/tests/*.mjs) threejs-scene/package.json" ;;
    threejs-basics)
        pages="threejs-basics/learning-0.html threejs-basics/learning-1.html"
        stylesheets=threejs-basics/style.css
        scripts="threejs-basics/learning-0.js threejs-basics/learning-1.js" ;;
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
    eslint $(echo "$scripts" | sed 's/[^ ]*\.json//') $shared > "$build/lint.log" 2>&1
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

# The title of each page and each file it loads: a local file is present or missing.
references() {
    for file in $pages; do
        echo "$file"
        sed -n 's#.*<title>\(.*\)</title>.*#    title: \1#p' "$file"
        grep -o '\(src\|href\)=["'"'"'][^"'"'"']*' "$file" | sed 's/^[a-z]*=["'"'"']//' |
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
if [ "$work" = threejs-scene ]; then
    [ "$record" = yes ] && exit 0
    if node --test --test-reporter=spec threejs-scene/tests/*.test.mjs > "$build/node-test.txt" 2>&1; then
        passed=$((passed + 1)); echo "ok      node-test: the objects of the scene, and the page in a browser"
    else
        failed=$((failed + 1)); echo "FAILED  node-test: the objects of the scene, and the page in a browser"
    fi
    sed 's/^/        | /' "$build/node-test.txt"
    if (cd threejs-scene && node tests/demo.mjs) > "$build/demo.txt" 2>&1; then
        passed=$((passed + 1)); echo "ok      demo: the demo plays to the end, and each step does what it says"
    else
        failed=$((failed + 1)); echo "FAILED  demo: the demo plays to the end"; sed 's/^/        | /' "$build/demo.txt"
    fi
else
    check references "the title of each page and the files it loads" references
    check served "each page and its local files load from the web service" \
        sh -c "node tests/served.mjs $work; echo \"exit \$?\""
    check learning-0 "the first study page: a spinning cube, then the part on groups" \
        sh -c 'node tests/trace.mjs script threejs-basics/learning-0.js; echo "exit $?"'
    check learning-1 "the second study page: the part on groups" \
        sh -c 'node tests/trace.mjs script threejs-basics/learning-1.js; echo "exit $?"'
fi

[ "$record" = yes ] && exit 0
echo
echo "$passed checks passed, $failed failed."
[ "$failed" -eq 0 ]
