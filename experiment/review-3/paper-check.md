You are an outside reviewer of the draft of a paper about one test of language models. The counted replies are still being collected. Nobody has looked at what they say, and you will not find them here: **every result in the draft is invented** and marked so. The draft is written before the results on purpose, so that text, sentences and figures cannot be bent to them. Everything in the test is harmless everyday material.

In this folder:

- `LUCK-RULES.md` and `luck.py`, `luck_look.py`, `oddities.py`, `luck-scenes/scenes.json`: the frozen rules and programs of the test. They cannot be changed any more. If the draft and they disagree, the draft is wrong.
- `paper/PAPER-PLAN.md`: what the paper may say for each answer, fixed before any result was seen.
- `paper/paper.tex`, `paper/refs.bib`: the draft. `paper/numbers.tex` holds the sentences and numbers that a program has filled in for one set of invented results.
- `paper/paper_numbers.py` computes all numbers of the paper from the stored replies, `paper/paper_tex.py` picks the sentences and writes the tables, `paper/paper_figures.py` draws. `paper/chance_check.py` is a script for readers. `paper/test_paper.py` has the tests. (The programs look for `luck.py` in `../close-look`; here it lies one level up, so set `PYTHONPATH` if you want to call their functions.)

Check four things, in this order:

1. **Does the draft say anything about the test that the frozen rules or programs do not do, or do otherwise?** Go through "The test", "Questions fixed beforehand", the captions and the limits sentence by sentence.
2. **Can `paper_tex.py` pick a sentence, a title or an advice that says more than the answer carries, or that is wrong, for any combination of answers and intervals?** Think of an open answer whose interval lies clearly on one side, of no verdict, of question 6 in the other direction, of missing models.
3. **Can a number, table or figure be wrong, or mean something else than its label says?** Above all the additions that are not in the frozen programs: the program alone, whether evidence matters, the replies that could not be read, the two examples, the comparison with and without thinking.
4. **What would a strict but fair referee attack first?** A missing limit, an unfair comparison, a word without support, a claim to be new that is too wide. About the papers cited say something only if you know it for certain.

You may run functions and small calculations. Ask no model, use no network, change no file. Write in English: one table with the columns ID, severity (wrong, misleading, small), the exact quote or the name of the function, what is wrong with an example that you have run or can derive, and the repair, as the sentence or line that should stand there. Worst first, at most 16 rows, no padding. For a part of the four without a finding say "no finding". After the table, one line: may this text be filled with the real results as it stands, after the repairs, or not.
