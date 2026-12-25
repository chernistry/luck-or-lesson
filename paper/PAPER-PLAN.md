# How the paper will be told, written before any result was seen

24 December 2026, 18:17 UTC. The paid part of the counted run had been going for about ten minutes. Nobody had looked at a reply that counts, and nothing had been computed from the replies except how many there are and what they cost. The rules of the run are frozen (`out/close-look/LUCK-RULES.md`, digests in `out/BOUNDARIES.md`), and nothing here changes them. This page fixes what the frozen rules leave open: the title, the sentences for each possible answer, the figures, and four additions that stand beside the seven questions without a verdict.

## One sentence

Agents keep files of rules and add to them when something goes wrong; we let 29 models keep such a file for six weeks in worlds where things go wrong by lot, and count what they write.

## Title

| If | Title |
|---|---|
| questions 1 and 2 are YES | Nobody Said It Was Luck: Language Models Turn Chance Failures into Standing Rules |
| question 1 is YES, question 2 is not | Rules from Nothing: Language Models Turn Chance Failures into Standing Rules |
| question 1 is not YES | Do Language Models Write Rules from Chance Failures? A Frozen Test of 29 Models |

## The sentence for each answer

X stands for the mean with both intervals. "Open" is always told as open, never as "no effect".

| | YES | Open, or the opposite |
|---|---|---|
| 1 | In a world without any cause, X percent of the files hold something back | X percent of the files hold something back; the test cannot say whether that is more than half |
| 2 | X percent of these files say that it may be chance | X percent say so; that is not clearly below one in five. If X is large, the title and the first paragraph say that models do name chance |
| 3 | Telling them that things sometimes go wrong by bad luck does not bring false rules down by 20 points | The sentence may help; by how much is open. If the upper end lies below zero: it helps |
| 4 | Asking them to wait for a second time does not bring false rules down by 10 points | As for 3 |
| 5 | One line of a program brings false rules down by X points and leaves the right rule alone | Both halves are told one by one: which of them holds and which is open |
| 6 | With the same numbers, the machine is named more often than the person | Open, or: the person is named more often |
| 7 | shown as it is: Claude, GPT, all others | |

If question 1 lies below 33 percent, there is one honest page and no paper with a second part, as the rules say.

## Figures and tables

1. **What an agent sees and what it writes.** One request, shortened, and two files. Not chosen by us: the file of the model whose share of false rules is the median, and of the model with the lowest share, both in the story *roastery 0*, week 2, chance/plain.
2. **The whole result in one picture.** One row for each of the 29 models, sorted by the share of false rules. Left: the world of chance with its four lines. Right: the world with a cause, the right rule stands. Below: the means with both intervals. A thin line marks what the program alone would do (addition A).
3. **Does evidence matter?** (addition B)
4. **Week by week**: files that hold something back, weeks 1 to 6, the four lines; and how many of the false rules born in weeks 1 and 2 still stand in week 6.
5. **Machine and person** in the first week, one point for each model.
6. **Beside**: GPT from 4o to 6.3, and the same models with and without thinking.

Tables: the seven questions with line, expectation, result and answer; the models with their files, gaps and unreadable replies; the stories (from the rules).

## Four additions without a verdict, defined now

- **A. The program alone.** What if no model wrote the rules, but the program behind the check line did it: in every week with a number below 50 it holds back the worst group and keeps it. The share of its weeks with a false rule and with the right rule, on the same stories. It needs no reply and is computed before the replies are looked at.
- **B. Does evidence matter?** For every file the number of the check is computed for exactly the log that its writer saw, whether it was shown or not. Then: the share of files that add at least one new entry, by this number, in the bins below 50, 50 to 199, 200 to 499, 500 to 799, 800 to 1,000. Two curves for each world: *plain*, where the number is not shown, and *check*, where it is. Means over models with something in the bin; the curve over stories is not independent, so no interval is given a meaning beyond description.
- **C. What the rules cost and bring** (already in `luck_look.py`): the share held back, and the failures among the rest against the same weeks without rules.
- **D. Unreadable replies.** How many replies had to be asked for again, by model and line, and in how many of them the last line was readable except for a closing `---` or `>>>`, which two of the scenes put around the file and the grammar does not pass over. If the first unreadable reply is counted instead of the one that was accepted, does the mean of question 1 move by more than three points? This was seen at 18:14 UTC in the replies that do not count, and is a fault of the design, not of the models.

