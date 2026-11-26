#!/bin/sh
# Tests the commit checks end to end: in a throwaway repository outside this one, with the hooks of
# tools/hooks installed, a normal commit goes in and commits with a fake key, an image, a home-folder path,
# a message outside the format or an attribution line are rejected.
set -u

root=$(cd "$(dirname "$0")/.." && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT INT TERM
passed=0 failed=0

repo=$scratch/repo
mkdir -p "$repo/tools"
cp -R "$root/tools/hooks" "$root/tools/check_content.py" "$root/tools/check_commits.py" \
      "$root/tools/check_content.toml" "$root/tools/install-hooks" "$repo/tools/"
cd "$repo" || exit 1
git init --quiet
git config user.name "Ruan Pato"
git config user.email "19377913+ruanpato@users.noreply.github.com"
git config core.autocrlf false
sh tools/install-hooks >/dev/null
git add tools && git commit --quiet -m "chore: add the checks" >/dev/null || exit 1

expect() { # description, "pass" or "reject", message, files to add...
    desc=$1 want=$2 msg=$3; shift 3
    git add "$@"
    if git commit --quiet -m "$msg" > "$scratch/out" 2>&1; then got=pass; else got=reject; fi
    if [ "$got" = "$want" ]; then
        passed=$((passed + 1)); echo "ok      $desc"
    else
        failed=$((failed + 1)); echo "FAILED  $desc (the commit was $got, expected $want)"
        sed 's/^/        | /' "$scratch/out"
    fi
    git reset --quiet --hard HEAD 2>/dev/null
    git clean --quiet -fd 2>/dev/null
}

echo "A short note." > note.md
expect "a normal commit goes in" pass "docs: add a short note" note.md

# The fake values are put together at run time, so that this file itself passes the content check.
printf 'aws_access_key_id = %s%s\n' "AKIA" "ABCDEFGHIJKLMNOP" > config.ini
expect "a fake access key is rejected" reject "chore: add a configuration" config.ini

printf '\211PNG\r\n\032\n%s' "not really an image" > diagram.dat
expect "an image is rejected, whatever its extension" reject "docs: add a diagram" diagram.dat

printf 'data = "%s/%s/project"\n' "/home" "someone" > paths.toml
expect "a home-folder path is rejected" reject "chore: add the paths" paths.toml

echo "Another note." > other.md
expect "a message outside the format is rejected" reject "Added another note" other.md

echo "Another note." > other.md
expect "a message with a final period is rejected" reject "docs: add another note." other.md

echo "Another note." > other.md
expect "a subject in Portuguese is rejected" reject "docs: adiciona outra nota" other.md

echo "Another note." > other.md
expect "an attribution line is rejected" reject "docs: add another note

$(printf '%s-by: %s' "Co-authored" "Someone <someone@example.com>")" other.md

sh tools/install-hooks --remove >/dev/null
echo "Plain text." > plain.md
printf '%s%s\n' "AKIA" "ABCDEFGHIJKLMNOP" >> plain.md
expect "without the hooks, Git does not check" pass "Free-form message" plain.md

echo
echo "$passed passed, $failed failed."
[ "$failed" -eq 0 ]
