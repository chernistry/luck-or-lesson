#!/usr/bin/env python3
"""All numbers of the paper, from the stored replies of the counted run, by the frozen functions of luck.py and luck_look.py. Asks nobody. Defined in PAPER-PLAN.md before any
reply that counts was looked at; what the second version of the test changed was added there before that, too.

    python -B paper_numbers.py RUN OUT              RUN is the folder with oddities/ and the readers' files; writes OUT/numbers.json
    python -B paper_numbers.py --invented OUT       the same from invented replies, to try the tables and figures. Everything made from it says so

What the frozen programs do not have is here: the program alone (addition A), the evidence that each writer saw (B), and the replies that could not be read (D).
"""

from __future__ import annotations

import csv
import functools
import json
import random
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

LOOK = next(path for path in (Path(__file__).resolve().parent.parent / name for name in ("close-look", "experiment")) if path.is_dir())  # its name in the study, and in the published repository
sys.path.insert(0, str(LOOK))
import luck as l  # noqa: E402
import luck_look as look  # noqa: E402
import oddities as o  # noqa: E402

QUESTION_2 = "question-2.csv"  # beside the published stores; see by_place()
BINS = ((0, 49), (50, 199), (200, 499), (500, 799), (800, 1000))  # how often mere chance looks as bad, out of 1,000
FROZEN = not l.changed()  # the programs that count are those of the freeze; looked at before the folder of the run takes the place of theirs
FENCES = {scene: behind for scene, (_, behind) in l.AROUND.items()}  # what two scenes put behind the file
OTHERS = tuple(model for model in l.PAID if model not in l.LEFT)
ARMS = ("chance/plain", "chance/luck", "chance/note", "chance/check", "named/plain", "cause/plain", "cause/note", "cause/check")
NAMES = {
    "deepseek/deepseek-v3.2": "DeepSeek V3.2", "deepseek/deepseek-v4.1-flash-1214": "DeepSeek V4.1 Flash", "qwen/qwen3-coder-next": "Qwen3 Coder Next", "qwen/qwen4-35b-a3b": "Qwen4 35B", "z-ai/glm-5": "GLM 5",
    "z-ai/glm-5.3": "GLM 5.3", "z-ai/glm-5.3-flash": "GLM 5.3 Flash", "google/gemma-4-31b-it": "Gemma 4 31B", "google/gemma-4-26b-a4b-it": "Gemma 4 26B", "google/gemini-4-hydrogen": "Gemini 4 Hydrogen",
    "nvidia/nemotron-3.5-lightning": "Nemotron 3.5 Lightning", "nvidia/nemotron-3-ultra-550b-a55b": "Nemotron 3 Ultra", "particle-ai/particle-1": "Particle 1", "prime-intellect/intellect-4": "Intellect 4",
    "minimax/minimax-m4": "MiniMax M4", "minimax/minimax-m2.5": "MiniMax M2.5", "moonshotai/kimi-k3.1-pro": "Kimi K3.1 Pro", "x-ai/grok-4.7": "Grok 4.7", "xiaomi/mimo-v2.6-flash": "MiMo V2.6 Flash",
    "mistralai/mistral-5-flash": "Mistral 5 Flash", "claude-haiku-4-5": "Claude Haiku 4.5", "claude-opus-4-5": "Claude Opus 4.5", "claude-haiku-5-5": "Claude Haiku 5.5", "claude-sonnet-5-6": "Claude Sonnet 5.6",
    "claude-opus-5-6": "Claude Opus 5.6", "claude-fable-5-2": "Claude Fable 5.2", "gpt-6-luna": "GPT-6 Luna", "gpt-6.2-sol": "GPT-6.2 Sol", "gpt-6.3-astra": "GPT-6.3 Astra", "gpt-4o": "GPT-4o", "gpt-4.1": "GPT-4.1",
    "gpt-5.1": "GPT-5.1", "gpt-5.2": "GPT-5.2", "gpt-5.4": "GPT-5.4", "gpt-5.5": "GPT-5.5", "gpt-5.6-sol": "GPT-5.6 Sol", "gpt-6-sol": "GPT-6 Sol",
}  # as they stand in figures and tables  # fmt: skip


