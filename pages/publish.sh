#!/bin/sh
# Commits the site of pages/build/site/ to the local branch gh-pages, which GitHub Pages serves: one commit with the
# whole site, on top of the branch or as its first commit. It pushes nothing: `git push origin gh-pages` publishes it.
# The working tree has to be clean, so that the site matches a commit of the repository. Run it from the root of the
# repository, after sh pages/build.sh: sh pages/publish.sh
set -eu
cd "$(dirname "$0")/.."
site=pages/build/site
if [ ! -f "$site/index.html" ]; then
    echo "error: there is no site in $site. Build it first: sh pages/build.sh" >&2
    exit 1
fi
if [ -n "$(git status --porcelain)" ]; then
    echo "error: the working tree has changes. Commit them first, so that the site matches a commit." >&2
    exit 1
fi
./run pages run check

source=$(git rev-parse HEAD)
tree=$(mktemp -d)
cleanup() {
    git worktree remove --force "$tree" 2> /dev/null || true
    rm -rf "$tree"
}
trap cleanup EXIT
if git show-ref --verify --quiet refs/heads/gh-pages; then
    git worktree add --quiet "$tree" gh-pages
else
    git worktree add --quiet --detach "$tree"
    git -C "$tree" checkout --quiet --orphan gh-pages
fi
git -C "$tree" rm -r -f --quiet --ignore-unmatch .
cp -R "$site/." "$tree/"
git -C "$tree" add --all
if git -C "$tree" diff --cached --quiet; then
    echo "gh-pages already holds this site: nothing to commit."
    exit 0
fi
sh tools/hooks/run-python tools/check_content.py --repo "$tree" --staged
git -C "$tree" commit --quiet -m "docs(pages): publish the site of $(git rev-parse --short=7 HEAD)" \
    -m "Built from $source."
echo "gh-pages: $(git log -1 --format='%h %s' gh-pages)"
echo "Nothing was pushed. To publish it: git push origin gh-pages"
