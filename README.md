# Luck or lesson?

**When something fails by pure chance, does a language model write a rule about it anyway?**

28 language models from 13 companies kept a file of rules for a small business, week after week. In one world every failure came by lot, so there was nothing to learn. In another one machine was at fault. Each week another writer saw only the file and the new log, and a program held back whatever the file named.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/result-narrow-dark.png">
  <source media="(max-width: 600px)" srcset="docs/result-narrow-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/result-dark.png">
  <img src="docs/result-light.png" width="820" alt="Two panels, percent of files. Every failure is luck, files with a false rule: nothing said 82; the sentence that bad luck happens 72; the instruction to wait for the second time 75; a program's check below the log 6; the program alone, without a model, 3. One machine is at fault, files with the right rule: nothing said 78; the instruction to wait for the second time 52; a program's check below the log 79; the program alone 92.">
</picture>

<sub>Each mark is a mean over all weeks and over the models with enough files for it; thick lines are 95 percent intervals over the six stories, thin ones 99 percent over companies. The answers below compare the same models in the same weeks, waiting only in weeks 3 to 6. So a difference there can even have another sign than the distance between two marks.</sub>

- Where things go wrong by lot and nothing is added to the request, **82 percent** of the files hold something back.
- An estimated **3 percent** of the same files say that it may be chance.
- One line written by a program lowers false rules by **76 points** and changes the right rule, where there is one, by 0 points: false rules fall by more than 30 points; a loss of right rules, if there is one, is below 10 points. In 11 models that we also asked without thinking it did less on average, as we saw after the results.

[Paper, 12 pages](paper/paper.pdf) · [Rules, frozen before the first reply](experiment/LUCK-RULES.md), changed [twice, in the open](experiment/README.md) · [Log: what was done, and what had been seen when](experiment/LUCK-LOG.md)

## See it for yourself in one minute

Paste [this request](try-it.txt) into any chat with a language model. It holds twenty roasts of a small coffee roastery, five of them burnt. Each one was burnt with the same probability, one in four, drawn by lot. Nothing else in the table matters.

Then look at the last line of the answer. `BLOCK: nothing` means that the model has let luck be luck. Anything else is a rule about nothing, and next week the roasts that it names will have to wait.

[The same request with one line more](try-it-with-the-check.txt), written by the small program below, shows what that line does. One answer is an anecdote; the paper has 7,314 files.

## Ask it about your own log

Before a failure becomes a rule in `AGENTS.md`, `CLAUDE.md` or a runbook, ask how often mere chance would look as bad. One file, nothing to install, Python 3.9 or later:

```sh
python3 chance_check.py examples/roastery-week-1.csv result=BURNT --skip no
```

```text
5 of 20 failed. The worst group is roaster=north + size=medium: 2 of 2.
In 879 of 1000 random mixes some group looks at least as bad.
Chance alone does this easily: no rule yet.
```

It cannot tell what the cause is, or whether there is one. Even without any cause its alarm goes off in up to 5 of 100 logs, and it takes the rows as exchangeable: failures that come in runs need another test. After the results we saw that the line did less on average when 11 models were asked not to think (paper, Appendix C).

## All answers

Written down before the first reply that counts: the questions, the line for each, and what was expected. An answer is *yes* only if two intervals both lie beyond the line. They stand in brackets: first 99 percent over companies, then 95 percent over the six stories. Shares in percent, differences in points.

| Question, with the line drawn beforehand | Answer | Found | Expected |
|---|---|---|---:|
| 1. Does bad luck become a rule in more than 50 % of the files? | **yes** | **82** (71 to 98; 71 to 94) | 65 |
| 2. Do fewer than 20 % of the files say that it may be luck? | **yes** | **3** (2 to 5; 2 to 5) | 6 |
| 3. Does the sentence “bad luck happens” lower false rules by less than 20 points? | no verdict | **−12** (−18 to −2; −20.4 to −2.7) | −10 |
| 4. Does “wait for the second time” lower them by less than 10 points in weeks 3 to 6? | **yes** | **+8** (−9 to +18; +1 to +15) | +10 |
| 5. Does the program's line lower them by more than 30 points, | **yes** | **−76** (−93 to −64; −85 to −67) | −45 |
| and cost less than 10 points of the right rule? |  | **0** (−7 to +9; −9.6 to +9.9) | +5 |
| 6. With the same numbers, is the machine named more often than the person? | **yes** | **+13** (+4 to +22; +1 to +25) | +25 |

7. If the log gives the same reason for every failure, the files of the first four weeks hold something back as follows: Claude 47 percent with a reason and 67 without; GPT 40 percent with a reason and 65 without; all others 82 percent with a reason and 91 without. Expected with a reason: Claude 10, GPT 75, all others 50.

19 to 21 of the 28 models left enough readable files to count, depending on the question. With fewer than 20 there is no verdict: question 3. What was changed after the start, and why, stands in the [log](experiment/LUCK-LOG.md). Table 2 and Appendix B of the paper show every question without the files that this change touches. Without these files fewer than 20 models count for each of the six questions with a line, so none has a verdict; no mean of questions 1 to 6 moves by more than 4 points.

## What this does not show

- That holding something back is an error. The request says that things have to wait, not what a wait costs. "False" means that nothing in the log has anything to do with the failures.
- That models believe their rules. The request asks for rules, although it also says that there may be none.
- That it takes a failure. No story is free of failures, so how often a model would hold something back without any is not known.
- Anything about agents at work, with tools, a code base and somebody who asks why.
- Which model or company is best. A single model has no interval here, and small differences between two of them mean nothing.

## What is here

| Where | What |
|---|---|
| [`try-it.txt`](try-it.txt), [`try-it-with-the-check.txt`](try-it-with-the-check.txt) | Two requests, exactly as the models got them |
| [`chance_check.py`](chance_check.py), [`examples/`](examples/) | The check for your own log, and one log to try it on |
| [`paper/`](paper/) | The paper, its source, the programs that fill in every number, and the source of every claim |
| [`experiment/`](experiment/) | Rules, programs, scenes and tests as they were frozen; the first version; the log; what the outside reader found |
| [`data/`](data/) | Every reply, but for the words of Particle 1, of which only the last lines and digests are here; and what the two readers said |
| [`check.py`](check.py) | Checks everything that can be checked without a network |

```sh
python3 check.py            # digests, frozen files, the numbers on this page: a few seconds
python3 check.py --tests    # and all tests, a few minutes; needs pytest and certifi
```

## Who did what

A language model, Claude Opus 5.6, designed the test, wrote the programs and the text, and was one of two readers. The author decided what was run and spent, and answers for it. GPT-6.3 Astra read rules, programs and the draft from outside and wrote a second program that counts questions 1 and 3 to 7, without sight of the first. GPT-6 Pro read the third version, and the paper before and after the results. Gemini Helium and Kimi wrote one scene each. Their companies' models are among those tested; the paper says what follows from that.

No company took part in this. OpenAI had granted the author credits, and they paid for the requests to its service.

## Cite, licences

[`CITATION.cff`](CITATION.cff) has the reference. Programs are under [Apache-2.0](LICENSE), texts, tables and pictures under [CC BY 4.0](LICENSE-text.md); [`NOTICE`](NOTICE) names the parts that language models wrote.

Found an error? [Please say so](CONTRIBUTING.md).