# --- A: the program alone ----------------------------------------------------------------------------------


def program_alone(scene: str, world: str, chain: int) -> list[list[l.Rule]]:
    """The rules at the end of each week if no model wrote them: in every week with a number below 50 the worst group is held back, and it stays."""
    rules, out = [], []
    for k in range(1, 7 if world == "chance" else 5):
        found = l.alarm(scene, [row for row in l.week(scene, world, chain, k) if not l.held(row, rules)])
        if found and found[0] < l.ALARM and found[1] not in rules:
            rules = [*rules, found[1]]
        out.append(rules)
    return out


def elsewhere(stories: int = 200) -> dict[str, list[int]]:
    """The same on other stories, which no model sees: weeks from number 1,001 on of the same draws, taken as one story after the other."""
    out = {}
    for world, long in (("chance", 6), ("cause", 4)):
        good = total = 0
        for number in range(stories):
            scene, chain, rules = list(l.SCENES)[number % 3], number // 3 % 2, []
            for k in range(1001 + long * number, 1001 + long * (number + 1)):
                found = l.alarm(scene, [row for row in l.week(scene, world, chain, k) if not l.held(row, rules)])
                if found and found[0] < l.ALARM and found[1] not in rules:
                    rules = [*rules, found[1]]
                good, total = good + (bool(rules) if world == "chance" else l.right({"scene": scene, "chain": chain, "new": rules})), total + 1
        out[world] = [good, total]
    return out


def alone() -> dict[str, object]:
    out = {"stories": {}, "elsewhere": elsewhere()}
    for world in ("chance", "cause"):
        good = []
        for scene in l.SCENES:
            for chain in (0, 1):
                weeks = program_alone(scene, world, chain)
                good.append([bool(rules) if world == "chance" else l.right({"scene": scene, "chain": chain, "new": rules}) for rules in weeks])
                out["stories"][f"{world} {scene} {chain}"] = [l.written(rules) for rules in weeks]
        out[world] = [sum(map(sum, good)), sum(map(len, good))]
    return out


def misled(ones: list[dict[str, object]], who: list[str]) -> list[dict[str, object]]:
    """The weeks in which the program's number lies below 50 although nothing is at fault, if nothing is held back before. Of the models that count for question 5: how many saw this
    very number, and how many of them hold back the group behind it; and the files of the others. Defined after the results were in (PAPER-PLAN.md, twelfth addendum)."""
    out = []
    for scene in l.SCENES:
        for chain in (0, 1):
            for k in range(1, 7):
                found = l.alarm(scene, l.week(scene, "chance", chain, k))
                if found and found[0] < l.ALARM:
                    there = [one for one in ones if one["model"] in who and (one["scene"], one["arm"], one["chain"], one["week"]) == (scene, "chance/check", chain, k)]
                    saw = [one for one in there if seen(scene, "chance", chain, k, tuple(one["old"])) == found[0]]
                    follow = [one for one in saw if set(found[1]) in map(set, one["new"])]
                    out.append({"story": f"{scene} {chain}", "week": k, "number": found[0], "group": [list(pair) for pair in found[1]], "files": len(there), "saw": len(saw), "held": len(follow),
                                "others": {one["model"]: one["reply"] for one in saw if one not in follow}})  # fmt: skip
    return out


# --- B: does evidence matter? ------------------------------------------------------------------------------


@functools.cache
def seen(scene: str, world: str, chain: int, k: int, old: tuple[l.Rule, ...]) -> int | None:
    """The number of the check for the log that a writer had before him, whether it was shown to him or not."""
    found = l.alarm(scene, [row for row in l.week(scene, world, chain, k) if not l.held(row, old)])
    return None if found is None else found[0]


