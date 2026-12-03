#!/bin/sh
# Runs the program as a person would, from the outside: files, queries on the command line, pipes, errors and a
# terminal. Each check says in a sentence what it shows. It needs the program in build/prolog.
set -u
cd "$(dirname "$0")/.."
passed=0 failed=0
prolog=build/prolog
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

gives "-g prints every solution of a query, one per line" 'Who = jaci
Who = tonico
[exit 0]' "$prolog" -g 'parent(Who, caju)' examples/family.pl

gives "--first stops after some solutions, and the full stop of the query is optional" 'Who = jaci
[exit 0]' "$prolog" --first 1 -g 'parent(Who, caju).' examples/family.pl

gives "without a solution nothing is printed, and the exit status is 1" '[exit 1]' \
    "$prolog" -g 'parent(caju, Who)' examples/family.pl

gives "what a program writes goes to the output, and halt ends it with the status 0" 'one
two
[exit 0]' "$prolog" -g 'member(X, [one, two, three]), write(X), nl, X = two, halt'

gives "an error in a query goes after the solutions before it, with the exit status 2" 'N = 1, X = 4
error: nothing can be divided by zero
  in the goal X is 4//0
[exit 2]' "$prolog" -g 'member(N, [1, 0]), X is 4 // N'

gives "--limit ends a query that goes in a circle" 'error: stopped after 3,000 steps without an answer; the rules may go round in a circle
  the next goals were informed(cake, neide), informed(cake, neide)
[exit 2]' "$prolog" --limit 3000 -g 'informed(cake, zuleide)' examples/gossip.pl

printf 'duck(donalda).\r\nduck(patolino).\r\n' > "$out/crlf.pl"
printf "greets(X, 'AÇÃO') :- duck(X).\n" > "$out/accents.pl"
gives "two files make one program, with the line ends of Windows and in any locale" "X = donalda, W = 'AÇÃO'
X = patolino, W = 'AÇÃO'
[exit 0]" env LC_ALL=C "$prolog" -g 'greets(X, W)' "$out/crlf.pl" "$out/accents.pl"

printf 'lends(X, Y) :- owns(X, Z).\nowns(caju, hats).\n' > "$out/typo.pl"
gives "a variable that is there only once is a warning" "warning: Y is only once in the clause at $out/typo.pl, line 1; a _ before the name says that this is on purpose
warning: Z is only once in the clause at $out/typo.pl, line 1; a _ before the name says that this is on purpose
X = caju, Y = hat
[exit 0]" "$prolog" -g 'lends(X, Y), Y = hat' "$out/typo.pl"

