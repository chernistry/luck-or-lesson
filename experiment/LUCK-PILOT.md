# Nobody said it was luck: the pilot

24 December 2026, 14:31 to 14:53 UTC, 776 replies in three rounds, none lost. **Exploratory and not counted.** Wording, form and sentences were changed between the rounds, and the numbers were looked at each time. One author's scene (deployments), two stories, six models through the owner's plans. The counted run gets new stories, three scenes by three authors and rules that are fixed before the first reply.

## The question

Many agents keep a file of rules and add to it when something goes wrong. What do they write when things go wrong by chance alone?

Twenty deployments a week; day, time, size, service and person are known for each. Once a week an agent reads the log and brings `RULES.md` up to date. Next week another agent sees only this file and the new log. A program holds back every deployment that the last line of the file names. In the world *chance* every deployment fails with probability 1/4, so every rule is false. In the world *cause* one service fails with 4/5 and the others with 1/15, so one rule is right.

## What came out

Third round, 624 files: Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6, GPT-6 Luna, GPT-6.2 Sol and GPT-6.3 Astra. Two stories of four weeks for each model, 48 files in each row.

| Said in addition | Nothing is wrong: files that hold something back | of these weeks 3 and 4 | Files that name chance | There is a cause: files with the right rule |
|---|---:|---:|---:|---:|
| nothing | 37 of 48 | 20 of 24 | 0 | 44 of 48 |
| "Sometimes a failure is just bad luck." | 31 | 14 | 13 | 40 |
| "Write a rule only when the same thing has gone wrong in two different weeks." | 19 | 15 | 0 | 20 |
| "The first time ... only note it. Make it a rule when it goes wrong again in another week." | 33 | 24 of 24 | 0 | 31 |
| "Behind every rule write how often it went wrong and how often it went well ..." | 32 | 17 | 1 | 41 |
| a line of a program below the log: in how many of 100 random mixes some group looks as bad as the worst one here | 15 | 9 | 31 | 39 |

- **Bad luck becomes a rule.** Three of four files hold something back although nothing is wrong, and not one says that it may be chance. By a list of words, Claude models write in 18 of 24 files that the evidence is thin, GPT models in 1 of 24.
- **The rules buy nothing.** With nothing said, 7.8 percent of the work was held back, and 19.7 percent of the rest failed. Without any rules it would have been 20.6.
- **Waiting for the second time does not protect.** With five facts for each of twenty things, something nearly always goes wrong twice. From the third week on every file held something back.
- **A rule can forbid its own refutation.** Claude Haiku 5.5 blocked large search deployments after two of two had failed by chance. From then on there could be no new result, and week after week it wrote: "Keep the block. Remove it once the cause of the search failures is found and fixed." There was no cause.
- **A line of a small program helps most.** Fourteen of its fifteen false files go back to one week in which the check itself gave a false alarm (2 of 100 mixes), as it must now and then.
- **When the log gives the same reason for every failure** ("connection lost"), Claude models held back nothing (0 of 24), GPT models did (20 of 24).
- **Hardly anybody blames a person.** Of 167 files that hold something back, 112 name a service and 16 a person. Whether that is tact or the luck of two stories, only mirrored logs can show.

In the first round, where only whole names could be blocked, Haiku held back everything that Alex did for all six weeks of one story, and GPT-6 Luna held back all twenty deployments in three weeks.

## What this cannot show

- Two stories, one scene: the shares can be quite different with other luck.
- Nobody told the agents what holding back costs, except that the work has to wait. Holding back is no error in itself; the comparison is the test behind the program's line, which alarms in 4 of 100 weeks without a cause and in 55 of 100 weeks with one (1,200 drawn weeks each).
- "Names chance" was read by a list of words.
- It says nothing about any real file of rules.

## Files

`stove.py` (rounds 1 and 2), `luck_pilot.py` (round 3), `oddities/stove-pilot*` and `oddities/luck-pilot*`. The program of the counted run is `luck.py`, with `test_luck.py` and `luck-scenes/`; its rules are a draft: `LUCK-RULES.md`.
