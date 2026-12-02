#!/bin/sh
# Runs the program as a person would, from the outside: files, expressions, pipes, errors and a terminal.
# Each check says in a sentence what it shows. It needs the program in build/scheme.
set -u
cd "$(dirname "$0")/.."
passed=0 failed=0
scheme=build/scheme
out=build/program-tests
rm -rf "$out"
mkdir -p "$out"

same() { # what it shows, file with the expected text, file with the actual text
    if diff -u "$2" "$3" > "$out/diff"; then
        passed=$((passed + 1)); echo "ok      $1"
    else
        failed=$((failed + 1)); echo "FAILED  $1"; sed 's/^/        | /' "$out/diff"
    fi
}

gives() { # what it shows, the expected text, command... ; compares stdout, stderr and the exit status
    what=$1
    printf '%s\n' "$2" > "$out/expected"
    shift 2
    { "$@"; echo "[exit $?]"; } > "$out/actual" 2>&1 < /dev/null
    same "$what" "$out/expected" "$out/actual"
}

for program in examples/*.scm; do
    name=$(basename "$program" .scm)
    "$scheme" "$program" > "$out/$name.txt" 2>&1
    same "$program prints what examples/expected/$name.txt has" "examples/expected/$name.txt" "$out/$name.txt"
done

gives "an expression on the command line prints its value, and a definition nothing" '42
"text"
[exit 0]' "$scheme" -e '(define x 42) x "text"'

printf '(define (halve n) (/ n 2))\r\n(display (halve 3))\r\n(newline)\r\n' > "$out/crlf.scm"
gives "a file with the line ends of Windows runs like any other" '3/2
[exit 0]' "$scheme" "$out/crlf.scm"

printf '(define (shout text) (string-append text "!"))\n' > "$out/one.scm"
printf '(display (shout "AÇÃO"))\n(newline)\n' > "$out/two.scm"
gives "two files share their definitions, in any locale" 'AÇÃO!
[exit 0]' env LC_ALL=C "$scheme" "$out/one.scm" "$out/two.scm"

printf '(display "before")\n(newline)\n(define (f x)\n\t(car x))\n(f 1)\n(display "after")\n' > "$out/wrong.scm"
gives "an error in a file stops the program, shows the line and gives the exit status 1" "before
error: car: expected a pair, got 1
  at $out/wrong.scm, line 4, column 2
     (car x))
     ^
[exit 1]" "$scheme" "$out/wrong.scm"

printf '(display "never printed")\n(display (+ 1 2)\n' > "$out/open.scm"
gives "nothing of a file runs when a parenthesis is missing" "error: this ( is never closed
  at $out/open.scm, line 2, column 1
    (display (+ 1 2)
    ^
[exit 1]" "$scheme" "$out/open.scm"

gives "a program chooses its exit status" '[exit 3]' "$scheme" -e '(exit 3) (display "never printed")'

gives "a file that does not exist is an error" 'error: cannot read no-such-file.scm: does not exist
[exit 1]' "$scheme" no-such-file.scm

gives "an option that does not exist is another" 'error: there is no option --frobnicate; scheme --help lists the options
[exit 2]' "$scheme" --frobnicate

printf ';; Wrong on purpose.\n> (+ 1 1)\n3\n' > "$out/wrong.session"
gives "a recorded session with another answer is an error" 'Wrong on purpose.
> (+ 1 1)
2
error: that is not the recorded answer, which is
  3
[exit 1]' "$scheme" --play "$out/wrong.session"

piped() { printf '(define x 2)\n(* x\n   21)\n(car x)\n(display "hi")\n,quit\n(never read)\n' | "$scheme"; }
gives "a session reads a pipe without prompts and goes on after an error" '42
error: car: expected a pair, got 2
  at input 3, line 1, column 1
    (car x)
    ^
hi
[exit 0]' piped

# The options of the GHC run time change the limits of the stack and of the heap.
gives "a list that never ends is an error and not a machine without memory" 'error: the program needs too much memory
  at the expression, line 1, column 45
    (define (hoard nuts) (hoard (cons 1 nuts))) (hoard (list))
                                                ^
[exit 1]' "$scheme" -e '(define (hoard nuts) (hoard (cons 1 nuts))) (hoard (list))' +RTS -M64m -RTS

await() { # file, pattern ; waits until the file has a line with the pattern, for 30 seconds at most
    tries=0
    until grep -q "$2" "$1"; do
        tries=$((tries + 1))
        [ "$tries" -lt 600 ] || return 1
        sleep 0.05
    done
}

interrupted() {
    mkfifo "$out/keys"
    : > "$out/session"
    "$scheme" < "$out/keys" > "$out/session" &
    pid=$!
    exec 3> "$out/keys"
    printf '(define (spin) (spin))\n(begin (display "spinning") (newline) (spin))\n' >&3
    await "$out/session" spinning
    kill -INT "$pid"
    printf '(+ 40 2)\n' >&3
    exec 3>&-
    wait "$pid"
    cat "$out/session"
}
gives "an interruption stops the program that runs and not the session" 'spinning
error: interrupted
  at input 2, line 1, column 1
    (begin (display "spinning") (newline) (spin))
    ^
42
[exit 0]' interrupted

# script gives the program a terminal, which turns the prompts, the line editing and the colours on.
terminal() { # the options of the program ; types at a terminal and leaves what it shows in $out/terminal
    : > "$out/terminal"
    {
        await "$out/terminal" ',help for the commands'
        printf '(list "first"\r "second")\r'
        await "$out/terminal" '("first" "second")'
        printf '\033[A\025(squ\t 5)\r'
        await "$out/terminal" 25
        printf '\033[A\033[D\b7\r'
        await "$out/terminal" 49
        printf '\004'
    } | env -u NO_COLOR TERM=xterm script -qefc "$scheme $*" "$out/terminal" > /dev/null
}
if command -v script > /dev/null; then
    terminal
    grep -o 'm\(("first" "second")\|25\|49\)' "$out/terminal" > "$out/actual"
    printf 'm("first" "second")\nm25\nm49\n' > "$out/expected"
    same "at a terminal, Tab completes a name, the arrows bring lines back and values have colours" \
        "$out/expected" "$out/actual"
    terminal --no-color
    # The last characters before a value are the ones that end the line editing, and no colour.
    grep -o '>\(("first" "second")\|25\|49\)' "$out/terminal" > "$out/actual"
    printf '>("first" "second")\n>25\n>49\n' > "$out/expected"
    same "with --no-color the values are plain" "$out/expected" "$out/actual"
fi

echo
echo "$passed checks of the program passed, $failed failed."
[ "$failed" -eq 0 ]
