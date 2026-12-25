#!/bin/sh
# Builds the text: build.sh FOLDER [RUN]. FOLDER holds numbers.json and the five pictures, RUN the replies that they come from (none for invented numbers).
# The pictures are drawn in a cell (see paper_figures.py), the rest here. If the mean of question 1 lies below 33 percent, the rules want one honest page and no paper:
# then short.tex is built instead. A number without a source stops the build. build/MANIFEST.json says what the PDF is made of.
set -e
cd "$(dirname "$0")"
python=${PYTHON:-python3 -B}  # 3.12 or later, with certifi
export TZ=UTC  # the PDF carries the time at which it was made
mkdir -p generated build
[ "$1" = numbers ] || cp "$1"/figure-*.pdf generated/  # in the published repository they lie in numbers/, where LaTeX finds them
$python paper_tex.py "$1/numbers.json" generated/
which=$(cat generated/which)
$python claims.py "$which.tex" build
latexmk -g -pdf -interaction=nonstopmode -halt-on-error -outdir=build "$which.tex" > build.log 2>&1 || { tail -40 build.log; exit 1; }
grep -E "Warning: (Citation|Reference)|undefined|Overfull" "build/$which.log" | sort | uniq -c | head -20 || true
$python manifest.py "$@"