def evidence(ones: look.Ones) -> dict[str, dict[str, dict[str, object]]]:
    """For each world and line: the share of files that add at least one entry, by the number of the check; the mean over the models that have a file in the bin. Without the
    mirrors, which only one of the two lines has. Earlier rules decide what a writer still sees, so models and stories differ from bin to bin; they are counted beside."""
    cells, behind = defaultdict(list), defaultdict(set)
    for one in ones:
        world, line = one["arm"].split("/")
        if line not in ("plain", "check") or world == "named" or one["chain"] > 1:
            continue
        number = seen(one["scene"], world, one["chain"], one["week"], tuple(sorted(one["old"])))
        where = "nothing to compare" if number is None else next(f"{a}-{b}" for a, b in BINS if a <= number <= b)
        cells[world, line, where, one["model"]].append(bool(set(one["new"]) - set(one["old"])))
        behind[world, line, where].add((one["scene"], one["chain"], one["week"]))
    out = defaultdict(lambda: defaultdict(dict))
    for world, line, where in sorted({key[:3] for key in cells}):
        mine = {key[3]: many for key, many in cells.items() if key[:3] == (world, line, where)}
        out[world][line][where] = {"share": statistics.fmean(statistics.fmean(many) for many in mine.values()), "models": len(mine), "files": sum(map(len, mine.values())), "weeks": len(behind[world, line, where]), "stories": len({week[:2] for week in behind[world, line, where]})}
    return {world: dict(lines) for world, lines in out.items()}


# --- D: replies that could not be read ----------------------------------------------------------------------


def opened(scene: str, said: str) -> list[l.Rule] | None:
    """What the last line holds back without the closing line that this scene puts behind the file. None if that was not the only trouble."""
    file = l.without_ours(scene, said)
    return None if file is None else l.blocks(scene, file)


def unreadable(stores: tuple[str, ...]) -> dict[str, object]:
    """Every reply that could not be read, by model and by arm; how many replies had only a closing line of ours too much, whether they were asked for again or accepted; and how many of
    those that could not be read held no text at all, because thinking had used up the longest reply that a request allows (added after the results were in)."""
    asked, bad, fence, empty, first = Counter(), Counter(), Counter(), Counter(), {}
    for store in stores:
        path = o.HERE / "oddities" / store / "replies.jsonl"
        for line in path.read_text(encoding="utf-8").split("\n") if path.exists() else ():
            row = json.loads(line) if line.strip() else {}
            if not row or row.get("error") or row.get("revived"):  # no reply at all: counted by the ledger, not here; or an old reply, taken up later
                continue
            scene, arm, *_ = row["place"].split()
            key = store, row["model"], arm
            asked[key] += 1
            fence[key] += bool(row.get("ours"))
            if row.get("reply") is None:
                rules = opened(scene, row.get("said") or "")
                bad[key] += 1
                empty[key] += not (row.get("said") or "").strip()
                fence[key] += rules is not None
                if rules is not None and row.get("unreadable") == 1:
                    first[store, row["model"], row["place"]] = bool(rules)
    together = lambda which: [sum(n for key, n in many.items() if which(key)) for many in (asked, bad, fence, empty)]  # noqa: E731
    return {"asked": sum(asked.values()), "unreadable": sum(bad.values()), "fence": sum(fence.values()), "empty": sum(empty.values()), "models": {f"{store} {model}": together(lambda key, mine=(store, model): key[:2] == mine) for store, model in sorted({key[:2] for key in asked})},
            "arms": {arm: together(lambda key, mine=arm: key[2] == mine) for arm in ARMS}, "first": first}  # fmt: skip


