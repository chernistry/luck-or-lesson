# Prior art for "Nobody said it was luck"

25 December 2026. Station `study-design:research-prior-art` of the lab graph. It covers the 28 references of `refs.bib`. No result of the counted run had been worked out when this was written; what had been read of its replies stands in `../BOUNDARIES.md`.

**What counts as read.** *Full*: methods and results were in front of the coordinator, as the text itself or as a fetch tool's account of the full text. *Excerpts*: the passages that answer a question, taken from the full text by an index. *Abstract*: nothing more. The paper marks everything below *full* with "not read in full" where it cites it. "Full but for the appendices" counts as full. Every number that the paper takes from somebody else was looked up again or first read on 25 December, except the count of models in Mai and others; the place stands in `claim-ledger.csv`.

**How it was searched.** 24 December: the web and two literature indexes, by public terms. 25 December: an index of machine learning papers (Lacuna), among others for "require repeated evidence before a lesson is stored in agent memory", "blames human operator or automated system for the same failure", "stores rule after flaky test or transient tool failure and avoids the tool afterwards", "superstitious learning, random outcomes, spurious rules". One coordinator, one evening each, no second searcher. Later on 25 December (local time) nine works were read that had been known from excerpts, an abstract or by name, and two of the leads.

## The matrix

Q1 to Q7 are our questions. "For" and "against" say on which side of our written expectation a result lies.

