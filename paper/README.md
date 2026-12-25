# The paper

[`paper.pdf`](paper.pdf) is built from what lies here.

| File | What it is |
|---|---|
| `paper.tex`, `scheme.tex`, `refs.bib` | The text. Every result in it is a macro that a program fills in. `short.tex` is the one page that would have stood in for the paper if the first question had failed |
| `numbers/` | `numbers.json` with every number of the paper, and the five pictures |
| `generated/` | Sentences and tables, made from `numbers.json` |
| `paper_numbers.py` | From the replies to `numbers.json` |
| `paper_tex.py` | From `numbers.json` to the sentences. For each answer it picks one of several sentences that were written before any result was seen. It also writes what was added after the results; Section 8 of the paper names that |
| `paper_figures.py` | The pictures |
| `claims.py`, `claim-ledger.csv` | Every number in the text with its source. A number without one stops the build |
| `recount.py` | A second program that counts, written by GPT-6.3 Astra from the rules and the scenes, for questions 1 and 3 to 7 |
| `chances_left.py`, `chances-left.txt`, `chances-left-runs.csv` | What the rules can still find out with the files that are really there: simulation |
| `PAPER-PLAN.md` | How the paper would be told, for each possible answer. Written before any result, with dated addenda |
| `prior-art.md` | The matrix of earlier work, how each was read, and what in it speaks against us |
| `evidence-assessment.md` | What went otherwise than planned, and what may be said because of it |
| `test_paper.py` | The tests |

```sh
latexmk -pdf paper.tex          # LaTeX alone
./build.sh numbers              # sentences, tables, ledger and PDF anew from numbers.json; needs Python 3.12, certifi and LaTeX
```

In `PAPER-PLAN.md` and the other pages of that time, `close-look/` is the folder `experiment/` of this repository, `BOUNDARIES.md` is the working log from which `experiment/LUCK-LOG.md` was made, and "the owner" is the author.

At the end of a build `manifest.py` says "NOT the frozen programs" and "NOT the frozen third version". That is true here: four of the ten frozen files and one of the five of the third version were changed for the publication (`experiment/CHANGED.md`). None of the five holds a rule for counting.
