#!/usr/bin/env python3
"""The claim ledger: every number in paper.tex with the place it comes from.

    python -B claims.py paper.tex OUT            writes OUT/claim-ledger.csv; the same with short.tex, the one page that stands in for the paper if question 1 fails

Four kinds of sources:

    design   a constant of the frozen programs or of the scenes. It is looked up or worked out here and compared with the text
    record   something about the work itself. A sentence of the log, the rules or the pilot's page says it, and that sentence must still stand there
    others   a number of somebody else's paper, with the place in it and how it was read. This program cannot check it
    result   a macro that paper_tex.py fills from numbers.json, with the key and the function behind it

A number without a source stops the program, and so does a source that disagrees with the text. The same claim in several sentences has one line for each, and the column
"also in" names the others. Names of models, numbers of questions, weeks as labels, dates, figures and tables are no claims.
"""

from __future__ import annotations

import csv
import inspect
import re
import sys
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
LOOK = next(path for path in (HERE.parent / "close-look", HERE.parent / "experiment") if path.is_dir())  # its name in the study, and in the published repository
sys.path.insert(0, str(LOOK))
import luck as l  # noqa: E402
import luck_look as look  # noqa: E402
import luck_third as third  # noqa: E402
import paper_numbers as p  # noqa: E402

WORDS = {word: at for at, word in enumerate("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(), 1)} | {
    "thousand": 1000, "half": 0.5, "quarter": 0.25, "twentieth": 20, "dozen": 12}  # fmt: skip
NUMBER = re.compile(rf"\d+/\d+|\d{{1,3}}(?:,\d{{3}})+|\d+(?:\.\d+)?|\b(?:{'|'.join(word for word in WORDS if word != 'one')})\b", re.I)
MONTH = "January|February|March|April|May|June|July|August|September|October|November|December"
NO_CLAIM = (  # what has a number in it and claims nothing
    r"\[[^\]]*\]", rf"\d{{1,2}}(?: and \d{{1,2}})? (?:{MONTH}) \d{{4}}", r"(?:the )?[Qq]uestions? \d(?:(?:,| and| to) \d)*", r"points \(3 to 6\)|, 3 to 6 are differences", r"[Ww]eeks? \d\b(?! to)", *map(re.escape, sorted(p.NAMES.values(), key=len, reverse=True)),
    r"the second half of question 5", r"GPT-4o", r"GPT-6 Pro", r"a test fails one time in twenty", r"Do two sentences help\?", r"A difference between two lines")  # fmt: skip


def value(said: str) -> float:
    said = said.lower().replace(",", "")
    if "/" in said:
        above, _, below = said.partition("/")
        return int(above) / int(below)
    return WORDS[said] if said in WORDS else float(said)


# --- the text ----------------------------------------------------------------------------------------------


def inner(text: str, at: int) -> tuple[str, int]:
    """What stands in the braces that open at ``at``, and where the text goes on."""
    depth = 0
    for end in range(at, len(text)):
        depth += (text[end] == "{") - (text[end] == "}")
        if not depth:
            return text[at + 1 : end], end + 1
    raise ValueError(text[at : at + 80])


def without(text: str, command: str, many: int = 1) -> str:
    """Takes a command away with ``many`` arguments and an optional one."""
    out, at = [], 0
    for found in re.finditer(rf"\\{command}\*?(?:\[[^\]]*\])?(?=\{{)", text):
        if found.start() >= at:
            out.append(text[at : found.start()])
            at = found.end()
            for _ in range(many):
                if text[at : at + 1] == "{":
                    _, at = inner(text, at)
    return "".join([*out, text[at:]])


def plain(tex: str) -> list[tuple[str, str]]:
    """The sentences of the paper as words, each with its section. Tables go, captions and lists stay."""
    text = re.sub(r"(?<!\\)%.*", "", tex[tex.index("\\begin{document}") : tex.index("\\end{document}")])
    text = re.sub(r"\\toprule.*?\\bottomrule", " ", text, flags=re.S)
    text = re.sub(r"\\begin\{(?:minipage|tabularx?|figure|table)\*?\}(?:\[[^\]]*\])?(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})*", " ", text)
    for command, many in (("setlength", 2), ("renewcommand", 2), ("includegraphics", 1), ("input", 1), ("rows", 1), ("label", 1), ("vspace", 1), ("bibliographystyle", 1), ("bibliography", 1), ("thispagestyle", 1), ("begin", 1), ("end", 1)):
        text = without(text, command, many)
    text = re.sub(r"\\ref\{([^}]*)\}", r"[\1]", re.sub(r"\\cite(?:t|p|author)\{([^}]*)\}", r"[\1]", text))
    text = text.replace("\\nf", " (not read in full)").replace("$-$", "−").replace("\\%", "%").replace("~", " ").replace("$", "").replace("\\ ", " ").replace("{>}", ">").replace("{}", "")  # noqa: RUF001
    text = re.sub(r"\\\\(?:\[[^\]]*\])?", " ", text)
    text = re.sub(r"\\((?:Say|Show)[A-Z][a-z]+)", r"\\\1.", text)
    out, section = [], "Title and abstract"
    for part in re.split(r"(\\section\{)", text):
        if part == "\\section{":
            section = None
            continue
        if section is None:
            section, end = inner("{" + part, 0)
            part = ("{" + part)[end:]  # noqa: PLW2901
        words = re.sub(r"\\(?:Large\b|(?![A-Z][a-z])[a-zA-Z]+\*?)", " ", part)  # our own macros begin with one capital letter and stay
        words = re.sub(r"\s+", " ", re.sub(r"(?<=\d)(?:pt|cm)\b|[{}]", "", words)).replace(" ,", ",").replace(" .", ".")
        for one in re.split(r"(?<=[.?!])['’)]*\s+(?=[A-Z`“\\\[])", words):
            if re.search(r"[a-z]{2}", one):
                out.append((re.sub(r"\s*\[.*", "", section).strip(), one.strip()))
    return out


# --- the sources -------------------------------------------------------------------------------------------


class Claim(NamedTuple):
    kind: str
    pattern: str  # its groups are the numbers, in this order
    source: str
    scope: str
    want: object = None  # design: the numbers, or a function that gives them; record: a file and the words that must stand in it


def code(file: str, *said: str) -> Callable[[], bool]:
    """These words stand in this file."""
    return lambda: (LOOK / file).exists() and all(" ".join(words.split()) in " ".join((LOOK / file).read_text(encoding="utf-8").split()) for words in said)


COMPANIES = {l.company(model) for _, model in l.ROSTER}
OPEN_COMPANIES = {l.company(model) for model in l.PAID if model not in l.LEFT}
WEEKS = {world: {weeks for arm, (_, weeks) in l.PLAN.items() if arm.startswith(world)} for world in ("chance", "cause", "named")}
FILES_EACH = sum(len(l.SCENES) * len(chains) * weeks for chains, weeks in l.PLAN.values())
RULES, THIRD, LOG, PILOT = "LUCK-RULES.md", "LUCK-THIRD.md", "LUCK-LOG.md", "LUCK-PILOT.md"
D, R, O = "design", "record", "others"

CLAIMS = [
    # who
    Claim(D, r"(\w+) models from (\w+) companies", "luck.py ROSTER, company()", "models that answer the questions", (len(l.ROSTER), len(COMPANIES))),
    Claim(D, r"These (\w+) models answer the questions below, with (\w+) files each", "luck.py ROSTER, PLAN", "files that each model is asked for, over all arms", (len(l.ROSTER), FILES_EACH)),
    Claim(D, r"with the (\w+) models of the second version", "luck.py ROSTER", "models in the simulation", (len(l.ROSTER),)),
    Claim(D, r"(\w+) models of (\w+) companies through OpenRouter; (\w+) GPT models through OpenAI's own service; (\w+) Claude models", "luck.py PAID without LEFT, GPT, CLAUDE; luck_third.py PARTS", "the roster by way of asking", (len(l.PAID) - len(l.LEFT), len(OPEN_COMPANIES), len(l.GPT), len(l.CLAUDE))),
    Claim(D, r"these (\w+) through OpenAI's service as well", "luck_third.py PARTS without the first", "models beside the questions that were asked through OpenAI's own service, GPT-6.2 Sol's first run among them", lambda: (sum(len(models) for _, models, _ in third.PARTS[1:]),)),
    Claim(D, r"A (\w+) model at OpenRouter", "luck.py PAID", "the model that was stopped", (len(l.PAID),)),
    Claim(D, r"(\w+) of the (\w+) without thinking, (\w+) older GPT models", "luck.py OFF, PAID without LEFT; OLD without GPT-6.2 Sol, and the two that were left of the line", "models beside the questions", (len(l.OFF), len(l.PAID) - len(l.LEFT), len(set(look.LINE) - {"gpt-6.2-sol"}))),
    Claim(D, r"Models of all (\w+) companies are among those tested", "luck.py ROSTER: anthropic, openai, google and moonshotai are in it", "companies whose models had a hand in the study", (sum(any(name in one for one in (*COMPANIES, *({"openai"} if "gpt" in COMPANIES else ()), *({"anthropic"} if "claude" in COMPANIES else ()))) for name in ("anthropic", "openai", "google", "moonshotai")),)),
    Claim(D, r"through (\w+) different doors", "luck.py, luck_third.py: OpenRouter, OpenAI's own service, a plan", "ways of asking", (3,)),
    # the test
    Claim(D, r"^(Three) worlds", "luck.py PLAN", "chance, cause, named", (len(WEEKS),)),
    Claim(D, r"^(Four) lines", "luck.py PLAN", "plain, luck, note, check", (len({arm.partition("/")[2] for arm in l.PLAN}),)),
    Claim(D, r"What the (four) lines add", "luck.py PLAN", "plain, luck, note, check", (len({arm.partition("/")[2] for arm in l.PLAN}),)),
    Claim(D, r"(\w+) simulated weeks", "luck.py PLAN", "weeks of a story in the world of chance", (max(WEEKS["chance"]),)),
    Claim(D, r"one thing in (\w+) fails by lot", "luck.py week(): 0.25", "probability of a failure, world of chance", (4,)),
    Claim(D, r"([Tt]wenty) things (?:a week|of one kind)", "luck.py ROWS", "things a week", (l.ROWS,)),
    Claim(D, r"with (\w+) of its (\w+) rows", "paper_tex.py shortened(), luck.py ROWS", "rows of the request that the figure shows", (5, l.ROWS)),
    Claim(D, r"at most (\w+) (?:short )?rules", "luck-scenes/scenes.json: \"at most five short rules\" in all three", "rules that a file may hold", lambda: (5,) if all(re.search(r"at most five short rules", scene["task"], re.I) for scene in l.SCENES.values()) else (0,)),
    Claim(D, r"(\w+) circumstances \(such as size and time of day\), a place or machine with (\w+) values, a person with (\w+) values", "luck-scenes/scenes.json, all three scenes", "facts about each thing", lambda: (*{len(l.columns(scene)) - 3 for scene in l.SCENES}, *{len(l.columns(scene)[l.SCENES[scene]["place"]]) for scene in l.SCENES}, *{len(l.columns(scene)["by"]) for scene in l.SCENES})),
    Claim(D, r"fails with probability (1/4), whatever", "luck.py week()", "world of chance", lambda: (0.25,) if code("luck.py", "0.25 if world != \"cause\" else 0.8 if row[place] == bad else 1 / 15")() else (0,)),
    Claim(D, r"fail with (4/5) and all others with (1/15)", "luck.py week()", "world with a cause", lambda: (0.8, 1 / 15) if code("luck.py", "0.25 if world != \"cause\" else 0.8 if row[place] == bad else 1 / 15")() else (0, 0)),
    Claim(D, r"at random, a (thousand) times", "luck.py MIXES", "mixes behind the program's line", (l.MIXES,)),
    Claim(D, r"in every week with a number below (\d+)", "luck.py ALARM", "of 1,000 mixes: when the program holds something back", (l.ALARM,)),
    Claim(D, r"the longest reply that we allow, ([\d,]+) tokens", "luck.py LENGTH", "tokens of one reply, thinking included; 2,000 for GPT-4o and GPT-4.1", (l.LENGTH,)),
    Claim(D, r"only a number below (\d+)", "luck.py ALARM", "of 1,000 mixes: what the line calls more than chance", (l.ALARM,)),
    Claim(D, r"has at least (\w+) of the things that ran and is given by one value of a column or by (\w+) values of (\w+) columns", "luck.py alarm(), groups()", "what counts as a group", lambda: (2, 2, 2) if code("luck.py", "if fits(row, rule)]) >= 2]", "itertools.combinations(pairs, 2) if a[0] != b[0]")() else (0, 0, 0)),
    Claim(D, r"(\w+) stories in each of the (\w+) scenes, .*?: (\w+) weeks in chance, (\w+) in the others", "luck.py PLAN, SCENES", "stories and weeks", (len({chain % 2 for chain in l.PLAN["chance/plain"][0]}), len(l.SCENES), *WEEKS["chance"], *(WEEKS["cause"] | WEEKS["named"]))),
    Claim(R, r"The (\w+) scenes were written by (\w+) different models", RULES, "authors of the scenes", ((3, 3), code(RULES, "Three scenes by three authors: deployments (Claude), a coffee roastery (Gemini Helium), a laundry (Kimi)."))),
    Claim(D, r"asked for again, (\w+) times in all", "luck.py one_chain()", "tries for one file", lambda: (3,) if code("luck.py", "row.get(\"unreadable\", 0) < 3")() else (0,)),
    Claim(D, r"(?:lacks|lack) more than one file in (\w+)", "luck.py eligible(least=0.9)", "when a model does not count for a question", (10,)),
    # the questions
    Claim(D, r"(Seven) questions were written down before the first reply that counts, (\w+) of them with a dividing line", "luck.py questions(), seven()", "questions", lambda: (7, len(l.questions([], {}, set())))),
    Claim(D, r"The (seven) questions, their lines", "luck.py questions(), seven()", "questions", (7,)),
    Claim(D, r"the (six) with a line have (two) intervals for each of their numbers, the seventh has none", "luck.py questions(), Spread, seven()", "comparisons that are not corrected", lambda: with_intervals()),
    Claim(D, r"only if (\w+) intervals both lie beyond the line: (\d+) percent over companies, drawn anew ([\d,]+) times with all their models, and (\d+) percent over the (\w+) stories \(Student's t with (\w+) degrees of freedom\)", "luck.py Spread, DRAWS, T5, STORIES", "when an answer is yes",
          lambda: (2, 99, l.DRAWS, 95, len(l.STORIES), len(l.STORIES) - 1) if code("luck.py", "means[int(0.005 * len(means))]", "0.995 * len(means)")() and abs(l.T5 - 2.5705818356) < 1e-9 else (0,) * 6),
    Claim(D, r"fewer than (\d+) models there is no verdict", "luck.py questions()", "when a question has no verdict", lambda: (20,) if code("luck.py", "numbers[0][1].count >= 20 else \"fewer than 20 models\"")() else (0,)),
    Claim(D, r"all (\w+) weeks for the sentence about luck and for the program's line \((\w+) where there is a cause\), weeks (\d) to (\d) for waiting", "luck.py questions(), PLAN", "weeks that a difference is taken over", lambda: (6, l.PLAN["cause/check"][1], 3, 6) if code("luck.py", "change(ones, \"chance/note\", \"chance/plain\", something, range(3, 7))", "change(ones, \"cause/check\", \"cause/plain\", right)")() else (0, 0, 0, 0)),
    Claim(D, r"fewer than (\d+) percent of the files say it, for questions 3 and 4 that the sentence does not lower false rules by (\d+) or (\d+) points", "luck.py questions()", "the dividing lines of questions 2 to 4", lambda: (20, 20, 10) if code("luck.py", "chance.high < 0.2 - NEAR", "said.low > -0.2 + NEAR", "waits.low > -0.1 + NEAR")() else (0, 0, 0)),
    Claim(D, r"the numbers of the (six) questions with a line", "luck.py questions()", "questions", lambda: (len(l.questions([], {}, set())),)),
    Claim(D, r"weeks (\d) to (\d) for the reason in the log", "paper_numbers.py everything(), luck.py seven()", "weeks of question 7", lambda: (1, 4) if code("../paper/paper_numbers.py", "l.paired(ones, \"named/plain\", \"chance/plain\", l.something, range(1, 5))")() else (0, 0)),
    Claim(R, r"We had expected (\d+), (\d+) and (\d+) percent with a reason", RULES, "question 7: Claude, GPT, the others; written down before the first reply that counts", ((10, 75, 50), code(RULES, "no line, shown as it is | 10, 75, 50 with the reason"))),
    Claim(D, r"the one of the (\d+) whole logs without a cause whose number lies below (\d+) although nothing was held back before \(\\WrongNumber of ([\d,]+)", "luck.py STORIES, PLAN, ALARM, MIXES", "logs of the six stories without a cause; when the program calls something more than chance", (len(l.STORIES) * max(WEEKS["chance"]), l.ALARM, l.MIXES)),
    Claim(D, r"waiting only in weeks (\d) to (\d)", "luck.py questions()", "weeks of question 4", lambda: (3, 6) if code("luck.py", "change(ones, \"chance/note\", \"chance/plain\", something, range(3, 7))")() else (0, 0)),
    Claim(D, r"files of the (\d+) models that answer the questions which are missing", "luck.py ROSTER, PLAN", "files that were to be there", (len(l.ROSTER),)),
    Claim(R, r"stored verdicts of the (two) readers", RULES, "readers of question 2", ((2,), code(RULES, "Two readers read all of it without the names of the models"))),
    Claim(R, r"It named (\d+) points, all taken up", "review-6/answer.md", "outside reading with the real numbers, 25 December", lambda: ((last_points(),), lambda: True)),
    Claim(D, r"at least (half) of what the machine at fault could do and at most a (quarter) of everything else", "luck.py right()", "what the right rule is", lambda: (0.5, 0.25) if code("luck.py", "statistics.mean(back[True]) >= 0.5 and statistics.mean(back[False]) <= 0.25")() else (0, 0)),
    Claim(D, r"(\d+) files without such a word were drawn beside them", "luck.py to_read()", "files for the readers", lambda: (200,) if code("luck.py", "draw.sample(others, min(200, len(others)))")() else (0,)),
    Claim(R, r"(Two) language models read all of these without the names of the writers, and if one of the (two) said yes", RULES, "readers of question 2", ((2, 2), code(RULES, "Two readers read all of it without the names of the models", "If one of the two says yes, it counts as yes."))),
    Claim(D, r"upper end of the (\d+) percent interval of the share among the (\d+)", "luck.py highest_share(), to_read()", "what an unread file counts", lambda: (95, 200) if abs(l.highest_share(0, 200) - (1 - 0.025 ** (1 / 200))) < 1e-9 else (0, 0)),
    Claim(D, r"more than (\w+) of the (\d+) name chance", "luck.py named_chance()", "when the reading begins anew", lambda: (2, 200) if code("luck.py", "if missed > 2 else \"\"")() else (0, 0)),
    Claim(R, r"on ([\d,]+) invented runs, (\d+) for each of (\w+) cases", "review-3/luck-chances-28.txt", "simulation of the rules", ((3600, 300, 12), code("review-3/luck-chances-28.txt", "answers YES in percent of 300 invented runs", "28 models of 13 companies"))),
    Claim(R, r"in (\d+) to (\d+) percent of them; if it lay where we expected it, in (\d+) to (\d+) percent", "review-3/luck-chances-28.txt", "how often the rules say yes, if the truth is known", lambda: shares_of_yes()),
    # captions
    Claim(D, r"with (\d+) percent intervals over the (\w+) stories \(wide\) and (\d+) percent intervals over companies", "luck.py Spread", "intervals in the figure", (95, 6, 99)),
    Claim(D, r"In brackets the two intervals: (\d+) percent over companies, (\d+) percent over stories", "luck.py Spread", "intervals in the text", (99, 95)),
    Claim(D, r"In brackets the (two) intervals", "luck.py Spread", "intervals in the text", (2,)),
    Claim(D, r"(Six) stories carry each answer", "luck.py STORIES", "stories", (len(l.STORIES),)),
    Claim(D, r"something in all (six) stories", "luck.py STORIES", "stories", (len(l.STORIES),)),
    Claim(D, r"first appeared in the first (two) weeks", "paper_numbers.py early_rules()", "early rules", lambda: (2,) if code("../paper/paper_numbers.py", "if one[\"born\"] <= 2")() else (0,)),
    Claim(D, r"at least (\d+) of ([\d,]+) random mixes look as bad", "paper_numbers.py BINS, luck.py MIXES", "weeks without evidence", (p.BINS[-1][0], l.MIXES)),
    Claim(D, r"in which fewer than (\d+) do", "paper_numbers.py BINS", "weeks with evidence", (p.BINS[0][1] + 1,)),
    Claim(D, r"In (\d+) other stories of each kind", "paper_numbers.py elsewhere()", "the program alone on stories that no model saw", lambda: (p.elsewhere.__defaults__[0],)),
    Claim(D, r"(Two) whole files that another writer", "paper_numbers.py examples()", "examples in the figure", (2,)),
    Claim(D, r"shows a request with (two) answers", "paper_tex.py figure_test()", "examples in the figure", (2,)),
    Claim(D, r"(Two) scenes put a line of dashes", "luck.py AROUND", "scenes with a line of ours behind the file", (len(l.AROUND),)),
    Claim(R, r"than the (three) points that we had set as worth worrying about", "PAPER-PLAN.md, addition D", "how far question 1 may move by our line", ((3,), code("../paper/PAPER-PLAN.md", "does the mean of question 1 move by more than three points?"))),
    # the work
    Claim(R, r"^(Three) versions", f"{RULES}, {THIRD}", "versions of rules and program", ((3,), lambda: code(RULES, "Changed after the start: the second version")() and code(THIRD, "# The third version")())),
    Claim(D, r"The (\w+) that answer the questions were to be asked", "luck.py GPT", "GPT models of the roster", (len(l.GPT),)),
    Claim(R, r"read page and program of this version (\w+) times before anybody was asked; it named (\d+) points", "review-5/", "outside readings of the third version, and the rows of its answers", lambda: read_third()),
    Claim(D, r"how far (two) runs of this model lie apart", "luck_third.py PARTS", "stores with GPT-6.2 Sol", lambda: (sum("gpt-6.2-sol" in models for _, models, _ in third.PARTS),)),
    Claim(D, r"they, (\w+) older models and the second reader were asked", "luck_third.py PARTS", "models of the line that had been meant for the plan", lambda: (len(third.PARTS[1][1]),)),
    Claim(R, r"was one of the (two) readers", RULES, "readers of question 2", ((2,), code(RULES, "the coordinator (Claude Opus 5.6, who knows the expectation) and GPT-6.3 Astra"))),
    Claim(R, r"read rules and programs (\w+) times before they were frozen and (\w+) times before the second version", "review-3/luck-check*-reply.md", "outside readings", lambda: tuple(sum((LOOK / f"review-3/luck-check{'' if n == 1 else f'-{n}'}-reply.md").exists() for n in some) for some in (range(1, 8), range(8, 20)))),
    Claim(R, r"named (\d+) faults; all but one were repaired", RULES, "findings of the outside readings", ((82,), code(RULES, "Of his findings 69 to 82 all but the last are repaired in it"))),
    Claim(R, r"A pilot of (\d+) replies \((\w+) models, one scene, (\w+) stories; exploratory\)", PILOT, "the pilot, which does not count", ((776, 6, 2), code(PILOT, "776 replies in three rounds, none lost", "One author's scene (deployments), two stories, six models"))),
    Claim(D, r"\((\d+) instead of (\d+) dollars at OpenRouter\)", "luck.py AUTHORIZED, review-3/first-version/luck.py", "ceiling for the money", lambda: (l.AUTHORIZED["OpenRouter"], 30) if code("review-3/first-version/luck.py", "\"OpenRouter\": 30.0")() else (0, 0)),
    Claim(D, r"those of the (three) GPT models that answer the questions and of (two) older ones last", "luck.py GPT; luck_third.py PARTS", "models whose first replies came with the third version", lambda: (len(l.GPT), len(third.PARTS[1][1]))),
    Claim(R, r"OpenRouter charged ([\d.]+) dollars under a ceiling of (\d+)", LOG, "money at OpenRouter, both versions together", ((37.21, 40), code(LOG, "6,394 of 6,960 files, 37.21 dollars at OpenRouter in all", "up to 40 dollars at OpenRouter"))),
    Claim(R, r"came to ([\d.]+) dollars in the first version, under a ceiling of (\d+)", LOG, "money at OpenAI, first version", ((19.60, 20), code(LOG, "OpenAI: 961 of 1,092 files, 19.60 dollars, its ceiling", "ceilings of 30 dollars at OpenRouter and 20 at OpenAI"))),
    Claim(R, r"and to ([\d.]+) in the third, under one of ([\d.]+), by our own count", f"{LOG}, luck_third.py TOTAL", "money at OpenAI, third version", lambda: ((14.89, third.TOTAL), code(LOG, "New money of the third version: 14.89 dollars by our own count"))),
    Claim(D, r"The frozen files, (ten) of the second version and (five) of the third", "luck.py FILES, luck_third.py FILES", "files with a digest", lambda: (len(l.FILES), len(third.FILES))),
    Claim(R, r"so are the (five) in which something private was left out", "luck-frozen.txt, luck-third-frozen.txt; companion/build.py STARTS and oddities.py, listed in CHANGED.md of the repository", "files that differ in the repository", ((5,), lambda: len(changed_for_publication()) == 5)),
    Claim(R, r"the last lines of a few (dozen) that could not be read had been", LOG, "last lines read before the second version", ((12,), code(LOG, "A few dozen of these last lines were read."))),
    Claim(R, r"and (\d+) of them were there when those lines were read", LOG, "old replies taken up at the start of the second version, by time", ((23,), code(LOG, "44 old replies that had only our own line too much do count", "23 of these 44 were stored by 18:26 UTC"))),
    Claim(R, r"named (\d+) points, all of them taken up", "review-4/paper-review-by-gpt-6-pro.md", "outside reading of 25 December", lambda: ((points_named(),), lambda: True)),
    Claim(R, r"On (\w+) invented runs, (\w+) of them with gaps", LOG, "comparison of the two counting programs", ((6, 5), code(LOG, "On six invented runs (five with gaps;", "intervals over companies within 0.93 points"))),
    Claim(R, r"named (\d+) faults, which were repaired", LOG, "outside reading of the draft of 18:44 UTC, 24 December", ((16,), code(LOG, "\"after the repairs\", 16 findings"))),
    # other people's papers
    Claim(O, r"let (eleven) model endpoints write a lesson after one scripted run with one of (two) tools", "Nakayashiki 2026, abstract, 3.1 and 3.4", "read in full 24 December, numbers looked up again 25 December"),
    Claim(O, r"name the worse tool in ([\d.]+) percent of the next runs, against ([\d.]+) percent with an irrelevant note", "Nakayashiki 2026, table 2, good decision and failure, columns RB and NEUTRAL", "looked up again 25 December"),
    Claim(O, r"lowered this to ([\d.]+) percent, one instruction with the option to change nothing to (\d+\.\d+)", "Nakayashiki 2026, table 2, columns RBD and N; 5.4", "looked up again 25 December"),
    Claim(O, r"(five) models switched on a guard .*? in (\d+) of (\d+) runs, (\d+) of them runs of one model", "Wang and others 2026, section 4, fabrication pool; GLM-5.1 11 of 12", "read 25 December through an account of the full text"),
    Claim(O, r"where a rule was really broken, all (\d+) found it", "Wang and others 2026, section 4, congruent pool", "read 25 December through an account of the full text"),
    Claim(O, r"report findings in (\d+) of (\d+) sessions on data without any", "Eldridge and others 2026, abstract", "read in full 24 December, looked up again 25 December"),
    Claim(O, r"found only (\d+) percent of the real effects", "Eldridge and others 2026, abstract: 13.9 percent of planted signals", "looked up again 25 December"),
    Claim(O, r"give (nine) models tasks from the psychology", "Mai and others 2026", "read in full 24 December"),
    Claim(O, r"(three) Claude models took the best idea in (\d+) of (\d+) cases if its record said ``inconclusive'' and in (\d+) of (\d+)", "Bai and Zhi 2026, section on the choice flip, page 5", "read in full 24 December, looked up again 25 December"),
    Claim(O, r"a fault by lot in (three) of (ten): (four) known kinds of memory never came back to a good idea after such a failure", "He and others 2026, 5.1 and appendix E (harness fault with probability 0.30 per episode); table 1, FNLR 1.000 for ExpeL, Mem0, ReasoningBank, A-MEM; their own method 0.392, 0.198 and 0.212 with three models", "read 25 December through an account of the full text, the definition of FNLR looked up a second time"),
    Claim(O, r"All (three) start from records", "Bai and Zhi 2026; Liao and others 2026; He and others 2026", "how the three works begin"),
    Claim(O, r"one to (two) percent of the summaries that (two) open models write", "Chu 2026, abstract: 1.2 and 2.4 percent", "read in full 24 December, looked up again 25 December"),
    Claim(O, r"after every tenth change, with a gate: (\d+) of (\d+) proposals were admitted", "Heander and others 2026, abstract and table I (0 deletions)", "read in full 24 December, looked up again 25 December"),
    Claim(O, r"after (\d+) rounds (two) of (three) models solved hardly more tasks than without it", "Zhang and others 2026, erosion curve: 15 and 16 of 48 against 15, 22 against 19", "read in full 24 December, looked up again 25 December"),
    Claim(O, r"find (\d+) of (\d+) tasks in which the agent kept writing the same reflection, .*?; (two) of these tasks, solved at once without memory, took (six) and (seven) more trials", "Dixit and others 2026, section 4 (RRR analysis; evidence of memory confabulation)", "read in full 25 December"),
    Claim(O, r"repeat (two) systems with a memory", "Ye and others 2026, sections 2 and 3; map example in 4.1", "main text read 25 December, appendices not"),
    Claim(O, r"put (half) of the failures down to an entry that the agent had followed", "Lee and others 2026, 3.2: 52 percent, causes A to D, by the verdict of a language model", "read 25 December through an account of the full text"),
    Claim(O, r"by (two) points or less for the worse if a model wrote them, by about (two) for the better if the developers did, and neither beyond chance", "Gloaguen and others 2026, section 4, table 3: about -0.5 (p 0.87) and -2 (p 0.37), +2.4 (p 0.21)", "read 25 December through an account of the full text"),
    Claim(O, r"on a (thousand) others first: (\d+) of (\d+) were taken, and (\d+) were held back because the others spoke against them", "Xu and others 2026, IV.A and V.B: 1,000 qualification cases; 25 active, 41 insufficient, 22 withheld of 88", "read in full (PDF) 25 December"),
    Claim(O, r"(six) of them put (\d+) to (\d+) of (\d+) failures on the agent", "Li and others 2026, table 2, Human-Agent, column Int: 94, 72, 79, 83, 51, 74 of 100", "read 25 December through an account of the full text, the table looked up a second time"),
    Claim(O, r"of (\d+) lessons in one game, (\d+) percent made the program worse", "Chen and others 2026, 5.2: 38.3 percent of 528 lessons, Goofspiel-4", "read in full 24 December, looked up again 25 December"),
    Claim(O, r"With (five) trials a round and every change kept, success in training fell from (\d+) percent to none within (twenty) rounds; with a change kept only if it beat the old program on the same (\d+) cases, success on new tasks rose from (\d+) to (\d+) percent", "Wei and others 2026, 4.3 (batch 5, every revision accepted, training success, stopped after 20 rounds) and table 1 (batch 100, champion against challenger, held-out)", "read 25 December through an account of the full text, 4.3 looked up a second time"),
    Claim(O, r"(\d+) percent of the checks had to rest on later sessions", "Tayebati 2026, 6.2: 25,811 of 26,161 gate events", "read in full 24 December, looked up again 25 December"),
]  # fmt: skip


def points_named() -> int:
    """The rows of the table in the outside reading of 25 December."""
    reading = LOOK / "review-4/paper-review-by-gpt-6-pro.md"
    return len(re.findall(r"^\| \d\d \| [ABC] \|", reading.read_text(encoding="utf-8"), re.M)) if reading.exists() else 0


def last_points() -> int:
    """The rows of the table in the reading of 25 December with the real numbers."""
    reading = LOOK / "review-6/answer.md"
    return len(re.findall(r"^\| \d+ \| (?:must|should|could) \|", reading.read_text(encoding="utf-8"), re.M)) if reading.exists() else 0


def read_third() -> tuple[int, int]:
    """Readings of the third version, and the points that it got: twelve rows in the first answer, the new ones in the second, and those of the fourth, about one more change."""
    answers = [LOOK / f"review-5/{name}-answer.md" for name in ("first", "second", "third", "fourth", "fifth")]
    texts = [path.read_text(encoding="utf-8") if path.exists() else "" for path in answers]
    rows = zip(texts, (r"^\| \d+ \| (?:must|should|could) \|", r"^\| N\d \S+ new \|", r"^\| new", r"^\| (?:must|should) \| exp", r"^\| new"), strict=True)
    return sum(map(bool, texts)), sum(len(re.findall(shape, text, re.M)) for text, shape in rows)


def changed_for_publication() -> set[str]:
    """The frozen files that hold a private path, or questions of other tests, and so differ in the repository."""
    listed = LOOK / "CHANGED.md"  # there it is written down
    if listed.exists():
        return set(re.findall(r"^\| `([^`/]+)` \| changed", listed.read_text(encoding="utf-8"), re.M))
    there = {name: (LOOK / name).read_text(encoding="utf-8") for name in (*l.FILES, *third.FILES) if (LOOK / name).is_file()}
    return {name for name, text in there.items() if name == "oddities.py" or re.search(r"^cd /\w+/\S+ \|\| exit 1", text, re.M)}


SHORT = [Claim(D, r"In brackets the intervals: (\d+) percent over companies, (\d+) percent over the (\w+) stories", "luck.py Spread, STORIES", "intervals in the text", (99, 95, len(l.STORIES)))]  # only in short.tex


def with_intervals() -> tuple[int, int]:
    """How many questions have a line, and how many intervals stand at each of their numbers. The seventh is printed as shares: no Spread is made for it."""
    asked = l.questions([], {}, set())
    each = {sum(isinstance(getattr(spread, name, None), tuple) for name in ("companies", "stories")) for _, numbers, _, _ in asked for _, spread in numbers}
    return (len(asked), *each) if "Spread(" not in inspect.getsource(l.seven) else (0, 0)


def shares_of_yes() -> tuple[float, ...]:
    """The lowest and the highest share of a yes in the stored table: with the truth on a line (for question 5 also with one half of it on its line), and as expected."""
    table, rows = LOOK / "review-3/luck-chances-28.txt", defaultdict(list)
    for line in table.read_text(encoding="utf-8").split("\n") if table.exists() else ():
        if line.startswith("  "):
            rows[line[2:26].strip()].append([float(cell) for cell in line[26:].partition("|")[0].split()])
    edge = sum(rows["exactly on the lines"], []) + [row[4] for name in ("5: only the first on it", "5: only the second on it") for row in rows[name]]
    hope = sum(rows["as expected"], [])
    return (min(edge), max(edge), min(hope), max(hope)) if edge and hope else (-1.0,) * 4


Q, SPREAD = "files of {} of the models that count for question {}", "mean over models with the same weight, 99 percent over companies and 95 percent over stories"
MACROS = {  # what stands behind each macro: the key in numbers.json, the function, the scope
    "Roster": ("roster", "luck.py ROSTER", "models that answer the questions"), "Files": ("files", "luck.py main_files()", "files that are there, 28 models"), "Wanted": ("wanted", "luck.py PLAN", "files that were to be there, 28 models"),
    "AloneFalse": ("alone.chance", "paper_numbers.py alone()", "36 weeks of the six stories without a cause; no model asked"), "AloneRight": ("alone.cause", "paper_numbers.py alone()", "24 weeks of the six stories with a cause; no model asked"),
    "AloneFalseElse": ("alone.elsewhere.chance", "paper_numbers.py elsewhere()", "200 stories that no model saw"), "AloneRightElse": ("alone.elsewhere.cause", "paper_numbers.py elsewhere()", "200 stories that no model saw"),
    "Empty": ("unreadable.empty", "paper_numbers.py unreadable()", "replies of all stores without any text"), "EmptyTail": ("unreadable.models, questions.0.left out", "paper_tex.py empty_tail()", "models that question 1 leaves out; more than half of their unreadable replies"),
    "WrongNumber": ("misled.0.number", "luck.py alarm()", "the one week without a cause in which it lies below 50; no model asked"), "WrongHeld": ("misled.0.held", "paper_numbers.py misled()", "those of them that hold back the group that the program found"),
    "WrongSaw": ("misled.0.saw", "paper_numbers.py misled(), seen()", "models that count for question 5 and had this number in their request: nothing held back before"), "WrongOther": ("misled.0.others", "paper_tex.py the_other()", "one file, chosen after the results were in"),
    "HeldBack": ("price.chance/plain.0", "luck_look.py price()", "all things of chance/plain, 28 models"), "FailedRest": ("price.chance/plain.1", "luck_look.py price()", "things of chance/plain that ran"), "FailedWithout": ("price.chance/plain.2", "luck_look.py price()", "the same weeks without any rule"),
    "EarlyStand": ("early.chance/plain.0", "luck_look.py lives()", "entries born in weeks 1 and 2"), "EarlyBorn": ("early.chance/plain.1", "luck_look.py lives()", "entries born in weeks 1 and 2 whose end is known"), "EarlyShare": ("early.chance/plain", "luck_look.py lives()", "entries, not models"), "EarlyTail": ("early.chance/plain.2", "luck_look.py lives()", "entries whose story broke off"),
    "EvidencePlainNone": ("evidence.chance.plain.800-1000.share", "paper_numbers.py evidence()", "description, weeks without a cause only, stories 1 and 2 without mirrors"), "EvidencePlainStrong": ("evidence.cause.plain.0-49.share", "paper_numbers.py evidence()", "description, weeks with a cause only"), "EvidenceCheckNone": ("evidence.chance.check.800-1000.share", "paper_numbers.py evidence()", "description, weeks without a cause only"), "EvidenceCheckStrong": ("evidence.cause.check.0-49.share", "paper_numbers.py evidence()", "description, weeks with a cause only"),
    "Asked": ("unreadable.asked", "paper_numbers.py unreadable()", "replies of all stores"), "Unreadable": ("unreadable.unreadable", "paper_numbers.py unreadable()", "replies of all stores"), "UnreadableShare": ("unreadable", "paper_numbers.py unreadable()", "replies of all stores"), "Fence": ("unreadable.fence", "paper_numbers.py opened()", "replies with only a line of ours too much"),
    "FirstAs": ("first.0", "paper_numbers.py with_the_first()", Q.format("chance/plain", 1)), "FirstWith": ("first.1", "paper_numbers.py with_the_first()", Q.format("chance/plain", 1)), "FirstFiles": ("first.2", "paper_numbers.py with_the_first()", Q.format("chance/plain", 1)), "FirstMoves": ("first", "paper_tex.py numbers()", "more or less than three points"),
    "Ours": ("ours.0", "luck.py without_ours()", "files, 28 models"), "OursAfter": ("ours.1", "luck.py untouched()", "files, 28 models"),
    "OffModels": ("on and off", "paper_numbers.py on_and_off()", "models asked with and without thinking"), "OnShare": ("on and off.*.with", "paper_numbers.py on_and_off()", "the same files both ways"), "OffShare": ("on and off.*.without", "paper_numbers.py on_and_off()", "the same files both ways"), "OffTail": ("on and off.*.left out, reported", "luck_look.py thinking()", "models that thought nevertheless, or of which it is not known"),
    "OnCheck": ("on and off, check.*.with", "paper_numbers.py on_and_off()", "chance/check, the same files both ways"), "OffCheck": ("on and off, check.*.without", "paper_numbers.py on_and_off()", "chance/check, the same files both ways"),
    "NoThinkPlain": ("points.qwen/qwen3-coder-next.chance/plain", "luck_look.py points()", "one model, description; it lacks more than one file in ten"), "NoThinkCheck": ("points.qwen/qwen3-coder-next.chance/check", "luck_look.py points()", "one model, description; it lacks more than one file in ten"),
    "OffBeside": ("on and off, on and off, check", "paper_tex.py less_without_thinking()", "words only, as OffEnd"), "OffEnd": ("on and off, on and off, check", "paper_tex.py less_without_thinking()", "words only: whether the line does less than half without thinking"), "OffMark": ("on and off.*.reported", "paper_tex.py numbers()", "words only: whether a name in the figure has a question mark"),
    "OldestShare": ("gpt.line.gpt-4o.chance/plain", "luck_look.py points()", "one model, description"), "NewestShare": ("gpt.line.gpt-6.2-sol.chance/plain", "luck_look.py points()", "one model, description"), "NewestAgain": ("gpt.again.gpt-6.2-sol.chance/plain", "luck_look.py points()", "one model, its second run, which answers the questions"),
    "ReadFiles": ("readers.files", "paper_numbers.py readers()", Q.format("chance/plain", 2)), "ReadWord": ("readers.word", "luck.py LUCK", Q.format("chance/plain", 2)), "ReadWordYes": ("readers.word yes", "luck.py eyes()", "at least one reader says yes"), "ReadSample": ("readers.sample", "luck.py to_read()", "drawn by lot"), "ReadSampleYes": ("readers.sample yes", "luck.py eyes()", "at least one reader says yes"), "ReadNot": ("readers.unread", "paper_numbers.py readers()", "never read"), "ReadRest": ("readers.rest", "luck.py highest_share()", "what an unread file counts"),
    "ReadFound": ("readers.found", "paper_numbers.py readers()", "what at least one reader found, without the allowance for unread files; mean over the same models"), "ReadShare": ("questions.1.numbers.0.middle", "luck.py named_chance()", Q.format("chance/plain", 2)),
    "LaterAll": ("our line.all.taken up", "luck.py our_line()", "all stores; on real numbers paper_tex.py compares it with LUCK-LOG.md"), "LaterMain": ("our line.*.taken up", "luck.py our_line()", "the 28 models; compared with LUCK-LOG.md"),
    "OpenAIEnd": ("there.luck-openai *", "luck.py files(), OLD", "files of OpenAI's own service; compared with LUCK-LOG.md"), "SevenBare": ("seventh untouched", "paper_numbers.py seventh()", "question 7 without the files that needed our line taken away"),
    "BareTail": ("questions.*.untouched.0.count", "luck.py eligible(), untouched()", "questions that then have fewer than 20 models"),
    "LowShare": ("points.*.chance/plain", "luck_look.py points(); paper_tex.py edges()", "the lowest of the models that count for question 1"), "HighShare": ("points.*.chance/plain", "luck_look.py points(); paper_tex.py edges()", "the highest of the models that count for question 1"),
    "Invented": ("invented", "paper_tex.py main()", "whether the numbers are invented"),
    "LeftChances": ("(not there: chances-left.txt)", "chances_left.py; paper_tex.py left_chances()", "simulation with the files that are there; what the replies say is invented"),
}  # fmt: skip
SENTENCES = {  # the sentences that paper_tex.py picks by the answer
    "Title": ("questions.0, questions.1, readers", "paper_tex.py title()", "picked by the answers"), "Abstract": ("questions.0 to questions.4", "paper_tex.py abstract()", "means only, without intervals"), "Do": ("questions.2 to questions.4", "paper_tex.py advice()", "advice only if question 5 carries it"),
    "Scope": ("on and off, on and off, check", "paper_tex.py less_without_thinking()", "models asked both ways; no verdict"),
    **{word: (f"questions.{at}.numbers", "luck.py questions(), answer(); paper_tex.py sentences()", SPREAD) for at, word in enumerate(("One", "Two", "Three", "Four", "Five", "Six"))}, "Seven": ("seventh", "luck.py seven()", "shown as it is, no line"),
    "Glance": ("arms.chance/plain, arms.chance/check", "paper_numbers.py everything(), luck.py Spread; paper_tex.py glance()", "means over the models that count for each of the two lines"),
    "Count": ("questions.0 to 5.numbers.0.count", "luck.py eligible(), Spread.count; paper_tex.py counted()", "models that count, the lowest and the highest number over the six questions"),
}  # fmt: skip


# --- the ledger ---------------------------------------------------------------------------------------------


def expected(claim: Claim) -> tuple[tuple[float, ...] | None, bool]:
    """The numbers that the source has, and whether its words still stand there."""
    found, there = claim.want() if callable(claim.want) else claim.want, True
    if claim.kind == R and found and callable(found[-1]):
        found, there = found[0], found[1]()
    return (tuple(map(float, found)), there) if found is not None else (None, there)


def ledger(tex: str, claims: list[Claim] = CLAIMS) -> tuple[list[dict[str, str]], list[str]]:
    """One line for every claim in every sentence, and what is wrong."""
    rows, wrong, seen, sources = [], [], defaultdict(list), {}
    for at, (section, said) in enumerate(plain(tex), 1):
        quiet = [found.span() for no in NO_CLAIM for found in re.finditer(no, said)]
        open_ = {found.span(): found[0] for found in NUMBER.finditer(said) if not any(a <= found.start() and found.end() <= b for a, b in quiet)}
        for number, claim in enumerate(claims):
            for found in re.finditer(claim.pattern, said):
                mine = [found.span(group) for group in range(1, found.re.groups + 1)]
                if not all(span in open_ for span in mine):  # a longer pattern has them already
                    continue
                numbers = tuple(value(open_.pop(span)) for span in mine)
                want, there = sources.setdefault(number, expected(claim))
                if not there:
                    wrong.append(f"{claim.source}: the words are gone that say: {found[0]}")
                if want is not None and any(abs(a - b) > 1e-9 for a, b in zip(numbers, want, strict=True)):
                    wrong.append(f"sentence {at}: {found[0]!r} has {numbers}, but {claim.source} has {want}")
                rows.append({"sentence": str(at), "section": section, "text": said, "claim": found[0], "kind": claim.kind, "source": claim.source, "scope": claim.scope, "checked": "same as the source" if want is not None else "by hand"})
                seen[number].append(str(at))
                rows[-1]["key"] = str(number)
        for name in re.findall(r"\\([A-Z]\w+)", said):
            kind = re.sub(r"^(?:Say|Show)", "", name)
            entry = SENTENCES.get(kind) if kind != name else MACROS.get(name)
            if entry is None:
                wrong.append(f"sentence {at}: \\{name} has no source")
                continue
            key, function, scope = entry
            rows.append({"sentence": str(at), "section": section, "text": said, "claim": f"\\{name}", "kind": "result", "source": f"numbers.json {key}; {function}", "scope": scope, "checked": "filled by the build", "key": name})
            seen[name].append(str(at))
        wrong += [f"sentence {at}: no source for {word!r} in: {said}" for word in open_.values()]
    for number, claim in enumerate(claims):
        if number not in seen:
            wrong.append(f"the text has no such claim any more: {claim.pattern}")
    for row in rows:
        key = row.pop("key")
        row["also in"] = " ".join(other for other in dict.fromkeys(seen[int(key) if key.isdigit() else key]) if other != row["sentence"])
    return rows, wrong


def main() -> None:
    rows, wrong = ledger(Path(sys.argv[1]).read_text(encoding="utf-8"), SHORT if Path(sys.argv[1]).name == "short.tex" else CLAIMS)
    if wrong:
        raise SystemExit("\n".join(wrong))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with (out / "claim-ledger.csv").open("w", encoding="utf-8", newline="") as lines:
        writer = csv.DictWriter(lines, ["sentence", "section", "claim", "kind", "source", "scope", "checked", "also in", "text"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    kinds = {kind: sum(row["kind"] == kind for row in rows) for kind in ("design", "record", "others", "result")}
    print(f"{len(rows)} claims in {len({row['sentence'] for row in rows})} sentences: " + ", ".join(f"{many} {kind}" for kind, many in kinds.items()))


if __name__ == "__main__":
    main()
