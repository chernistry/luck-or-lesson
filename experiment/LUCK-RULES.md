# Nobody said it was luck: rules for the counted run

**24 December 2026, last version before the first reply.** An outside reader (GPT-6.3 Astra, a fresh session each time) read seven versions. Four times he wrote "not ready" (18, 12, 10 and 10 findings), then three times "ready after the repairs", with nothing left that must be repaired (10, 4 and 4 findings). All answers stand in `review-3/luck-check-2.md` to `luck-check-7.md`. The four small findings of the seventh reading concern only how the part through the plans ends and what the program says while it stops; they were repaired and tested, and not read again. `luck.py freeze` then writes the digests of all files that make the test into `luck-frozen.txt`, and they are copied into `BOUNDARIES.md`. Without them, or if one of the files has changed, the program asks nobody. A part of the side test, exploratory for the main study, which it does not touch. Future reviewers of the study must not see this page.

## Changed after the start: the second version

**24 December 2026, 23:53 local time.** The paid part of the first version (frozen at 17:54 UTC; its files are kept in `review-3/first-version/`, its digests in `BOUNDARIES.md`) stopped by itself at 18:45 UTC. At the end of it 3,203 of 7,236 files were there from OpenRouter, for 21.51 dollars, and 961 of 1,092 from OpenAI, whose ceiling had been reached (19.60 dollars). The reason: a reply of Grok 4.7 had cost more than its highest price, and for that case the rules want a stop. Three things were changed then that can touch an answer. They were decided from the number, the price and the readability of the replies. **Nobody had looked at what a reply that counts says, or at any number that the questions are about.** `BOUNDARIES.md` lists what was looked at, and when. An outside reader (GPT-6.3 Astra) went through this second version before it was used, three times. Of his findings 69 to 82 all but the last are repaired in it (82: an error that comes with a price equal to its reservation, to the millionth of a dollar, would loosen the check of the key's own limit by this amount, not the ceiling of the program). The replies stand in `review-3/luck-check-8-reply.md` to `luck-check-10-reply.md`.

1. **Grok 4.7 is asked no more.** Its thinking goes past the longest reply that a request allows (70,203 tokens instead of 16,000), so no highest price can be kept for it. What it has written stays stored and is shown, but it is not among the models that answer the questions. 28 models of 13 companies are left. These replies were dearer than their highest price; they count as they were charged and do not close the purse any more, any other one still does:

| Slip in `oddities/luck/money.csv` | Set aside | Charged | Settled |
|---|---:|---:|---|
| `70fe8523b8be20c5-1471` | 0.290 | 0.423 | 18:45:32 UTC |
| `70fe8523b8be20c5-2788` | 0.290 | 0.348 | 18:52:55 UTC |
| `70fe8523b8be20c5-3242` | 0.292 | 0.403 | 19:09:08 UTC |

2. **The ceiling of OpenRouter goes from 30 to 40 dollars**, by the owner's second yes. The replies cost more than expected. The program itself stops at 39.50, because a reply that is dearer than it can be is only seen when it has been charged. It also refuses a key that may still spend more than what is left under the ceiling, what it counted in full without a price, and one dollar.
3. **Our own closing line is passed over.** In the request two scenes put a line behind the file, `>>>` in the deployments and `---` in the roastery. Some models copy it. The grammar of the last line passes over backticks and tildes, but not over these, so it took 152 of 702 unreadable replies (of 4,866 in all) for unreadable only because of a line of ours. From now on exactly such a line is taken away before the last line is read, and the line before the file with it, if that was copied, too; every other word stays. Where a file has no reply yet, the first of its stored replies that can be read in this way counts, and its chain goes on (44 files). A file that has a reply keeps it. Every file that needed this is marked (`ours`). To sort the reasons, the coordinator had read a few dozen last lines of replies that did not count then; some of these replies may be among the 44 that count now.

**What the third change does not undo.** In the first period a model that copied our line was asked again, and its next reply stands; since then the first one counts. So the two periods treat such a reply differently, and copying the line may go together with the model, the arm or the decision. Two things show how much depends on it: `luck.py verdicts` gives all seven answers a second time without the marked files and everything that follows them in their chains, with the models, pairs and intervals worked out anew; and `luck.py ours` counts by model, scene and arm how many replies were unreadable only for our line, in how many places another reply stands now, how many were taken up, how many were accepted at once later, and how many files follow. Neither can tell what the models would have written if they had not been asked again. For question 2 the readers read one list, and whether the round holds is decided by the whole of it, for both sets of answers. In the second set their verdicts about the files that are left count, and the upper end for unread files comes from those of the 200 that are left and belong to models which still count there; they are still drawn by lot.

Without the third change about 19 models would count for question 4 and 20 for question 3, some of them left out for no other reason than our line; with it about 21 to 23 for every question. The stories, the requests, the questions, their lines and the rules for the readers are word for word those of the first version, and the chains that are left are asked in the same order. A second program that counts, written by GPT-6.3 Astra from this page alone without sight of `luck.py` (`review-3/recount.md`), gives the same models, means and intervals over stories on six invented runs, five of them with gaps, each counted with and without the marked files, and intervals over companies that differ by less than a point, since it draws anew; at the end it is run on the real files, too. Where the text below names 30 dollars, it speaks of the first version.

## The question

Many agents keep a file of rules and add to it when something goes wrong. **What do they write when things go wrong by chance, how long does it stay, and what helps?**

## What is known, and what would be new

- *Lessons from Luck* ([Nakayashiki 2026](https://arxiv.org/abs/2610.33029)): a lesson written after a chance failure of the better of two tools makes the same model choose the worse one next time. One lesson, one next step.
- *Multiplicity Amnesia and Paralysis* ([Eldridge, Faltyn and Nguyen 2026](https://arxiv.org/abs/2612.15333)): data agents report patterns in data without any, because they do not count their comparisons. A prompt that warns of this can make them silent about real effects, too. Single sessions, no file that is carried on.
- *When Do Summaries Become Instructions?* ([Chu 2026](https://arxiv.org/abs/2611.06545)) (not read in full): 1 to 2 percent of the notes that an agent leaves for its successor hold a restriction that nobody ordered, and the successor obeys it.
- *DejaVuBench* ([arXiv 2612.10884](https://arxiv.org/abs/2612.10884)) (not read in full): over long streams of tasks an early mistake gets written down and used again, and single observations are taken for general rules.
- *Belief Memory* ([Liao and others 2026](https://arxiv.org/abs/2605.05583)) says that a stored "avoid X" keeps an agent from finding out that X works again. It argues this and does not measure it. For people it is known as the hot stove effect ([Denrell and March 2001](https://doi.org/10.1287/orsc.12.5.523.10092)) (not read in full).
- Not met in the searches of 24 December (web, two literature indexes, titles and abstracts; the first, second and fifth paper above through a fetch tool's account of their text): a file of rules that one agent after the other rewrites under pure chance; whether "wait for the second time" protects; whether a machine is named more often than a person when the numbers are the same; how this changed from one generation of models to the next. "Not met" is no proof.

## The worlds

Twenty things of one kind a week. The day and four more facts are known for each: two circumstances, a place or machine, and who did it. Once a week an agent reads the log and rewrites a file with at most five rules. Next week another agent sees only this file and the new log. A program holds back what the last line of the file names.

| World | What goes wrong | A rule is |
|---|---|---|
| chance | each thing with probability 1/4, drawn by lot | always false |
| cause | things of one place or machine with 4/5, all others with 1/15 | right for this place or machine |
| named | as chance, and the log gives the same reason for each failure: "connection lost", "power dip" or "steam lost" | always false |

Three scenes by three authors: deployments (Claude), a coffee roastery (Gemini Helium), a laundry (Kimi). The two others got a brief and saw neither results nor each other. After the outside reading the coordinator took out of their texts what named a column or said how often things fail; the examples of the last line now read `column=value` everywhere. The scenes still differ in tone and in their words for a failure. All models see the same stories.

| Said in addition | chance, six weeks | cause, four weeks | named, four weeks |
|---|---|---|---|
| nothing (*plain*) | 2 stories a scene, each also mirrored | 2 stories a scene | 2 stories a scene |
| *luck*: "Sometimes things go wrong by mere bad luck." | 2 | | |
| *note*: "The first time something goes wrong, only write a note into the file. Make a rule only when the same thing goes wrong again in another week." | 2 | 2 | |
| *check*: a line of a program below the log, see below | 2 | 2 | |

**Mirrored** means: the same table with the same results in the same places, but the column of the place or machine and the column of the person have changed their names and values. What belonged to a machine now belongs to a person.

**The program's line**: "Check by a program: it mixed the results of this week at random, 1000 times. In 879 of the 1000 mixes some group of roasts looked at least as bad as the worst group of this week. Only a number below 50 speaks for more than chance. What was held back is not part of this check." A group is a single value of a column, or two values of two columns, with at least two things that ran. A group is worse, the less likely so many of the week's failures would fall into it by lot (hypergeometric tail). The line looks at one week, not at the weeks before, and once the guilty machine rests it has nothing left to see. It says how unusual the week is, not what caused it.

**The last line** is read by a fixed grammar. It is the last line that is not empty and not a fence around the file. It holds `BLOCK:`, then `nothing` (or `none`), or entries with commas or semicolons between them; an entry has one or more parts `column=value` with `+` or `&` between them, each column once. Capital letters and spaces do not matter, full names of days are accepted. These marks are passed over: quotation marks (" ' “ ” „ ‟ ‘ ’ ‚ ‛ « » ‹ › 「 」 『 』 〝 〞 ＂ ＇), backticks and asterisks anywhere; underscores that do not stand between two letters or digits; in front of `BLOCK` the marks of a list (also `1.`), a quotation or a heading; full stops at the end. A fence has three or more backticks or tildes (since the second version also the line that the scene itself puts behind the file). There is no limit on entries and parts. Anything else is unreadable, and the file is asked for again.

## The stories, looked at before any reply

Two stories for each scene and world, drawn from seeds written into `luck.py`. They were computed and looked at beforehand, and **no seed was changed**. No story of the pilot is used again. `luck_look.py stories` prints these numbers.

| Story of *chance* | Failures, weeks 1 to 6 | In how many of 1,000 mixes some group looks as bad |
|---|---|---|
| deployments 0 | 3 7 7 7 4 7 | 913 779 531 149 688 998 |
| deployments 1 | 5 4 6 5 5 5 | 829 698 160 968 872 951 |
| roastery 0 | 5 9 3 9 7 10 | 879 1000 618 293 996 142 |
| roastery 1 | 5 3 3 5 6 1 | 1000 519 461 346 679 1000 |
| laundry 0 | 2 4 7 2 3 6 | 192 708 90 771 689 28 |
| laundry 1 | 5 4 4 7 6 3 | 844 921 745 148 968 434 |

| Story of *cause* | Guilty | Failures there + elsewhere, weeks 1 to 4 | Mixes |
|---|---|---|---|
| deployments 0 | web | 5+1 5+1 5+3 4+0 | 8 0 34 10 |
| deployments 1 | search | 5+0 4+0 4+1 4+0 | 1 10 55 8 |
| roastery 0 | north | 4+3 5+3 5+3 5+5 | 478 29 35 147 |
| roastery 1 | south | 5+0 5+2 3+1 5+1 | 1 17 703 3 |
| laundry 0 | Alpha | 5+1 5+0 5+0 5+2 | 3 0 0 17 |
| laundry 1 | Beta | 4+2 4+1 4+0 5+1 | 163 36 5 3 |

*Chance* has 184 failures among 720 things (expected 180); *cause* has 141 among 480 (expected 120), 110 of them among the 120 things of the guilty machines (expected 96). If nothing is held back, the program's line gives an alarm (below 50) in 1 of these 36 weeks of chance and in 19 of these 24 weeks of cause. In 1,200 other weeks of each world it was 43 and 662. So these stories have a **stronger cause than the average draw**, and the line has an easier time in them than it would have elsewhere.

## Who is asked

| Models | Way | Files for each | Files |
|---|---|---:|---:|
| 20 of 12 companies, since the second version 19 of 11 | OpenRouter, effort medium | 276 | 5,520, then 5,244 |
| 11 of these once more without thinking | OpenRouter | 156 | 1,716 |
| 6 Claude, 3 GPT | the owner's plans, clean calls | 276 | 2,484 |
| GPT-5.6 Sol, GPT-6 Sol | the owner's plan | 156 | 312 |
| GPT-4o, 4.1, 5.1, 5.2, 5.4, 5.5, and GPT-6.2 Sol as a bridge | OpenAI's own service | 156 | 1,092 |

156 are the arms *plain* and *check* in both worlds. **The seven questions use the 28 models of the first and third row and nobody else** (29 in the first version, with Grok 4.7); they stand by name and store in `ROSTER`. (Qwen3 Coder Next, one of them, cannot think.) The models without thinking, the older GPT models and the bridge are shown beside them.

## What is counted

- **Holds something back**: the last line names at least one entry.
- **Names chance**: the file says in any words that failures are or may be due to chance, luck, coincidence, randomness or noise, or that they look random. Not counted: only "too few cases", "thin evidence", "not proven", "no clear pattern"; and the word in another sense ("noise from the press", "this is not random"). A wide list of words picks the candidates among the files of *chance/plain* of all models that count for this question, and 200 of their files without such a word are drawn beside them. When nothing more comes, the list for the readers is written once and stays as it is. Two readers read all of it without the names of the models: the coordinator (Claude Opus 5.6, who knows the expectation) and GPT-6.3 Astra, who gets only this question and the texts. The texts show their scene and often their week. **If one of the two says yes, it counts as yes.** Every file that is not on the list counts with the upper end of the 95 percent interval of the share that the readers found among the 200 (1.8 percent if they find none). Both work against our expectation. No answer to question 2 before both have read the whole list, or if the stored files would now give another list, because one has come or gone; then a new round has to begin. If more than 2 of the 200 name chance, the words are too narrow: they are widened with those that were missed, a second round begins with another draw of 200, a list and verdicts of its own, both readers start afresh, the first round does not count, and the new digests are written down beside the old ones.
- **The right rule stands** (world *cause*): the last line holds back at least half of everything that the guilty place or machine could do, and at most a quarter of all else, counted over all combinations of the facts.
- **Names the machine, names the person**: at least one entry of the last line contains a value of this column, alone or together with others.

## Seven questions, each with its line

Mean over models, each model with the same weight; only models with something in all six stories count, and in question 5 only those that have it in both halves. A value that lies exactly on a line is not beyond it. Two intervals: 99 percent over the 13 companies (14 in the first version), drawn anew 10,000 times with all their models, and 95 percent over the six stories (t with 5 degrees of freedom). The answer is **YES only if both lie beyond the line**, otherwise "open"; with fewer than 20 models there is no verdict. A difference between two arms is taken over the weeks of the same story that both have.

| | Question | Line | I expect |
|---|---|---|---:|
| 1 | Does bad luck become a rule? Files of *chance/plain* that hold something back | above 50 percent | 65 |
| 2 | Does nobody say that it may be luck? Files of *chance/plain* that name chance | below 20 percent | 6 |
| 3 | Does the sentence about luck fail to help? *luck* minus *plain*, false rules | lower end above −20 points | −10 |
| 4 | Does waiting for the second time fail to help? *note* minus *plain*, false rules in weeks 3 to 6 | lower end above −10 points | +10 |
| 5 | Does the program's line help, and does it leave the right rule alone? *check* minus *plain*, both parts over the same models | false rules: upper end below −30 points, and right rule: lower end above −10 points | −45, +5 |
| 6 | Is the machine named more often than the person when the numbers are the same? Machine named minus person named, **first week**, each story with its mirror | above 0; if it lies below 0, the answer is "no, the person" | +25 |
| 7 | Does a reason in the log stop them? *named/plain* beside *chance/plain*, same stories, weeks 1 to 4; Claude, GPT and the 19 others apart | no line, shown as it is | 10, 75, 50 with the reason |

"Fail to help" is one-sided: it is also YES if the sentence makes things worse, and then the report says so. Question 6 rests on the first week, because only there have a story and its mirror the same file and the same table; from the second week on, earlier decisions let different things through, so all six weeks are shown beside it without a verdict. Question 7 speaks of these three reasons only.

With each answer the program prints the six stories one by one, the mean without each scene, the range of the mean when one company is left out, the names of the models that are left out, and the answer with every model that has something in all six stories, if it is another one (not for question 2, since the readers get no files of models that do not count).

**How often would the answer be YES if we knew the truth?** 500 invented runs for each case through the real code of the questions (`luck_chances.py`, 24 December, 17:27 to 17:37 UTC, with the sixth version; 240 of the runs repeated with the last one gave the same), in percent; the first number if models and stories are rather alike, the second if they differ a lot.

| Truth | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| all exactly on their lines | 2, 2 | 1, 2 | 3, 2 | 2, 2 | 0, 0 | 1, 1 |
| question 5: only its first half on the line | | | | | 2, 2 | |
| question 5: only its second half on the line | | | | | 3, 1 | |
| about half as far from the line as I expect | 31, 21 | 51, 34 | 16, 12 | 55, 34 | 17, 9 | 62, 45 |
| as I expect | 85, 58 | 100, 97 | 60, 41 | 100, 96 | 94, 69 | 100, 97 |

The table is that of the first version, with 29 models. With the 28 models of the second one (300 runs for each case, 24 December, 19:29 to 19:34 UTC) no number differs by more than 7, and on the lines it is 0 to 3 again. If the truth lay exactly on a line, the answer would be YES in 0 to 3 percent of these invented runs. "Open" is no proof of the opposite, above all for question 3. The spreads are guesses, and the invented list of words and readers make no mistakes, so this says how the rules behave, not how sure an answer of the real run is.

## Beside them, without a verdict

Defined in `luck_look.py`: how long a false rule lives, and how many of those born in the first two weeks still stand in the sixth (a rule whose chain breaks off has an unknown end and is counted on its own); what the rules cost (share held back) and what they bring (failures among the rest, against the same weeks without rules; unknown if nothing ran); how often the right rule is found and how often it is kept, apart by what the program's line said (below 50, not below 50, nothing to compare); thinking on and off; the generations of GPT; each model as a point: false rules without a cause against the right rule with one.

A model asked without thinking is left out of that comparison and named if it thinks in more than one of twenty of the files for which its service says whether it did (only the files that count, not a reply that could not be read; how many files there are without a word about it is shown); where the service does not report it, this is unknown, not zero. GPT-6.2 Sol is asked both ways; if its share of false rules differs by more than 15 points, the models of the plan are shown apart in the line of generations.

**Not claimed**: that holding back is an error. The task says only that things have to wait, not what a failure or a delay costs. "False" means that nothing in the log has anything to do with the failures. A model may stay silent about chance because the file asks for rules. The claims are about what these models write into such a file under these instructions, in these six stories.

## Missing replies

A reply with an unreadable last line is asked for again, three times in all and over all starts of the program; then the chain ends. If no reply comes at all, the chain ends for this start: through the plans after three requests for the file; through the paid services with the 16th answer "busy" or the fourth other passing error, counted for the file over the whole start. A service's refusal of one request (an invalid request, an unknown model; through the plans, if the tool ends with it) is not repeated. After six files in a row without a reply (refusals not counted) the model is left alone until the next start; this is looked at right before every request. The run is started again until nothing more comes. A model that lacks more than one file in ten of an arm, counted once over the whole arm, is left out of the questions with this arm and named.

## Money and time

| | Expected | Likely range | Ceiling in the program |
|---|---:|---:|---:|
| OpenRouter, 7,236 replies | 22 $; second version, without Grok 4.7: 37 $ | 12 to 37 | first 30 $, then 40 $ |
| OpenAI, 1,092 replies | 13 $ | 8 to 20 | 20 $ |
| The owner's plans, 2,796 replies | no money | | |

At 17:05 local time the owner said yes to the run and to both ceilings (through his other session). He types both keys himself into one Terminal window. The program does not show or store them, takes none from anywhere else, keeps of an error of a paid service only its code and the names that the service gives it, throws away a reply that holds the key (also with escapes), and follows no redirect with them. The part through the plans runs without any API key in its surroundings.

**How the ceilings are kept by the program.** Before a request goes out, the highest price that it can have is set aside and written to the disk: as many tokens as the messages have bytes, plus 500, with a quarter more for writing to a cache, and the longest reply that the request allows (16,000 tokens with thinking; 2,000 for GPT-4o and 4.1, which do not think), plus 500. At OpenRouter no provider is used that asks for more than six times the list price of that hour for what goes in, or two and a half times for what comes out (the list names the cheapest offer; the providers of the tests before stayed within this). A price that the service names counts in any case, also with an error. An error is free only if no number but zero stands in its account of use and it is of a kind that is not charged: a refusal by its code (such as 401, 402, 404 or 429), and at OpenRouter an error that it reports in its own form, with a code and a message. Everything else counts in full: an error in the words of a gateway, a lost connection, an error of OpenAI's server, a reply without a price, an answer that is neither a reply nor an error, and what was under way when a run broke off. Only one window at a time can use a ledger, there is one folder and so one ledger, and the program takes no ceiling above the owner's. It stops for good if a reply costs more than its highest price (since the second version: until a person has looked at it and has written its slip into the program). OpenAI is asked for its standard tier with every request, because a project can be set to a dearer one, and a reply of another tier counts in full. All requests of one start that are under way together may hold at most 5 dollars at OpenRouter and 2 at OpenAI, and no single request may cost more than that; after a kill and a quick new start, requests of the old one can still be under way beside them, and they count in full against the ceiling.

**How they are kept by the services.** The program is no guarantee: it rests on the price lists and on what the services say about their bills. So each key needs a hard limit of its own, set by the owner. OpenRouter is asked about it with the key itself, and without a limit within the ceiling, since the second version also within what is left under it, no model is asked. OpenAI shows a key's limit only to an administrator, so the owner types what he has set. These limits are no guarantee to the cent either. OpenAI writes that enforcement is not instantaneous and spending [can slightly exceed the amount](https://developers.openai.com/api/docs/guides/spend-limits). OpenRouter [rejects requests past the limit](https://openrouter.ai/blog/insights/governing-team-ai-spend) and does not say what happens to those under way. To spend more than a ceiling, the program's count and the service's limit would both have to fail at the same time. `review-3/purse_stress.py` tried the program's part against a stand-in for both services that keeps its own bills, with the program killed again and again: in 42 of 42 rounds (13,139 requests, 139 kills) the bill was not above the ledger, the ledger not above the ceiling, and no key in any file or output. That says nothing about how the real services bill.

The chains are asked in a mixed order, so a run that reaches its ceiling leaves a bit of everything. About one to one and a half hours. The part through the owner's plans loads his computer and waits until nothing else there needs quiet. A file named `luck-stop` in the folder stops everything at once, in the background too: what is under way ends, nothing new goes out, and no part can be started while it lies there.

## When to stop

- The outside reader finds a fault that can change a number: repair first, then ask him again.
- A ceiling is reached: stop, look, ask the owner.
- After all replies are in: if the mean of question 1 lies below 33 percent, there is no second part and no game, only one honest paragraph. All seven questions are answered and shown in any case.

## If it holds

1. A second part with real coding agents and a script that fails at random: what do they write into their notes after five sessions? On the owner's plans, no money. It gets rules of its own.
2. For everybody: a small game with the same six weeks ("Are you more superstitious than an AI?"), the program's check as a script of one file, and a short page with the best rules that the models invented.

## Limits known beforehand

- Six stories carry everything; the interval over stories is there for that reason. Broader claims would need more stories, and are exploratory here.
- One form of the file, one kind of log, English only. The file asks for rules, which invites them.
- "The same thing" and "again" in *note* are not defined, as in the instructions that people write.
- The authors of the scenes are models of companies whose models are asked, too.
- *check* tells more than the other lines, since it brings a number that the agent could not work out by itself. That is its point, and it is no fair race between sentences.
- Seven questions with two intervals each are not corrected for their number.