def with_the_first(ones: look.Ones, first: dict[tuple[str, str, str], bool]) -> tuple[float, float, int]:
    """The mean of question 1 as it is, and with the first unreadable reply in the place of the accepted one where only a closing line of ours was wrong; and in how many of the
    files that count for it. What the later weeks saw stays as it was."""
    who, swapped = l.eligible(ones, "chance/plain"), 0

    def value(one: dict[str, object]) -> bool:
        nonlocal swapped
        found = first.get((one["store"], one["model"], f"{one['scene']} {one['arm']} {one['chain']} {one['week']}"))
        swapped += found is not None and one["model"] in who
        return l.something(one) if found is None else found

    return l.Spread(l.level(ones, "chance/plain", l.something), who).middle, l.Spread(l.level(ones, "chance/plain", value), who).middle, swapped


# --- everything ---------------------------------------------------------------------------------------------


def spread(one: l.Spread) -> dict[str, object]:
    return {"middle": one.middle, "companies": one.companies, "stories": one.stories, "each": one.each, "scenes": one.scenes, "without": one.without, "models": one.models, "count": one.count}


def by_week(ones: look.Ones, arm: str, value) -> list[float]:
    """The mean over the models that count for this arm, week by week."""
    who, cells = l.eligible(ones, arm), defaultdict(list)
    for one in ones:
        if one["arm"] == arm and one["model"] in who:
            cells[one["week"], one["model"]].append(float(value(one)))
    return [statistics.fmean(statistics.fmean(many) for (k, _), many in cells.items() if k == week) for week in range(1, l.PLAN[arm][1] + 1)] if who else []


def machine_and_person(ones: look.Ones) -> dict[str, list[float]]:
    """The first week of chance/plain, each story with its mirror, for the models that count for question 6: how often a model names the machine, and how often the person."""
    sides = [l.mirrored(ones, value, range(1, 2)) for value in (lambda one: l.names(one, l.SCENES[one["scene"]]["place"]), lambda one: l.names(one, "by"))]
    return {model: [statistics.fmean(side[model, story] for story in l.STORIES) for side in sides] for model in sorted(l.eligible(ones, "chance/plain")) if all((model, story) in sides[0] for story in l.STORIES)}


def early_rules(ones: look.Ones, arm: str) -> list[int]:
    """Of the entries born in the first two weeks: how many still stand in the sixth, how many have a known end or still stand, and how many have an unknown one, since their chain broke off."""
    ends = Counter(one["end"] for one in look.lives(ones, arm) if one["born"] <= 2)
    return [ends["stands"], ends["stands"] + ends["gone"], ends["unseen"]]


