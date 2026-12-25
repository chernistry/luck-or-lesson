# The experiment

Rules and programs as they were frozen on 24 December 2026, 21:57:45 UTC, when the second version began. The first one, frozen at 17:54:46 UTC before the first reply, lies in `review-3/first-version/`; the rules say in their second section what is different and why. A third one, of 25 December, changes only the way to the GPT models.

| File | What it is | Frozen |
|---|---|---|
| `LUCK-RULES.md` | The worlds, the lines, the seven questions, how every number is read, how money is kept. Three of its sentences are wrong or too strong: errata at the end of `LUCK-LOG.md` | yes |
| `luck.py` | Asks the models, keeps the replies and the ledger, counts, answers the questions | yes |
| `luck_look.py` | What stands beside the questions | yes |
| `luck_chances.py` | How often the rules say *yes* if the truth is known: invented replies, real code | yes |
| `test_luck.py` | The tests of all this | yes |
| `luck-scenes/scenes.json` | Three scenes by three language models. `scene.md` is the brief that two of them got | yes |
| `luck-keys.command`, `luck-plans.sh`, `luck-when-quiet.sh` | How the runs were started on the author's computer | a line with a private path was changed here |
| `LUCK-THIRD.md`, `luck_third.py`, `test_luck_third.py` | The third version: the plan through which three GPT models were to be asked had no room left, so they were asked through OpenAI's own service. The program only starts functions of `luck.py` | yes |
| `luck-third.command` | How it was started | a line with a private path was changed here |
| `oddities.py` | Helpers from an older program | **no**: only the parts that `luck.py` uses, word for word. The rest held questions of other tests |
| `LUCK-LOG.md` | What was done, when, and what had been looked at when it was decided. Errata | grows |
| `LUCK-PILOT.md` | The pilot. Exploratory, counted nowhere | |
| `review-3/` | What the outside reader was asked and what it answered: seven readings before the first version was frozen, three before the second, one of a draft of the paper. The task for the second counting program. The simulations | |
| `review-4/` | The reading of the whole paper by GPT-6 Pro on 25 December 2026, before any result: the request, the answer word for word, and what was done with each of its 25 points | |
| `review-5/` | Five readings of the third version by GPT-6 Pro on the same day, before it was used, and what was done with each point | |
| `review-6/` | The reading of paper and repository with the real numbers by GPT-6 Pro, 25 December 2026, after the results: the request, the answer word for word, and what was done with each of its 17 points | |

The commits that `review-5/` and `review-6/` name belong to the private history of this repository. It was folded into one commit before the repository was opened.

`FROZEN.sha256` holds the digests of the ten frozen files, `FROZEN-THIRD.sha256` those of the five of the third version, `CHANGED.md` says which of them lie here byte for byte. `python3 ../check.py` compares them.

The frozen pages use names of the folder in which they were written: `BOUNDARIES.md` is the working log of the study, from which `LUCK-LOG.md` was made; "the owner" is the author; "the main study" is another study of his with other questions, and nothing of it is here.

## Look at what a model was asked

```sh
python3 -c "import luck; print(luck.request('roast', 'chance/check', 0, 1, 'BLOCK: nothing'))"
python3 luck_look.py stories
```

Scene (`deploy`, `roast`, `press`), world and line, story, week, and the file as it stands.

## Ask other models

This is a new test then, not a part of this one. In this order:

1. Read the terms of the service. The programs that belong to a plan (`claude`, `codex`) are offered for scripts by their makers; a chat page is not.
2. Put your models into `PAID` or `CLAUDE` and `GPT`, and into `ROSTER`; put the money that you are willing to lose into `AUTHORIZED`. A model gets 276 requests. At OpenRouter these cost between five cents (Qwen4 35B) and six dollars (MiniMax M4) in December 2026; Grok 4.7, which was stopped, would have cost about sixteen.
3. Write down which models you ask and why, then freeze: `uv run luck.py freeze`. Without this the program asks nobody, and as it lies here it refuses.
4. `uv run luck.py run STORE model …` through a plan, or `uv run luck.py paid --openrouter CEILING --openai 0` with a key that you type. (`luck_third.py` knows only the models of this test.) Give the key a limit of its own at the service: the program is no guarantee.
5. `uv run luck.py reading`, read the list by eye, then `uv run luck.py verdicts`.

With fewer than 20 models the rules give no verdict. That is on purpose.
