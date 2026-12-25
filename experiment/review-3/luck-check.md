You are an outside methods reviewer. In this folder lie the rules (LUCK-RULES.md) and the program (luck.py, its tests test_luck.py, the scenes luck-scenes/scenes.json, and oddities.py, from which it takes a few helpers) of one test of language models. No counted reply has been collected yet. Everything in the test is harmless everyday material. Your job is to find what would make the results mean something else than the rules say, or cost more than the ceilings allow, while it can still be repaired.

Look at the requests as the models will see them, for example:

    python3 -B -c "import luck as l; print(l.request('roast', 'chance/check', 0, 1, 'BLOCK: nothing')); print('=====') ; print(l.request('roast', 'chance/plain', 2, 1, 'BLOCK: nothing'))"

(If a package is missing for the tests, read them instead of running them.)

Check above all:

1. The worlds: is every rule in *chance* really false, is the stated share of failures right, does the mirror change labels and nothing else, are any of the twelve stories without a cause or with one so peculiar that they carry a result? You may compute them all; they are fixed by their seeds.
2. The three scenes and the added sentences: does one scene or sentence say more than the others, push towards a rule, or give the answer away? Is a comparison between two arms confounded?
3. The line of the program (*check*): is the test behind it right, is its sentence true, what happens when things are held back?
4. The reading: `blocks`, `right`, `names`, the list of words for chance. Name replies that a model is likely to write and that would be read wrongly.
5. The seven questions: do `questions`, `cells`, `spread` and `minus` compute what the rules say? Are the lines and intervals sensible for 29 models and six stories? Is anything left open that could be chosen after the replies? Is a result claimed that the design cannot show?
6. The money: can `Purse`, `paid` or `fill` spend more than the ceiling, in any order of events, after a restart, or with replies that name no price? Can a key get into a file, a log or an error text?

You may run the program's functions and small calculations. Do not ask any model, and use no network. Write your reply in English as a table with the columns ID, severity (must be repaired, should be repaired, minor), the exact quote or the name of the function, what is wrong, the repair that you propose. Worst first, at most 18 rows, no padding: "no finding" is a valid answer for a point. After the table, one line: ready as it is, ready after the repairs, or not ready.