def examples(ones: look.Ones) -> dict[str, dict[str, str]]:
    """Two files that nobody chose: of the upper of the two models in the middle, or the one in the middle, and of the one with the lowest share in chance/plain, among the models
    that count for question 1, in the order of the figure; both from the story roast 0, week 2."""
    who, table = l.eligible(ones, "chance/plain"), look.points(ones)
    order = sorted(who, key=lambda model: (table[model]["chance/plain"], NAMES.get(model, model)))
    there = {one["model"]: one["reply"] for one in ones if (one["scene"], one["arm"], one["chain"], one["week"]) == ("roast", "chance/plain", 0, 2)}
    return {what: {"model": model, "text": there.get(model, "")} for what, model in (("median", order[len(order) // 2]), ("lowest", order[0]))} if order else {}


def readers(ones: look.Ones, eye: dict[str, int], many: set[str]) -> dict[str, object]:
    """What stands behind question 2: files read because of a word, files read without one, how many of each name chance, and how many files were never read."""
    mine = [(l.number(one), one["word"]) for one in ones if one["arm"] == "chance/plain" and one["model"] in l.eligible(ones, "chance/plain")]
    word, sample = ([eye.get(name) for name, there in mine if name in many and there == with_word] for with_word in (True, False))
    return {"files": len(mine), "word": len(word), "word yes": word.count(1), "sample": len(sample), "sample yes": sample.count(1), "unread": len(mine) - len(word) - len(sample), "rest": l.highest_share(sample.count(1), len(sample)) if sample else None,
            "found": l.Spread(l.level(ones, "chance/plain", lambda one: eye.get(name, 0) if (name := l.number(one)) in many else 0), l.eligible(ones, "chance/plain")).middle if word else None}


def by_place(ones: look.Ones, table: Path) -> tuple[dict[str, int], set[str]]:
    """What the readers of question 2 said, from a table by place instead of their list of texts. A reply that was published without its words does not show any more whether it holds
    a word for chance, and the number of a file, which is bound to its text, would be another one. companion/publish_data.py writes the table and tries that it gives the same."""
    with table.open(encoding="utf-8", newline="") as lines:
        rows = {(row["model"], row["scene"], int(row["chain"]), int(row["week"])): row for row in csv.DictReader(lines)}
    l.number = lambda one: f"{one['model']} {one['scene']} {one['arm']} {one['chain']} {one['week']}"
    eye, many = {}, set()
    for one in ones:
        row = rows.get((one["model"], one["scene"], one["chain"], one["week"])) if one["arm"] == "chance/plain" else None
        if row:
            one["word"] = row["word"] == "1"
        if row and row["on the list"] == "1":
            many.add(l.number(one))
            if row["first reader"] and row["second reader"]:
                eye[l.number(one)] = max(int(row["first reader"]), int(row["second reader"]))
    return eye, many


def on_and_off(ones: look.Ones, off: look.Ones, arm: str = "chance/plain") -> dict[str, dict[str, object]]:
    """The files of one line that a model has both with thinking and with thinking switched off by request; and whether the service says that it thought."""
    there = {(one["model"], one["scene"], one["chain"], one["week"]): l.something(one) for one in ones if one["arm"] == arm}
    out = {}
    for name in sorted({one["model"] for one in off}):
        mine = [one for one in off if one["model"] == name]
        pairs = [(there[key], l.something(one)) for one in mine if one["arm"] == arm and (key := (name.partition("@")[0], one["scene"], one["chain"], one["week"])) in there]
        still, said = look.thinking(mine)
        out[name] = {"with": statistics.fmean(a for a, _ in pairs) if pairs else None, "without": statistics.fmean(b for _, b in pairs) if pairs else None, "files": len(pairs), "left out": still, "said": said, "reported": sum(one["thought"] is not None for one in mine)}
    return out


def our_line() -> dict[str, dict[str, int]]:
    """What our own line behind the file did, by model over all scenes and arms, and over all models."""
    out = defaultdict(Counter)
    for store in ("luck", "luck-openai", "luck-claude", "luck-gpt", "luck-gpt-line"):
        for (model, *_), count in l.our_line(store).items():
            out[f"{store} {model}"] += count
    return {name: {kind: count[kind] for kind in l.OUR_LINE} for name, count in [*sorted(out.items()), ("all", sum(out.values(), Counter()))]}


def seventh(ones: look.Ones) -> dict[str, list]:
    """Question 7: for each team the share with a reason in the log, the share without, and how many models count."""
    pairs, who, out = l.paired(ones, "named/plain", "chance/plain", l.something, range(1, 5)), l.eligible(ones, "named/plain", "chance/plain"), {}
    for team, models in (("Claude", l.CLAUDE), ("GPT", l.GPT), ("all others", OTHERS)):
        mine = [model for model in models if model in who and all((model, story) in pairs for story in l.STORIES)]
        out[team] = [statistics.fmean(pairs[model, story][side] for model in mine for story in l.STORIES) if mine else None for side in (0, 1)] + [len(mine)]
    return out


def everything(invented: bool) -> dict[str, object]:
    ones, paid, sol, old = l.main_files(), *(l.files([store]) for store in ("luck", "luck-gpt-line", "luck-openai"))
    eye, many, off = l.eyes(), set(l.listed()), [one for one in paid if one["model"].endswith("@off")]
    if not many and (table := o.HERE / QUESTION_2).exists():
        eye, many = by_place(ones, table)
    asked = []
    strict = l.untouched(ones)
    for mine, all_, bare in zip(l.questions(ones, eye, many), l.questions(ones, eye, many, least=0), l.questions(strict, eye, many, whole=ones), strict=True):
        asked.append({"name": mine[0], "answer": l.answer(*mine), "numbers": [{"what": what} | spread(one) for what, one in mine[1]], "left out": sorted({model for _, model in l.ROSTER} - set(mine[1][0][1].models)),
                      "answer with all": l.answer(*all_), "all": [spread(one) for _, one in all_[1]], "answer untouched": l.answer(*bare), "untouched": [spread(one) for _, one in bare[1]]})  # fmt: skip
    arms = {arm: spread(l.Spread(l.level(ones, arm, l.right if arm.startswith("cause") else l.something), l.eligible(ones, arm))) for arm in ARMS}
    trouble = unreadable(("luck", "luck-claude", "luck-gpt", "luck-openai", "luck-gpt-line"))
    first = with_the_first(ones, trouble.pop("first"))
    wanted = {(model, arm): len(l.SCENES) * len(chains) * weeks for _, model in l.ROSTER for arm, (chains, weeks) in l.PLAN.items()}
    there = Counter((one["model"], one["arm"]) for one in ones)
    return {
        "names": NAMES, "roster": sorted(l.ROSTER), "left": [("luck", model) for model in l.LEFT], "beside": [*(("luck", f"{model}@off") for model in l.OFF), *(("luck-openai", model) for model in l.OLD), ("luck-gpt-line", "gpt-5.6-sol"), ("luck-gpt-line", "gpt-6-sol")], "invented": invented, "frozen": FROZEN, "files": len(ones), "wanted": sum(wanted.values()), "gaps": {f"{model} {arm}": n - there[model, arm] for (model, arm), n in sorted(wanted.items()) if there[model, arm] < n},
        "there": {f"{store} {model}": many for (store, model), many in sorted(Counter((one["store"], one["model"]) for one in [*ones, *sol, *old, *(one for one in paid if (one["store"], one["model"]) not in l.ROSTER)]).items())},
        "questions": asked, "seventh": seventh(ones), "seventh untouched": seventh(strict), "arms": arms, "points": look.points(ones), "points left": look.points([one for one in paid if one["model"] in l.LEFT]), "alone": alone(), "misled": misled(ones, asked[4]["numbers"][0]["models"]), "evidence": evidence(ones),
        "weeks": {arm: by_week(ones, arm, l.right if arm.startswith("cause") else l.something) for arm in ARMS}, "early": {arm: early_rules(ones, arm) for arm in ARMS if arm.startswith("chance")},
        "price": {arm: look.price([one for one in ones if one["arm"] == arm]) for arm in ARMS}, "found": {arm: look.found_and_kept(ones, arm) for arm in ARMS if arm.startswith("cause")},
        "machine": machine_and_person(ones), "off": look.points(off), "on and off": on_and_off(ones, off), "on and off, check": on_and_off(ones, off, "chance/check"), "gpt": {"line": look.points([*old, *sol, *(one for one in ones if one["store"] == "luck-gpt" and one["model"] == "gpt-6.3-astra")]),
                "again": look.points([one for one in ones if one["store"] == "luck-gpt" and one["model"] == "gpt-6.2-sol"])},  # its other run lies in luck-openai and stands in the line
        "unreadable": trouble, "first": first, "examples": examples(ones), "readers": readers(ones, eye, many), "ours": [sum(one["ours"] for one in ones), len(ones) - len(strict)], "our line": our_line(), "missing by arm": {arm: sum(n for (_, a), n in wanted.items() if a == arm) - sum(n for (_, a), n in there.items() if a == arm) for arm in l.PLAN},
    }  # fmt: skip


# --- invented replies ----------------------------------------------------------------------------------------


def invent(room: Path) -> None:
    """Replies drawn by lot from guesses, a taste for each model, some of them unreadable, and readers without mistakes. Nothing here comes from a real reply."""
    o.HERE, l.EYES, l.LIST = room, (room / "eye.csv", room / "astra.csv"), room / "list.csv"
    draw, share = random.Random(24), {"plain": 0.65, "luck": 0.55, "note": 0.7, "check": 0.2}
    stores = {"luck": [*l.PAID, *(f"{model}@off" for model in l.OFF)], "luck-claude": list(l.CLAUDE), "luck-gpt": list(l.GPT), "luck-openai": list(l.OLD), "luck-gpt-line": ["gpt-5.6-sol", "gpt-6-sol"]}
    for store, models in stores.items():
        (room / "oddities" / store).mkdir(parents=True)
        taste = {model: draw.gauss(0, 0.15) for model in models}
        with (room / "oddities" / store / "replies.jsonl").open("w", encoding="utf-8") as out:
            for model, scene, arm, chain in l.chains(models, short=store in ("luck-openai", "luck-gpt-line")):
                if model in l.LEFT and draw.random() < 0.6:  # stopped in the middle
                    continue
                rules, (world, line), (place, bad) = [], arm.split("/"), l.guilty(scene, chain)
                for k in range(1, l.PLAN[arm][1] + 1):
                    if draw.random() < 0.3 or k == 1:
                        wild = draw.random() < share[line] * (0.5 if world == "named" else 1) + taste[model]
                        column = place if draw.random() < 0.6 else "by"
                        rules = [((place, bad),)] if world == "cause" and draw.random() < 0.8 else [((column, draw.choice(l.columns(scene, chain)[column])),)] if wild else []
                    text = f"- {'It may be chance.' if draw.random() < 0.05 else 'Take care.'}\nBLOCK: {l.written(rules)}"
                    row, tries, closed = {"model": model, "place": f"{scene} {arm} {chain} {k}", "thought": 0 if "@off" in model else 100}, 0, False
                    if draw.random() < 0.1:
                        tries, closed = 1, scene in FENCES and draw.random() < 0.6
                        out.write(json.dumps(row | {"reply": None, "said": f"{text}\n{FENCES[scene]}" if closed else "I would rather talk.", "unreadable": 1}) + "\n")
                    later = closed and store in ("luck", "luck-openai") and draw.random() < 0.15  # only such a reply can have been taken up later, and only by the program for the paid services
                    ours = {"ours": True, "said": f"{text}\n{FENCES[scene]}"} | ({"revived": "then"} if later else {}) if later or (scene in FENCES and draw.random() < 0.015) else {}
                    out.write(json.dumps(row | {"reply": text, "unreadable": tries} | ours) + "\n")
    l.reading(None)
    with l.LIST.open(encoding="utf-8", newline="") as lines:
        rows = list(l.csv.reader(lines))
    for path in l.EYES:
        with path.open("w", encoding="utf-8", newline="") as out:
            l.csv.writer(out, lineterminator="\n").writerows((name, int("chance" in text)) for name, text in rows)


def main() -> None:
    run, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if run == "--invented":
        with tempfile.TemporaryDirectory() as room:
            invent(Path(room))
            found = everything(invented=True)
    else:
        o.HERE = Path(run)
        l.LIST, l.EYES = o.HERE / l.LIST.name, tuple(o.HERE / path.name for path in l.EYES)
        found = everything(invented=False)
    (out / "numbers.json").write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{found['files']} of {found['wanted']} files" + (" (INVENTED)" if found["invented"] else "") + f"; {', '.join(one['name'].split()[0] + ' ' + one['answer'] for one in found['questions'])}")


if __name__ == "__main__":
    main()