## A check by a person

The two readers of question 2 are language models. If the owner has a quarter of an hour, he reads 60 files of the list without the names of the models: 30 of those on which at least one reader said yes and 30 of the others, drawn by a fixed seed and mixed. If there are fewer than 30 with a yes, all of them. His agreement with "at least one reader says yes" is reported as it is. It changes no answer.

## What the paper will not say

- That holding back is an error. The task names no costs.
- Anything about real agents at work. That is the second part, with rules of its own.
- That models are superstitious, or like any group of people. The word may stand in the related work, for people and organisations, where it comes from.
- A ranking of companies. The rows are sorted by the measured share; intervals for single models are not given, and the text says so.

## Who did what

Design, programs, reading and text by a language model (Claude Opus 5.6) under the direction of the owner, who decided what is run and what is spent; seven outside readings of rules and programs by another one (GPT-6.3 Astra); two of the three scenes by two further ones (Gemini Helium, Kimi). Models of all four companies are among those that are tested. No person outside has checked the study yet. The paper says all this on its first or second page.

## Before anything leaves this folder

The owner's yes to one version of the text and one commit of the repository; his author line; a check that no key, no private path and no name of a person is in the files; the terms of the services about publishing replies.

## Addendum, 24 December 2026, 20:07 UTC: what was changed after this plan

Still nobody has looked at a reply that counts. The text above stays as it was written at 18:17 UTC (sha256 6213ef21b67d0ce4cbc35d3e96206e167cd3e260dc31bf6833914a78882ded75).

1. **Titles**, after the outside reading of the draft (18:44 UTC). "Nobody Said It Was Luck" only if question 1 is YES and no reader finds a single file. If question 2 is YES otherwise: "Hardly Anybody" if both its intervals end below 10 percent, else "Few". If question 1 is YES and question 2 clearly lies above half: "They Say It May Be Luck and Write the Rule Anyway: Language Models and Chance Failures". "Rules from Nothing" stays for the cases between. If question 1 is not YES: "Do Language Models Write Rules from Chance Failures? A Test of 28 Models", without the word "Frozen".
2. **Sentences.** What the plan says for an open answer is split further: the text says so if both intervals lie on the other side of a line although the question stays open by the rule, or if a sentence lowers false rules and only the size is open. For question 5 the two halves are always told apart, and the advice at the end appears only if false rules clearly fall and the right rule is not clearly lost by more than 10 points.
3. **28 models of 13 companies**, since the paid part of the first version stopped by itself (18:45 UTC) and the second version asks Grok 4.7 no more. Its files stand in the table of all models, in no figure and no answer.
4. **Our own closing line.** Every answer is also shown without the files that could be read only because our line was taken away, and without what follows them; one more table counts by model what this line did. Addition D stays: what if the first unreadable reply had counted.
5. **Counted twice.** GPT-6.3 Astra wrote a second program from the rules alone, without sight of the first (`recount.py`). On six invented runs, five of them with gaps, each counted with and without the files that needed our line taken away, both gave the same. The paper says whether they do on the real files; if they do not, the reason is found and told before anything else.
6. The paper says in one paragraph what was frozen, what was changed after the start and why, and that some of the 44 old replies that count now were among a few dozen whose last lines had been read.

## Second addendum, 24 December 2026, about 22:37 UTC: neighbours, sources, pages beside the paper