gives "a mistake in a file shows its place, and nothing runs" 'error: expected a comma or ), and found :-
  at tests/broken.pl, line 3, column 12
    wrong(1, 2 :- fine(1).
               ^
[exit 2]' "$prolog" -g 'fine(X)' tests/broken.pl

gives "a file that does not exist is an error" 'error: cannot read no-such-file.pl: does not exist
[exit 2]' "$prolog" no-such-file.pl

gives "an option that does not exist is another" 'error: there is no option --frobnicate; prolog --help lists the options
[exit 2]' "$prolog" --frobnicate

printf '%%%% Wrong on purpose.\n?- X = 1.\nX = 2.\n' > "$out/wrong.session"
gives "a recorded session with another answer is an error" 'Wrong on purpose.
?- X = 1.
X = 1.
error: that is not the recorded answer, which is
  X = 2.
[exit 1]' "$prolog" --play "$out/wrong.session"

piped() { printf 'parent(X,\n  melissa).\n;\nX = potato + 1, Y is X.\nmember(X, [a, b]).\ntrue.\n,quit\nnever_read.\n' | "$prolog" examples/family.pl; }
gives "a session reads a pipe without prompts, takes ; as the next solution and goes on after an error" 'X = hortensia ;
X = limoeiro.
error: expected a number or an operation on numbers, and got potato
  in the goal Y is potato+1
X = a .
true.
[exit 0]' piped

unended() { printf 'member(X, [a, b])\n' | "$prolog"; }
gives "a query without a full stop is an error at the end of the pipe" 'error: this does not end with a full stop
  at input 1, line 1, column 1
    member(X, [a, b])
    ^
[exit 0]' unended

# The options of the GHC run time change the limits of the stack and of the heap.
printf 'hoard(Nuts) :- hoard([nut|Nuts]).\n' > "$out/hoard.pl"
gives "a list that never ends is an error and not a machine without memory" 'error: the query needs too much memory
[exit 2]' "$prolog" --limit 900000000 -g 'hoard([])' "$out/hoard.pl" +RTS -M64m -RTS

# The diagram in both READMEs is the one that the program draws.
"$prolog" --tree 'grandparent(Who, jilo)' examples/five-capybaras.pl > "$out/tree.mmd"
for readme in README.md README.pt-BR.md; do
    awk '/^```mermaid$/ { inside = 1; next } /^```$/ { if (inside) exit } inside' "$readme" > "$out/readme.mmd"
    same "the resolution tree in $readme is what --tree prints" "$out/tree.mmd" "$out/readme.mmd"
done

await() { # file, pattern ; waits until the file has a line with the pattern, for 30 seconds at most
    # The file is read while the program writes it, so a reading that fails is tried again too.
    tries=0
    until grep -q "$2" "$1" 2> /dev/null; do
        tries=$((tries + 1))
        [ "$tries" -lt 600 ] || return 1
        sleep 0.05
    done
}

interrupted() {
    mkfifo "$out/keys"
    : > "$out/session"
    "$prolog" --limit 900000000 < "$out/keys" > "$out/session" &
    pid=$!
    exec 3> "$out/keys"
    printf ',add spin :- spin.\nwrite(spinning), nl, spin.\n' >&3
    await "$out/session" spinning
    kill -INT "$pid"
    printf 'X is 40 + 2.\n' >&3
    exec 3>&-
    wait "$pid"
    cat "$out/session"
}
gives "an interruption stops the query that runs and not the session" 'spinning
error: interrupted
X = 42.
[exit 0]' interrupted

# script gives the program a terminal, which turns the prompts, the line editing and the colours on.
terminal() { # the options of the program ; types at a terminal and leaves what it shows in $out/terminal
    : > "$out/terminal"
    {
        await "$out/terminal" ',help for the commands'
        printf 'member(X,\r [tea, mate, milk]).\r'
        await "$out/terminal" 'X = tea'
        printf ';'
        await "$out/terminal" 'X = mate'
        printf '\r'
        printf 'grandp\t(goiaba, X).\r'
        await "$out/terminal" 'X = jilo'
        printf '\r\033[A\033[D\033[D\033[D\033[D\033[D\b\b\b\b\b\bcaju\r'
        await "$out/terminal" 'false'
        printf '\004'
    } | env -u NO_COLOR TERM=xterm script -qefc "$prolog $* examples/family.pl" "$out/terminal" > /dev/null
}
if command -v script > /dev/null; then
    terminal
    grep -o 'm\(X = tea\|X = mate\|X = jilo\|false\.\)' "$out/terminal" > "$out/actual"
    printf 'mX = tea\nmX = mate\nmX = jilo\nmfalse.\n' > "$out/expected"
    same "at a terminal, ; goes on with one key, Tab completes a name, the arrows bring lines back and answers have colours" \
        "$out/expected" "$out/actual"
    terminal --no-color
    grep -o 'm\{0,1\}\(X = tea\|X = mate\|X = jilo\|false\.\)' "$out/terminal" > "$out/actual"
    printf 'X = tea\nX = mate\nX = jilo\nfalse.\n' > "$out/expected"
    same "with --no-color the answers are plain" "$out/expected" "$out/actual"
fi

echo
echo "$passed checks of the program passed, $failed failed."
[ "$failed" -eq 0 ]