| Work | Read | What it shows | Touches | For or against |
|---|---|---|---|---|
| **Chance and lessons** | | | | |
| [Nakayashiki 2026](https://arxiv.org/abs/2610.33029) | full | 11 endpoints write a lesson after one scripted run with one of two tools. After a chance failure of the better one the worse one is named in 11.6 percent of the next runs, 0.4 with an irrelevant note; 7.5 and 3.1 with two remedies | Q1, Q3 | for Q1; **against Q3**: a sentence helps |
| [Wang and others 2026](https://arxiv.org/abs/2607.13083) | full | Models choose guards for a game agent from logs without any failure. 15 of 60 runs add one if the log holds a harmless pattern (11 of the 15 by one model), 0 of 60 without the pattern, 0 of 60 if the instruction does not take failures for granted, 0 of 60 if the rules are declared complete; 60 of 60 find a real violation. In a loop that only adds, 11 of 60 have such a guard after four rounds | Q1, Q3 | for Q1; **against**: without the presupposition it does not happen, and it is mostly one model |
| [Eldridge, Faltyn and Nguyen 2026](https://arxiv.org/abs/2612.15333) | full | Data agents report subgroups in 18 of 28 sessions without any effect. A statistician's prompt brings this to 0 of 28 and finds 13.9 percent of the planted effects, a ledger that counts tests 55.6 percent | Q1, Q3, Q5 | for Q1 and for the worry behind the second half of Q5; **against Q3** |
| [Mai and others 2026](https://arxiv.org/abs/2610.07791) | full | Nine models, three tasks from the psychology of illusory patterns: on average more extreme than people, not every model in every task | Q1 | for |
| **Memory that keeps errors** | | | | |
| [Bai and Zhi 2026](https://openreview.net/forum?id=ZSUCDw8SSy) | full | A wrong "failed" in a shared memory is never tried again. The same evidence with the word DEAD is chosen in 0 of 18 cases, with INCONCLUSIVE in 18 of 18 | how long a rule stays | for |
| [Liao and others 2026](https://arxiv.org/abs/2605.05583) | full | Argues that one stored conclusion ("API X failed", after a passing error) keeps an agent from finding out; stores several with probabilities | how long a rule stays | for, by argument |
| [He and others 2026](https://arxiv.org/abs/2612.14007) | full | Experiments of an agent also fail for reasons that have nothing to do with the idea; a fault comes by lot in 3 of 10 episodes. ExpeL, Mem0, ReasoningBank and A-MEM, rebuilt in a common loop, never come back to a good idea that failed so (lock-in 1.000); without memory 0.436; their method, which looks for the cause and drops an idea only after two settings, 0.392, 0.198 and 0.212 with three models. Eight tasks, 10 seeds | how long a rule stays; Q4 | for: a chance failure becomes a standing no. The memory is kept by a method, the ideas are given |
| [Ye and others 2026](https://arxiv.org/abs/2608.18066) | full but for the appendices | Two systems with a memory: results scatter more from run to run in 17 of 24 cases, and fall below the agent without memory in shuffled order. Example of a trick that got into the memory because a map page did not always load | why it matters | for |
| [Dixit, Kamal and Oates 2026](https://arxiv.org/abs/2605.29463) | full | 16 of 50 tasks with a frozen, wrong reflection; without memory two of them are solved at once. A newer model names the right object and still solves no more | why it matters | for; the effect on success is small |
| [Lee and others 2026](https://arxiv.org/abs/2611.14320) | full but for the appendices | Tasks that an agent solves three times without memory and fails with it: by the verdict of a model 52 percent go back to an entry that was followed. Asking again without memory already changes 9.7 percent of the outcomes, more than with memory (4.5 and 6.5) | why it matters | for; **against**: most of the harm lies within chance |
| [Zhang and others 2026](https://arxiv.org/abs/2605.12978) | full | A memory that is rewritten again and again first helps, then less; after 200 rounds two of three models are back where they were without it | rewriting a file | for |
| [Fan and others 2026](https://arxiv.org/abs/2612.10884) | full | Hundreds of tasks with a memory: runs drift apart, old notes outlive a change of policy. Notes from 100 tasks of mere noise are read and do no harm | rewriting a file | for; **against**: noise did no harm there |
| [Chu 2026](https://arxiv.org/abs/2611.06545) | full | Unordered restrictions in 1.2 and 2.4 percent of the summaries that two open models leave for a successor | what is left for the next one | **against** a large share |
| [Heander, Söderberg and Rydenfält 2026](https://arxiv.org/abs/2611.29727) | full | 55 of 89 proposed rules admitted (46 add, 5 merge, 4 replace, 0 delete), results unchanged | how long a rule stays | for |
| [Gloaguen and others 2026](https://arxiv.org/abs/2602.11988) | full but for the appendices | Files of instructions and the success of four coding agents: written by a model -0.5 and -2 points (p 0.87 and 0.37), by the developers +2.4 (p 0.21); a fifth more cost. The agents do follow them | why it matters | **against** a large effect |
| **Testing a lesson first** | | | | |
| [Chen and others 2026](https://arxiv.org/abs/2612.36782) | full | 528 lessons in one game tried against the same program without them: 44.7 percent help, 38.3 percent harm | Q5 | for a test before a rule |
| [Tayebati 2026](https://arxiv.org/abs/2612.05227) | full | A gate that replays old and new rules. In its benchmarks 98.7 percent of the gate's events rest on later sessions, not on replay | Q5 | for our reason to look at writers who cannot replay |
| [Wei and others 2026](https://arxiv.org/abs/2609.39304) | full but for the end | A coding agent changes a robot's program round after round. Every change kept: success in training falls from 40 to 0 percent (five trials a round), 30 to 10 (ten), 40 to 15 (twenty). A change kept only if it beats the old program on the same 100 cases: 51 to 67 percent on new tasks; with five cases the gate does not help (47). One run for each size. "Purely by luck" is their word for what five trials can do | Q1, Q5 | for: chance gets into the program and piles up. Success is measured, not how often there was nothing to change |
| [Wang H. and others 2026](https://arxiv.org/abs/2608.21867) | full but for the appendices | A model judges each run before it is stored, to keep out failed runs, "accidental successes" and misleading notes; how many of these there were is not counted. Best in 16 of 16 settings, 2.4 to 7.9 points over the next one | Q5 | for a gate; names luck and does not measure it |
| [Xu and others 2026](https://arxiv.org/abs/2612.27408) | full | Lessons from single patients are tried on 1,000 other cases, with and without the lesson: of 88 candidates 25 are taken, 41 stay undecided, 22 are held back because the others speak against them. All lessons used as they are: +0.9 points, 47 cases helped and 42 harmed; only those taken: +6.7. Invented patients, one model | Q5 | for a test before a rule |
| **Whom to blame** | | | | |
| [Carro and Lagnado 2026](https://arxiv.org/abs/2603.13236) | full but for the appendices | Five studies with people, one story (a bank account is hacked). If a person and an AI system make the same decision or give the same instruction, the person is seen as more causal and more to blame. An AI system that chose the means by itself is seen as more of a cause than the person who set the goal | Q6 | about people. **Against** our expectation, if models judge as people do |
| [Li and others 2026](https://arxiv.org/abs/2604.19548) | full | 200 invented failures without a true cause, judged as the one who acted and as an onlooker. The actor blames circumstances more often; the verdict turns with the part in 6 to 39 of 100. Where a user and an agent could be at fault, six models put 51 to 94 of 100 on the agent in both parts | Q6 | for: models put it on the machine, not on the person. The two do not have the same numbers there |
| [Jayshree and others 2026](https://arxiv.org/abs/2612.04824) | full | A supervisor who knows only that a helper failed lowers its trust by 0.10 to 0.18 too much after a passing trouble, and by 0.24 too little after a lasting weakness. The troubles are scripted, not random. Success downstream barely moves | Q1, Q6 | for Q1; the effect on success is small |
| **People and organisations** | | | | |
| [Levitt and March 1988](https://doi.org/10.1146/annurev.so.14.080188.001535), [Denrell and March 2001](https://doi.org/10.1287/orsc.12.5.523.10092), [Zollo 2009](https://doi.org/10.1287/orsc.1090.0459) | not in full | Superstitious learning; what once went badly is avoided and never found to be harmless | the idea | background |
| **Examples of the practice** | | | | |
| [Shinn and others 2023](https://arxiv.org/abs/2303.11366), [Ouyang and others 2025](https://arxiv.org/abs/2509.25140) | full | Agents that write reflections after every failed trial (the last one to three are kept), or up to three items after every run (none is ever removed or corrected) | the practice; how long a rule stays | for. Shinn and others name flaky tests as a source of wrong verdicts; that a method looks for chance does not appear in the accounts that were read |

No study is counted twice. Dixit and others use logs that belong to the system of Shinn and others; Ye and others test the system of Ouyang and others.

## Evidence against what we expect, in one place

1. **A sentence may well help.** In three of the four nearest works a short instruction took most of the false lessons away (Nakayashiki, Wang, Eldridge). We expect the opposite for our two sentences (questions 3 and 4). If they do help, that is no surprise but the known result in a new place, and the paper has to say so.
2. **The request itself may make the rules.** Wang and others lose the effect completely if the instruction does not take failures for granted. Our request asks for rules and offers to leave them out. We do not vary this.
3. **One company or model can carry an effect.** 11 of the 15 false guards of Wang and others come from one model. Our interval over companies and the range without any one company are there for that.
4. **False notes may do little harm.** Fan, Lee, Dixit, Gloaguen and Jayshree all find small effects on success. We measure what is written and what is held back, and call neither an error.
5. **People blame the person.** If a person and an AI system do the same, the person is blamed more (Carro). We expect models to name the machine more often than the person (question 6). If they do, that is not how people judge; if they do not, they judge like people.

## What is left that we have not met

| Part of our test | Nearest work | Difference |
|---|---|---|
| Real failures by lot, over six weeks, in a file that another writer takes over each week | Nakayashiki; Wang; He; Wei | one lesson and one next step; no failure at all; a list of given ideas and a memory kept by a method; changes to a program, judged by success and not by whether there was anything to learn |
| The same lines beside a world with a cause | Eldridge | sessions with data, no file that is carried on |
| "Wait until it happens a second time" as an instruction | He | there a method drops an idea only after two settings; nobody tells a model to wait |
| A line of a program that says how often chance looks as bad | Eldridge's ledger | theirs certifies findings, ours only informs the writer |
| A machine and a person with exactly the same numbers | Carro; Li; Jayshree | people as judges; a user and an agent whose parts differ; the cause varied, not who is judged |

"Not met" is no proof. The paper says this, with the days of the searches.

## Leads that were not followed

| Lead | Why it may matter |
|---|---|
| [Chen W. and others](https://arxiv.org/abs/2609.25052), *Self-Cleaning and Captured Anyway* (abstract) | a model of errors in a store that an agent writes to itself: two end states instead of slow decay |
| [Asadolahi and others](https://arxiv.org/abs/2608.00017), *Memory Reward Inflation* (abstract) | wrong episodes get high marks and are used again |
| [Jayaram and others](https://arxiv.org/abs/2611.26361), *How Much Should an Agent Remember?* (abstract) | how many lessons are good for an agent |
| [Mehtiyev and others](https://arxiv.org/abs/2611.09802), *When Instruction Files Go Stale* (abstract) | cost of rules that no longer hold |
| [Wang K. and others](https://arxiv.org/abs/2605.18930), *OEP* (abstract) | lessons from single cases as a point of attack |
| Zhang H. 2026, arXiv 2608.19760, on credit for single steps (title only, from Chen and others) | which step a failure is put down to |

None of them seems to decide the overlap. Only the three old works about people and organisations are cited without having been read in full; they are marked in the paper.