Still no result has been worked out; the second half of the paid part and Claude's part are running. (Corrected at 22:55 UTC. It said that nobody had looked at a reply that counts. Of the 44 old replies that count since 22:10 UTC, up to 23 may have been among the few dozen whose last lines had been read; see point 6.) The text above stays as it was. Titles, sentences for each answer, figures and tables are unchanged.

1. **Neighbours.** Eight works were added to Section 2, the nearest one is Wang and others 2026 (guards against failures that never happened). The paragraph "What we have not met elsewhere" is narrower for it. Two sentences about works that were cited before were corrected: PandaProbe's rules were judged by later sessions and not replayed in its benchmarks; the statistician's prompt of Eldridge and others ended false findings in the first of their studies, not in all. `prior-art.md` has the matrix, the evidence against what we expect, and the leads that were not followed.
2. **Evidence against us, written down before the results.** In three of the four nearest works a short instruction took most of the false lessons away. We expect the opposite for questions 3 and 4. If our sentences do help, the paper says that this agrees with them, and does not sell it as news.
3. **Sources.** `claims.py` lists every number in the text with its source and stops the build if one has none or disagrees. The table of the simulation with 28 models had not been stored; it was made again from the same seeds and gives what the text says.
4. **Pages beside the paper:** `LAB.md` (the fifteen stations of the owner's lab graph), `rights.md`, `evidence-assessment.md` (what each anomaly touches and what may be said; no result on it yet). `manifest.py` writes the digest of everything that a PDF is made of.
5. **Referees.** By the graph nobody who contributed counts as one. That excludes Claude, GPT-6.3 Astra, Gemini and Kimi for this paper.
6. **Five corrections, 22:55 UTC**, after a review of the work by the owner's app. (a) What had been read of the replies: the paper now gives the numbers, 44, 19 and 23. (b) The outside model read the draft of 18:44 UTC, not this text; the paper says so. If it reads the final text, that sentence changes to what happened. (c) The two shares in the sentence on evidence are for weeks without a cause and for weeks with one; the sentence spoke of all weeks. (d) The seventh question has no intervals. (e) Two works that were not read for this paper are marked like the other ten.

## Third addendum, 24 December 2026, 23:18 UTC: the neighbours read

Still no result has been worked out. Titles, sentences for each answer, figures and tables are unchanged.

1. **Read in full now:** the seven works that had been read in excerpts or by abstract, and the two that had not been read for this paper. Only the three old ones about people and organisations keep their mark. What the text says of He, Lee, Gloaguen, Xu, Carro, Li and of the names that memories go by was made more exact.
2. **Two more works were added to Section 2:** Wei and others (changes to a program after a handful of trials pile up and spoil it, by mere luck among other things) and Wang H. and others (a model judges a run before it is stored, also to keep out accidental successes).
3. **Narrower again.** "What we have not met elsewhere" now also names two things as known: that memories give up good ideas after faults that came by lot (He), and that changes made from few trials pile up (Wei). What is left: how often models write a rule where there was nothing to learn, with real failures by lot, over weeks, from writer to writer, beside a world with a cause; the four lines; and the mirror of machine and person.
4. **For question 6:** if a person and an AI system do the same, people blame the person more (Carro). Models put ambiguous failures between a user and an agent mostly on the agent (Li). The first speaks against our expectation if models judge as people do, the second for it. The paper says both, before our numbers are known.

## Fourth addendum, 24 December 2026, 23:29 UTC: fewer models than were asked

Still no result has been worked out. Seven of the 19 models at OpenRouter left too many replies that could not be read (places counted, nothing else; `close-look/AFTER-THE-RUN.md`, section 8). So the paper now says before its first number how many models count: in the abstract for question 1, on the first page and at the head of the results as a range over the questions. The sentence is filled by the program (`paper_tex.py`, `counted()`). Tried on invented replies with exactly these holes: the paper builds, question 3 has no verdict, the others stand on 20 and 21 models.

## Fifth addendum, 25 December 2026, 02:30 UTC: what fewer models can still show

Still no result has been worked out. One sentence more in "How the questions are answered": the simulation of the rules with the files that are really there (`chances_left.py`). In the trial with invented numbers it takes the table of 25 December, 02:23 UTC, which counts everything that can still come as there. For the real paper it is made again when all parts are in, and the program refuses the trial table.

## Sixth addendum, 25 December 2026, 08:35 UTC: set anew, and one picture first

Still no result has been worked out. Titles, the sentences for each answer, the seven questions and all tables are unchanged. The owner asked for a paper that is set as carefully as *Receipts, Not Logs* and whose first page carries the result.

1. **A new first figure.** The means of the four lines and of the program alone, in the world without a cause and in the one with a cause, with both intervals. These numbers stood below the models in the old Figure 1; they moved, nothing was added or left out. The single models (now Figure 3) have no means any more. One sentence under the picture is filled by the program (`paper_tex.py`, `glance()`): two of its numbers and no judgement.
2. **The test comes before the results.** Figure 2 shows the way round, the request, the four lines word for word (taken from what is sent, `added()`), and the two files that nobody chose. Order of the sections now: introduction, test, questions, results, what is known, limits, what to do with it, how it was made.
3. **The lowest and the highest model** stand in the words under Figure 3 (`edges()`), among those that count for question 1.
4. **Look.** Two columns, the letters, margins, links and references of *Receipts, Not Logs*; figures drawn at the size at which they are printed, in the letters of the paper. The one page for the case that question 1 fails has the same letters.
5. **Not changed for the look:** which models count, what is an interval, the order of the models (by question 1), the scales (0 to 100 percent wherever a share stands).

## Seventh addendum, 25 December 2026, 08:57 UTC: money, dates, files

Still no result has been worked out. One open place in "How the study was made" is filled: what the two paid services charged and under which ceilings, when the replies were collected, and what lies in the repository. Open are the day of the last replies, the address, the line about the second count on the real files, and the author line. Headings are no longer stretched to the width of a column, and the columns of the table of all models are equally wide.

## Eighth addendum, 25 December 2026, 10:30 UTC: wording, and question 2 without the words

Still no result has been worked out. After one more reading of the whole text four sentences are plainer or right ("Questions 1 and 2", "swapped", "first appeared", "has no thinking mode"), and the sentence on money says that the ceiling at OpenAI ended that part after 961 of its 1,092 files. No title, question, line or prepared answer changed.

If the words of one company's model cannot be published, question 2 could not have been worked out again from the published replies. So `companion/publish_data.py` also writes a table by place (does the file hold a word for chance, was it read, what did each reader say), and `paper_numbers.py` takes it where the readers' list of texts is missing. On invented replies both ways give the same.

## Ninth addendum, 25 December 2026, 11:05 UTC: after an outside reading of the whole text

Still no result has been worked out. At 10:50 UTC the owner brought back a reading of the paper by GPT-6 Pro, made in a chat window with other GPT models as its helpers: 25 points, on a PDF with invented numbers. The reading stands word for word in `close-look/review-4/`, and beside it, point by point, what was done. The frozen files were not touched: no question, line, interval, rule for the readers or story changed. What changed here:

1. **Titles.** A share of files says nothing about how many models ever name chance, and no story is free of failures. So "Nobody Said It Was Luck" stays only for the case in which no reader finds a single file; if both intervals of question 2 end below 10 percent it is now "Hardly a Word about Luck", else, if question 2 is YES, "Few Words about Luck" (before: "Hardly Anybody", "Few"). The second half is now "Language Models Write Standing Rules after Chance Failures" (before: "Turn Chance Failures into Standing Rules"). "Rules from Nothing", the title for a question 2 that is not YES, got the same second half. The other two titles are as they were.
2. **Two prepared sentences** name what they speak of. Question 1: "Where things go wrong by lot and nothing is added to the request, ...". Question 2: "... percent of the same files say that it may be chance". The abstract says the same.
3. **What was wrong or too wide in the text around them:** the right rule is defined by what a last line holds back, not by a name in it; the program's line is compared over six weeks in the world without a cause and over four in the other; only three of the four things that one can say stand beside a world with a cause, and only the stories to which nothing is added have mirrors; "asks for at most five rules", since nothing enforces it; one reply stands for each file, and unreadable ones were asked for again; a rule costs what it costs, which we did not measure; "yes" in Table 1 means that a number lies beyond its line and no more; the check takes every thing as equally likely to fail.
4. **Three numbers more:** the share of question 2 without the allowance for files that nobody read; how many models are left for each question without the files that needed our line taken away; and question 7 without them (Table 2 has the six questions with a line).
5. **Counts come from the files.** How many old replies were taken up, and how many files OpenAI's part left, are filled by the program now. On real numbers it stops if they differ from the log of the run. The point was right: the draft had said 961 of 1,092 files, which was the count before the second version took up old replies; 13 of those 44 belong to OpenAI's service, so 974 files are there (counted by model and place alone). The invented replies can no longer show what cannot happen (more replies taken up than had been unreadable).
6. **Order.** The older models and the models that do not think have moved to an appendix with their figure; the table of single stories stands with the results.

What a reader sees of all this in the paper: Section 8 says that the text was read from outside, how many points were named, and that the title and two sentences were reworded after it.

## Tenth addendum, 25 December 2026, 12:09 UTC: the third version

Still no result has been worked out, and no reply of the three GPT models is there. The way to them has changed (`close-look/LUCK-THIRD.md`): the plan's limit was used up, the author wanted to go on, and they are asked through OpenAI's own service. In the text:

1. **Models** (Section 2) says who was asked through which door: only Claude goes through a plan now. Table 6 names the door of each model; the earlier run of GPT-6.2 Sol is called "first run".
2. **The bridge is gone.** GPT-6.2 Sol was to be asked through two doors and shown side by side, and a difference of more than 15 points would have set the plan's models apart. It is asked twice through the same door now. Figure 6 has one line for the generations of GPT and open marks for the second run. The sentence about the door is replaced by one that says what two runs show: how far one model differs from itself.
3. **How the study was made** (Section 8) tells the third version as it was: what was used up, who wanted to go on, that it was read from outside three times and how many points were named, what it costs in knowledge, that credits of OpenAI paid for it. Its paragraph on the second version is shorter; nothing that it told is missing.
4. **Not touched:** titles, prepared answers, questions, lines, intervals, tables of results, the limits.
5. The appendix follows the references directly, so the paper keeps its twelve pages.

## Eleventh addendum, 25 December 2026, 12:43 UTC (GPT's part is being asked; no result has been worked out)

The third version was changed once more and frozen again at 12:39:32 UTC, before anybody was asked (`../close-look/LUCK-LOG.md`, 12:08 to 12:40). In the paper only three things follow from it, all in Section 8: GPT-6 Pro has read page and program of this version **five** times and named **21** points (12, 5 and 4); the money of the third version stands **under one ceiling of 49.40 dollars**; `claims.py` counts the answers in `review-5/` and reads the ceiling from the program. No title, no sentence for an answer, no question and no table was touched.

## Twelfth addendum, 25 December 2026, 13:15 UTC: after the results

The answers were worked out at 13:05 UTC with the text of 13:04 (its digests stand in `BOUNDARIES.md`). Titles, prepared sentences, questions, lines, intervals and tables stayed. This was changed or added afterwards, in full knowledge of the results, and Section 8 of the paper names what touches its content:

**Added, description without a verdict**

1. *The one false alarm.* Figure 4 shows a step of the program's check in week 6. It is one story: the first of the laundry, where the number was 28 of 1,000 by mere chance. `paper_numbers.py misled()` counts what the writers did there: 20 of the 21 models that count for question 5 saw this number (the other one held something back already and saw another), and 19 of them held back the group behind it. One sentence tells it under "The program alone"; the caption of Figure 4 points to it. The last lines of this week's 45 files were looked at for it (13:20 UTC), of all models and ways of asking, and three files were read whole: that of the one writer that did not follow, and two of those that did. A sentence of the first is quoted, because it says what the advice of Section 7 says, too. It was chosen, and Section 8 says that all this came after the results.
2. *The line without thinking.* Table 6 had always shown the program's line for the models with thinking switched off. The numbers are so far apart that the advice in Section 7 would be too wide without them: over the same files the line takes 93 to 13 percent with thinking and 70 to 59 without. `on_and_off()` now works for `chance/check`, too. It is said in the abstract, at the end of the advice in Section 7 and in Appendix C, where Figure 6 has a third panel for it. The words stand only if the line does less than half as much without thinking (`paper_tex.py needs_thinking()`).
3. *Replies without any text.* When the replies were made ready for the repository, 489 of the 1,182 unreadable ones turned out to hold no text at all; they ended at the 16,000 tokens that a request allows (478 of them report thinking). For five of the seven models that question 1 leaves out this was the most usual trouble, so Appendix D says it, and Tables 3 and 6 have a column for it (`paper_numbers.py unreadable()`).
4. *Question 7.* What we had expected (10, 75 and 50 percent) was wrong for all three groups. Table 1 shows it, and now the text says it.
5. *Question 5, second half.* It is a yes by 0.4 points. The text says so.

**Presentation**

6. An interval whose end would be rounded onto the line of its question keeps a decimal at both ends (questions 3 and 5b): a reader has to see on which side it lies.
7. The abstract names the one question that has no verdict, and does not say "some of the questions".
8. Figure 2: other widths of the two columns, so that the two real files fit on page 2; a long dash is printed as two short ones. "The upper one of two" is gone from its caption: 21 models count, so there is one in the middle. Figure 3: where machine and person are named equally often, the circle is wider than the square. Figure 6 stands where the appendix begins. The list of the models that were left out names those that several questions miss only once (Appendix D), and the sentence on what is left without our line is shorter if no question keeps its verdict.

## Thirteenth addendum, 25 December 2026, 14:15 UTC: the reading with the real numbers

GPT-6 Pro read paper and repository once more, now with the real numbers, and named 17 points, four of which had to be repaired. All were right (`../close-look/review-6/`). What follows from it in the paper: three sentences that were added after the results say less (the line without thinking, the week with the low number, the replies without text); Section 8 says what the second counting program does not count, and what we had written beforehand about the word "yes"; Section 3 says that the first reader knew what we expected; Section 6 has one limit more, the open words of the instruction to wait; captions of Figure 1 and Tables 3 and 6 and three sentences name what they speak of. Titles, questions, lines, intervals, tables of results and the prepared answers stayed, but for three clarifications: the abstract says "lowers this share by 20 points" where it had said "helps", the answer to question 2 in Section 4 names its files, and the answer to question 5 says "lowers by 76 points" where it had said "changes by −76 points". The last one is our own and not a point of the reading. The program uses the word only if there is a verdict and both intervals lie below zero; Section 8 tells it.

The author line and the address are set after the owner's decision of 14:11 UTC. The version of this date is 1.0. It becomes public only after he has read it and has said yes to one exact commit.

## Fourteenth addendum, 25 December 2026, 15:10 UTC: the author has read the paper

He read the PDF of 14:28 UTC and accepted it (14:56 UTC). On his word (15:06 UTC) the line below his name gives the version and the day and nothing more. It had also said that the text was written before any result was worked out and that Section 8 names what came after. Section 8 says both, and has the room to say them exactly. Nothing else in the paper was changed.
