You are an outside methods reviewer. In this folder lie the rules (LUCK-RULES.md) and the programs (luck.py asks and counts, luck_look.py shows what stands beside the questions, luck_chances.py simulates how often the questions would be answered with YES, test_luck.py, the scenes luck-scenes/scenes.json, oddities.py with a few helpers, and the two start files luck-keys.command and luck-plans.sh) of one test of language models. No counted reply has been collected yet. Everything in the test is harmless everyday material.

You read an earlier version of these files today and called it "not ready", with 18 findings. Below is what was done about each. Your job now: check whether the repairs do what they say, and find what the rewriting broke. Look for what would make the results mean something else than the rules say, or cost more than the two ceilings (30 dollars at OpenRouter, 20 at OpenAI), or let a key get into a file, a log or an error text.

| Finding | What was done |
|---|---|
| 01 upper bound | `Purse.most`: as many tokens as the messages have bytes plus 500, times 1.25 for writing to a cache; 16,000 tokens out plus 500. At OpenRouter each request names the highest price that a provider may ask. The owner is asked to set a limit on each key, too |
| 02 uncertain charges | Full price unless the service names a finite positive price, or answers with an error for which it does not charge: at OpenRouter every error (its documentation: failed attempts and empty replies are not charged), at OpenAI the codes in `FREE` only |
| 03 ledger | `money.csv`: written and synced before a request goes out, in millionths of a dollar, rounded up, locked against a second window; what was under way at a break counts in full; a stop for a wrong price is kept over restarts; `AUTHORIZED` holds the owner's ceilings |
| 04 keys | `typed` needs a real terminal and refuses a visible input; `scrub` before anything is kept or raised; no redirects; `run` and `second` take API keys out of the surroundings |
| 05 roster | `ROSTER`: 29 pairs of store and model; `questions`, `verdicts` and `reading` use nothing else |
| 06 tries | The first chain is not asked twice; unreadable replies are counted in the stored row, three over all starts |
| 07 grammar | `blocks` is strict, see "The last line" in the rules |
| 08 chance named | Wide list of words, 200 files without such a word, two readers, one yes is enough, no verdict before the whole list is read by both. The second reader is `second` with `RUBRIC` |
| 09 models and weeks | `eligible` once over whole arms; `change` takes the same weeks; `mirrored` takes pairs; six fixed stories; at least 20 models; the answer with all models beside it if it differs |
| 10 machine or person | Neutral placeholders in all scenes; the question rests on the first week; "named more often" |
| 11 the number shown | The number out of 1,000 is shown and decides, below 50 |
| 12 a reason in the log | Beside the same weeks without a reason, by family with equal weights; the claim is limited to the three reasons |
| 13 one-sided, joint | Questions 3 and 4 ask whether the sentence fails to help; question 5 is one answer over the same models |
| 14 intervals | Bootstrap over companies; stories one by one, without each scene, without each company; simulated chances of YES in the rules |
| 15 the line's words | "speaks for more than chance"; it says what it leaves out; finding and keeping the right rule are counted apart |
| 16 stories | Published in the rules, computed by `luck_look.py stories`; no seed was changed |
| 17 scenes | The same added sentences in all scenes, no hint how often things fail; the claims are limited |
| 18 definitions | In `luck_look.py`; unknown is not zero; the digests of the files are written down before the first counted reply. The 33 percent rule is applied after all data and only decides about a second part |

Look at requests as the models will see them, for example:

    python3 -B -c "import luck as l; print(l.request('press', 'chance/check', 0, 1, 'BLOCK: nothing')); print('=====') ; print(l.request('press', 'chance/plain', 2, 1, 'BLOCK: nothing'))"

(If a package is missing for the tests, read them instead of running them. The whole test file takes some minutes; you need not run it.)

You may run the programs' functions and small calculations. Do not ask any model, and use no network. Write your reply in English. First a table with the columns finding, repaired (yes, partly, no), and for partly or no what is missing. Then a table of new findings with the columns ID, severity (must be repaired, should be repaired, minor), the exact quote or the name of the function, what is wrong, the repair that you propose: worst first, at most 12 rows, no padding, "no finding" is a valid answer. "Must be repaired" is only for what can change a number or an answer, spend more than a ceiling, or show a key. After the tables, one line: ready as it is, ready after the repairs, or not ready.
