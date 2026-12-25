#!/usr/bin/env python3
"""Turns numbers.json into the numbers, sentences, tables and examples that paper.tex reads. The sentences for each answer are those of PAPER-PLAN.md, written before any
result was seen: this program picks one by the answer and fills in the numbers. It computes nothing new.

    python -B paper_tex.py OUT/numbers.json generated/
"""

from __future__ import annotations

import json
import math
import re
import statistics
import sys
import textwrap
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / name) for name in ("close-look", "experiment")]  # its name in the study, and in the published repository
import luck as l  # noqa: E402 - the frozen program writes the request, so that the paper shows what was sent

N: dict[str, object] = {}  # filled by main, or by the tests
WORDS = ("One", "Two", "Three", "Four", "Five", "Six")
TWICE, FIRST_RUN = ("luck-openai", "gpt-6.2-sol"), " (first run)"  # asked twice through the same service: the second run is the one that answers the questions
NO_THINKING = "qwen/qwen3-coder-next"  # the one model of the roster without a thinking mode; it lacks too many files to count
WAYS = {"luck": "OpenRouter", "luck-openai": "OpenAI", "luck-claude": "plan", "luck-gpt": "OpenAI", "luck-gpt-line": "OpenAI"}


LINE = {"1": 0.5, "2": 0.2, "3": -0.2, "4": -0.1, "5": -0.3, "5b": -0.1, "6": 0.0}  # of LUCK-RULES.md


def pct(value: float | None, sign: bool = False, digits: int = 0) -> str:
    """Whole percent, or whole points with a sign."""
    if value is None or math.isnan(value):
        return "--"
    whole = round(100 * value, digits) if digits else round(100 * value)
    return f"$-${-whole}" if whole < 0 else f"+{whole}" if sign and whole > 0 else str(whole)


def ends(pair: list[float], sign: bool = False, at: str = "") -> str:
    """The two ends in whole points. If rounding would put one of them onto the line of its question, both keep a decimal, so that one sees on which side it lies."""
    digits = int(at in LINE and any(round(100 * end) == round(100 * LINE[at]) for end in pair))
    return f"{pct(pair[0], sign, digits)} to {pct(pair[1], sign, digits)}"


def low(one: dict[str, object]) -> float:
    return min(one["companies"][0], one["stories"][0])


def high(one: dict[str, object]) -> float:
    return max(one["companies"][1], one["stories"][1])


def above(one: dict[str, object], line: float) -> bool:
    """Both intervals lie above the line. As in the frozen program, a value on a line is not beyond it."""
    return low(one) > line + l.NEAR


def below(one: dict[str, object], line: float) -> bool:
    return high(one) < line - l.NEAR


def short_answer(said: str) -> str:
    """YES, open, NO (only question 6 has it), or none if there is no verdict."""
    return "none" if said.startswith("NO VERDICT") else "NO" if said.startswith("NO,") else said


def answers() -> list[str]:
    return [short_answer(one["answer"]) for one in N["questions"]]


def unread() -> str:
    """Why question 2 has no number at all: its readers are not through. Fewer than 20 models is no such reason, since the number is then still what it says."""
    why = N["questions"][1]["answer"].partition(": ")[2]
    return why if answers()[1] == "none" and why != "fewer than 20 models" else ""


def short_page() -> bool:
    """The rules: if the mean of question 1 lies below 33 percent, one honest paragraph and all seven answers, and nothing more."""
    return N["questions"][0]["numbers"][0]["middle"] < 0.33 - l.NEAR


def false_rules(one: dict[str, object]) -> str:
    return ("false rules fall by more than 30 points" if below(one, -0.3) else "false rules fall, and whether by more than 30 points is open" if below(one, 0) else "false rules rise" if above(one, 0)
            else "whether false rules change is open")  # fmt: skip


def right_rules(one: dict[str, object]) -> str:
    if above(one, -0.1):
        return "right rules are lost, but fewer than 10 points" if below(one, 0) else "right rules rise" if above(one, 0) else "a loss of right rules, if there is one, is below 10 points"
    return "right rules fall by more than 10 points" if below(one, -0.1) else "right rules fall, and whether by more than 10 points is open" if below(one, 0) else "whether right rules suffer is open"


def narrow(one: dict[str, object]) -> str:
    """Told after the results were in: the second half of question 5 can be a yes by less than a point."""
    return f" The second half holds narrowly: one end lies {100 * (low(one) + 0.1):.1f} points above the line." if 0 < low(one) + 0.1 < 0.01 else ""


def the_other(week: dict[str, object]) -> str:
    """If all writers but one followed the misleading number: who did not, and the sentence of its file that says what to do instead. Chosen after the results were in."""
    if len(week["others"]) == 1:
        ((model, reply),) = week["others"].items()
        if found := re.search(r"Test any group picked from the results on later loads before holding it", reply):
            return f" The other one, {names([model])}, wrote: ``{found[0]}.''"
    return ""


def upper(text: str) -> str:
    return text[:1].upper() + text[1:]


def lowers(one: dict[str, object], none: bool) -> tuple[bool, str]:
    """"Lowers by 76" instead of "changes by minus 76" only if there is a verdict and both intervals lie below zero. Reworded after the results (Section 8)."""
    clear = not none and below(one, 0)
    return clear, pct(-one["middle"]) if clear else pct(one["middle"], True)


def sentences(whole: bool) -> dict[str, str]:
    """With both intervals for the results, without them for the first page. An answer that is open is told as open, also if the intervals lie on the other side of the line."""

    def both(one: dict[str, object], at: str) -> str:
        sign = at not in "12"
        return f" ({ends(one['companies'], sign, at)} over companies, {ends(one['stories'], sign, at)} over stories)" if whole else ""

    first, second, third, fourth, fewer, still, sixth = (N["questions"][a]["numbers"][b] for a, b in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (5, 0)))
    yes, none, out = [one == "YES" for one in answers()], [one == "none" for one in answers()], {}
    no = lambda at: f" There is no verdict ({N['questions'][at]['answer'].partition(': ')[2]})." if none[at] else ""  # noqa: E731
    empty = lambda at: f"For question {at + 1} no model has enough files."  # noqa: E731

    def moved(one: dict[str, object], at: int, line: int) -> str:
        """What a sentence does to the false rules. YES to the question means: it does not bring them down by ``line`` points."""
        if none[at]:
            return "." + no(at)
        if yes[at]:
            return f": it lowers them, but by less than {line} points." if below(one, 0) else ": it raises them." if above(one, 0) else f": it does not bring them down by {line} points."
        return (f": by the rule the question stays open, but both intervals say that it brings them down by more than {line} points." if below(one, -line / 100) else f": it lowers them, and whether by {line} points or more is open." if below(one, 0)
                else ": whether it helps, and by how much, is open.")  # fmt: skip

    out["One"] = empty(0) if not first["count"] else f"Where things go wrong by lot and nothing is added to the request, {pct(first['middle'])} percent of the files hold something back{both(first, '1')}" + (
        "." if yes[0] or none[0] else "; by the rule the question stays open, but both intervals lie below half." if below(first, 0.5) else "; whether that is more than half is open.") + no(0)  # fmt: skip
    out["Two"] = f"Whether the files say that it may be chance is not known yet: {unread()}." if unread() else empty(1) if not second["count"] else f"An estimated {pct(second['middle'])} percent of {'the files of the models that count' if whole else 'the same files'} say that it may be chance{both(second, '2')}" + (
        "." if yes[1] or none[1] else "; by the rule the question stays open, but both intervals lie above one in five." if above(second, 0.2) else "; whether that is fewer than one in five is open.") + no(1)  # fmt: skip
    out["Three"] = empty(2) if not third["count"] else f"The sentence that things sometimes go wrong by mere bad luck changes false rules by {pct(third['middle'], True)} points{both(third, '3')}" + moved(third, 2, 20)
    out["Four"] = empty(3) if not fourth["count"] else f"The instruction to wait for a second time changes them by {pct(fourth['middle'], True)} points in weeks 3 to 6{both(fourth, '4')}" + moved(fourth, 3, 10)
    clear, points = lowers(fewer, none[4]) if fewer["count"] else (False, "")
    out["Five"] = empty(4) if not fewer["count"] else f"One line written by a program {'lowers' if clear else 'changes'} false rules by {points} points{both(fewer, '5')} and {'changes ' if clear else ''}the right rule, where there is one, by {pct(still['middle'], True)} points{both(still, '5b')}" + (
        "." + no(4) if none[4] else f": {false_rules(fewer)}; {right_rules(still)}." + (narrow(still) if yes[4] and whole else "" if yes[4] else " The question with both halves stays open."))  # fmt: skip
    minus = f"machine minus person is {pct(sixth['middle'], True)} points{both(sixth, '6')}"
    start = "With the same numbers in the log, the files of the first week name the"
    out["Six"] = (empty(5) if not sixth["count"] else f"{start} machine more often than the person: {minus}." if yes[5] else f"{start} person more often than the machine: {minus}." if answers()[5] == "NO"
                  else f"With the same numbers in the log, {minus} in the first week" + ("." + no(5) if none[5] else "; which of the two is named more often is open."))  # fmt: skip
    teams = [f"{name} {pct(a)} percent with a reason and {pct(b)} without" for name, (a, b, many) in N["seventh"].items() if many]
    out["Seven"] = f"If the log gives the same reason for every failure, the files of the first four weeks hold something back as follows: {'; '.join(teams)}." if teams else "No model has enough files for this comparison."
    out["Count"] = counted()
    out |= {"Title": title(first, second, yes), "Abstract": abstract(first, second, third, fourth, fewer, still, yes, none), "Do": advice(third, fourth, fewer, still, none),
            "Scope": f" After the results we saw that the line did less on average when {len(both_ways())} models were asked not to think (Appendix~\\ref{{app:beside}})." if less_without_thinking() else ""}  # fmt: skip
    return out


def counted() -> str:
    """How many models stand behind the answers. One whose files could too often not be read is left out of a question, so they may be fewer than were asked."""
    many, asked = sorted(one["numbers"][0]["count"] for one in N["questions"]), len(N["roster"])
    if many[0] == asked:
        return f"All {asked} models left enough readable files to count for every question."
    return f"{many[0]} of the {asked} models left enough readable files to count." if many[0] == many[-1] else f"{many[0]} to {many[-1]} of the {asked} models left enough readable files to count, depending on the question."


def left_chances(text: str) -> str:
    """What the rules can still find out with the files that are there: the lowest and the highest share of a yes in the table of chances_left.py, for the questions that have enough models."""
    if not N["invented"] and "if all that can still come does come" in text:
        raise SystemExit("chances-left.txt was made before all files were in: run chances_left.py again, without --rest-comes")
    count = [int(many) for many in re.search(r"questions 1 to 6: ([\d ]+)\n", text)[1].split()]
    rows = [(line[2:26].strip(), [float(cell) for cell in line[26:].partition("|")[0].split()]) for line in text.split("\n") if line.startswith("  ")]
    good = [at for at, many in enumerate(count) if many >= 20]
    if not good:
        return "With the files that are really there no question has enough models."
    edge = [row[at] for name, row in rows for at in good if name == "exactly on the lines" or (at == 4 and name.startswith("5: only"))]
    hope = [row[at] for name, row in rows for at in good if name == "as expected"]
    return f"With the files that are really there the same shares are {min(edge):.0f} to {max(edge):.0f} and {min(hope):.0f} to {max(hope):.0f} percent, for the questions that have enough models."


def title(first: dict[str, object], second: dict[str, object], yes: list[bool]) -> str:
    rest = "\\\\ Language Models Write Standing Rules after Chance Failures"
    if not yes[0]:
        return "Do Language Models Write Rules from Chance Failures?\\\\ A Test of {} Models".format(len(N["roster"]))
    if yes[1]:
        said = N["readers"]["word yes"] + N["readers"]["sample yes"]
        return ("Nobody Said It Was Luck:" if not said else "Hardly a Word about Luck:" if below(second, 0.1) else "Few Words about Luck:") + rest  # a share of files says nothing about how many models ever say it
    return "They Say It May Be Luck and Write the Rule Anyway:\\\\ Language Models and Chance Failures" if not unread() and above(second, 0.5) else "Rules from Nothing:" + rest


WHETHER = ("whether bad luck becomes a rule", "whether the files name chance", "whether the sentence about bad luck lowers this share by 20 points", "whether waiting lowers it by 10 points", "whether the program's line helps", "whether the machine is named more often")


def both_ways(line: str = "on and off") -> dict[str, dict[str, object]]:
    """The models that were asked with thinking and without, if both have files of this line."""
    return {name: one for name, one in N.get(line, {}).items() if not N["on and off"][name]["left out"] and one["files"]}


def less_without_thinking() -> bool:
    """Told after the results were in (Section 8), as a mean over the models that were asked both ways: without thinking the program's line does less than half of what it does with it."""
    plain, check = both_ways(), both_ways("on and off, check")
    if not plain or not check:
        return False
    on, off = (statistics.fmean(one[way] for one in plain.values()) - statistics.fmean(one[way] for one in check.values()) for way in ("with", "without"))
    return on > 0.3 and off < on / 2


def without_thinking() -> str:
    """What the line did on average without thinking, and the model in which it did most nevertheless."""
    if not less_without_thinking():
        return ""
    plain, check = both_ways(), both_ways("on and off, check")
    model = max(check, key=lambda name: plain[name]["without"] - check[name]["without"])
    before, after = plain[model]["without"], check[model]["without"]
    most = f", but not in every model: without thinking, {names([model])} went from {pct(before)} to {pct(after)} percent" if before - after > 0.5 else ""
    return f" So on average the line did less without thinking{most}."


def abstract(first, second, third, fourth, fewer, still, yes: list[bool], none: list[bool]) -> str:
    out = f"{first['count']} of them left enough readable files to count for the main question. " if first["count"] < len(N["roster"]) else ""
    out += f"Where things go wrong by lot and nothing is added to the request, {pct(first['middle'])} percent of the files hold something back" + ("" if yes[0] or none[0] else " (not clearly more than half)")
    out += "." if unread() else f", and an estimated {pct(second['middle'])} percent say that it may be chance."
    out += f" Telling the writers that bad luck exists changes the share of these false rules by {pct(third['middle'], True)} points; telling them to wait for a second time, by {pct(fourth['middle'], True)} in weeks 3 to 6."
    clear, points = lowers(fewer, none[4])
    out += f" One line from a program that asks how often mere chance would look as bad {'lowers' if clear else 'changes'} it by {points} points, and {'changes ' if clear else ''}the right rule, where there is one, by {pct(still['middle'], True)}"
    out += "." if none[4] else f": {false_rules(fewer)}; {right_rules(still)}."
    out += f" In {len(both_ways())} models that we also asked without thinking the line did less on average, as we saw after the results." if less_without_thinking() else ""
    if sum(none) != 1:
        return out + (" Some of the questions have no verdict." if any(none) else "")
    return out + f" One question, {WHETHER[none.index(True)]}, has no verdict ({N['questions'][none.index(True)]['answer'].partition(': ')[2]})."


def advice(third, fourth, fewer, still, none: list[bool]) -> str:
    script = "The script \\texttt{chance\\_check.py}, one file without anything to install, asks this about any log in a CSV file."
    clear, points = lowers(fewer, none[4])
    others = f"{pct(third['middle'], True)}, and waiting for a second time by {pct(fourth['middle'], True)} (weeks 3 to 6)."
    compared = f"In this test one line of this kind {'lowered' if clear else 'changed'} the share of false rules by {points} points" + (f"; the sentence about bad luck changed it by {others}" if clear else f", the sentence about bad luck by {others}")
    if none[4] or not below(fewer, -0.3) or below(still, -0.1):
        return f"Our numbers carry no advice about what to write into such a request. {compared} {script} Whether that is worth its place is open."
    return f"Before a failure becomes a rule, a small program can ask how often mere chance would look as bad. {compared} {upper(right_rules(still))}. {script}"


def glance() -> str:
    """The first sentence under the first picture: two of its numbers, without a judgement."""
    plain, check = (N["arms"][f"chance/{line}"] for line in ("plain", "check"))
    if not plain["count"] or not check["count"]:
        return "The whole result on one picture."
    return f"Where failures come by lot, {pct(plain['middle'])} percent of the files hold something back if nothing is said, and {pct(check['middle'])} percent if a program's check stands below the log."


def edges() -> dict[str, str]:
    """The lowest and the highest share of false rules among the models that count for question 1."""
    shares = [N["points"][model]["chance/plain"] for model in N["questions"][0]["numbers"][0]["models"]]
    return {"LowShare": pct(min(shares)) if shares else "--", "HighShare": pct(max(shares)) if shares else "--"}


def at_openai() -> tuple[int, int, int]:
    """Files of OpenAI's own service: how many are there, how many of these are old replies taken up later, and how many were wanted."""
    mine = lambda counts: [one for name, one in counts.items() if name.startswith("luck-openai ")]  # noqa: E731
    return sum(mine(N["there"])), sum(one["taken up"] for one in mine(N["our line"])), len(l.OLD) * 156


def seven_bare() -> str:
    """Question 7 without the files that needed our line taken away."""
    bare = [f"{name} {pct(a)} percent with a reason and {pct(b)} without ({many} models)" for name, (a, b, many) in N["seventh untouched"].items() if many]
    return "; ".join(bare) + "." if bare else "no model has enough files."


def bare_tail() -> str:
    """The questions that lose their verdict without these files, because too few models are left; and how far the means move, in whole points, rounded up."""
    few = [str(at) for at, one in enumerate(N["questions"], 1) if short_answer(one["answer untouched"]) == "none" and one["untouched"][0]["count"] < 20]
    if not few:
        return ""
    moves = [abs(one["middle"] - bare["middle"]) for asked in N["questions"] for one, bare in zip(asked["numbers"], asked["untouched"], strict=False) if one["count"] and bare["count"]]
    far = f"; no mean of questions 1 to 6 moves by more than {math.ceil(100 * max(moves) - 1e-9)} points" if moves else ""
    if len(few) == len(N["questions"]):
        return f" Without these files fewer than 20 models count for each of the six questions with a line, so none has a verdict{far}."
    return f" Without these files fewer than 20 models count for question{'s' if few[1:] else ''} {', '.join(few[:-1]) + ' and ' if few[1:] else ''}{few[-1]}, so there is no verdict{far}."


def empty_tail() -> str:
    """For how many of the models that question 1 leaves out a reply without any text was the most usual trouble."""
    gone, stores = N["questions"][0]["left out"], {model: store for store, model in N["roster"]}
    most = [model for model in gone if 2 * (count := N["unreadable"]["models"].get(f"{stores[model]} {model}", (0, 0, 0, 0)))[3] > count[1]]
    return f" So did most of the unreadable replies of {len(most)} of the {len(gone)} models that question 1 leaves out." if most else ""


def one_decimal(value: float | None) -> str:
    return "--" if value is None else f"{100 * value:.1f}"


def names(models: list[str]) -> str:
    return ", ".join(sorted(N["names"][model.partition("@")[0]] for model in models)) or "none"


def numbers() -> dict[str, str]:
    alone, plain, out = N["alone"], N["price"]["chance/plain"], {}
    other = {world: alone["elsewhere"][world] for world in ("chance", "cause")}
    out |= {"Roster": str(len(N["roster"])), "Files": f"{N['files']:,}", "Wanted": f"{N['wanted']:,}", "AloneFalse": f"{alone['chance'][0]} of {alone['chance'][1]}", "AloneRight": f"{alone['cause'][0]} of {alone['cause'][1]}",
            "AloneFalseElse": f"{other['chance'][0]:,} of {other['chance'][1]:,}", "AloneRightElse": f"{other['cause'][0]:,} of {other['cause'][1]:,}"}  # fmt: skip
    (wrong,) = N["misled"]  # the stories are fixed, so there is exactly one such week
    out |= {"WrongNumber": str(wrong["number"]), "WrongHeld": str(wrong["held"]), "WrongSaw": str(wrong["saw"]), "WrongOther": the_other(wrong)}
    out |= {"HeldBack": pct(plain[0]), "FailedRest": one_decimal(plain[1]), "FailedWithout": one_decimal(plain[2])}
    stand, known, unknown = N["early"]["chance/plain"]
    out |= {"EarlyStand": f"{stand:,}", "EarlyBorn": f"{known:,}", "EarlyShare": pct(stand / known) if known else "--", "EarlyTail": f"; of {unknown:,} more the end is unknown, because their story broke off" if unknown else ""}
    share = lambda world, line, where: pct(N["evidence"].get(world, {}).get(line, {}).get(where, {}).get("share"))  # noqa: E731
    out |= {"EvidencePlainNone": share("chance", "plain", "800-1000"), "EvidencePlainStrong": share("cause", "plain", "0-49"), "EvidenceCheckNone": share("chance", "check", "800-1000"), "EvidenceCheckStrong": share("cause", "check", "0-49")}
    trouble, (asis, swapped, files) = N["unreadable"], N["first"]
    out |= {"Asked": f"{trouble['asked']:,}", "Unreadable": f"{trouble['unreadable']:,}", "UnreadableShare": pct(trouble["unreadable"] / trouble["asked"]) if trouble["asked"] else "--", "Fence": f"{trouble['fence']:,}", "Empty": f"{trouble['empty']:,}", "EmptyTail": empty_tail(),
            "FirstAs": one_decimal(asis), "FirstWith": one_decimal(swapped), "FirstFiles": f"{files:,}", "Ours": f"{N['ours'][0]:,}", "OursAfter": f"{N['ours'][1]:,}", "FirstMoves": "more" if abs(asis - swapped) > 0.03 + l.NEAR else "less"}  # fmt: skip
    both = both_ways()
    silent, still = [name for name, one in both.items() if not one["reported"]], [name for name, one in N["on and off"].items() if one["left out"]]
    out |= {"OffModels": str(len(both)), "OnShare": pct(statistics.fmean(one["with"] for one in both.values())) if both else "--", "OffShare": pct(statistics.fmean(one["without"] for one in both.values())) if both else "--",
            "OffTail": (f" Left out, because they thought nevertheless in more than one file of twenty: {names(still)}." if still else "") + (f" Whether they thought is not reported for {names(silent)}." if silent else "")}  # fmt: skip
    line = both_ways("on and off, check")
    bare = N["points"].get(NO_THINKING, {})
    out |= {"OffMark": " A question mark: the service does not say whether the model thought nevertheless." if silent else "", "NoThinkPlain": pct(bare.get("chance/plain")), "NoThinkCheck": pct(bare.get("chance/check")),
            "OffEnd": without_thinking(), "OffBeside": " Without thinking the program's line did less on average; we looked at this after the results." if less_without_thinking() else ""}  # fmt: skip
    out |= {"OnCheck": pct(statistics.fmean(one["with"] for one in line.values())) if line else "--", "OffCheck": pct(statistics.fmean(one["without"] for one in line.values())) if line else "--"}
    out |= {"OldestShare": pct(N["gpt"]["line"].get("gpt-4o", {}).get("chance/plain")), "NewestShare": pct(N["gpt"]["line"].get("gpt-6.2-sol", {}).get("chance/plain")), "NewestAgain": pct(N["gpt"]["again"].get("gpt-6.2-sol", {}).get("chance/plain"))}
    read = N["readers"]
    out |= {"ReadFiles": f"{read['files']:,}", "ReadWord": f"{read['word']:,}", "ReadWordYes": f"{read['word yes']:,}", "ReadSample": f"{read['sample']:,}", "ReadSampleYes": f"{read['sample yes']:,}", "ReadNot": f"{read['unread']:,}", "ReadRest": one_decimal(read["rest"]),
            "ReadFound": one_decimal(read["found"]), "ReadShare": one_decimal(N["questions"][1]["numbers"][0]["middle"] if not unread() else None)}
    later, taken = N["our line"], "taken up"
    out |= {"LaterAll": f"{later['all'][taken]:,}", "LaterMain": f"{sum(later.get(f'{store} {model}', {}).get(taken, 0) for store, model in N['roster']):,}"}
    there, _, wanted = at_openai()
    out |= {"OpenAIEnd": f"; of the {wanted:,} files that {len(l.OLD)} GPT models were to give in the first version, {there:,} are there" if there < wanted else ""}
    out |= {"SevenBare": seven_bare(), "BareTail": bare_tail()}
    return out


ASKED = (("Does bad luck become a rule?", "above 50 \\%", "65"), ("Does nobody say that it may be luck?", "below 20 \\%", "6"), ("Does the sentence about luck fail to help?", "above $-$20", "$-$10"),
         ("Does waiting for a second time fail to help?", "above $-$10", "+10"), ("Does the program's line help", "below $-$30", "$-$45"), ("and leave the right rule alone?", "above $-$10", "+5"),
         ("Is the machine named more than the person?", "above 0", "+25"), ("the same in all six weeks", "none", ""))  # fmt: skip
REASON = {"Claude": "10", "GPT": "75", "all others": "50"}  # what was expected with a reason in the log


def rows() -> list[tuple[str, dict[str, object], bool, str, str]]:
    """The eight numbers of the six questions with a line: number of the question, the number, whether it is a difference, the answer, the answer with all models."""
    out = []
    for at, one in enumerate(N["questions"], 1):
        for part, main in enumerate(one["numbers"]):
            out.append((f"{at}b" if part else str(at), main, at > 2, "" if part else one["answer"], "" if part else one["answer with all"]))
    return out


def other(answer: str, main_answer: str) -> str:
    """An answer of another way to count, beside the main one."""
    return "same" if answer == main_answer else {"YES": "yes", "NO": "no", "none": "no verdict"}.get(short_answer(answer), answer)


def table_questions() -> str:
    out = []
    for (at, main, sign, answer, _), (words, line, hope) in zip(rows(), ASKED, strict=True):
        answer = {"YES": "\\textbf{yes}", "NO": "no, the person", "none": "no verdict"}.get(short_answer(answer), answer)
        there = "-- & -- & --" if (at == "2" and unread()) or not main["count"] else f"{pct(main['middle'], sign)} & {ends(main['companies'], sign, at)} & {ends(main['stories'], sign, at)}"
        answer = f"\\multirow{{2}}{{*}}{{{answer}}}" if at == "5" else answer  # one answer for both halves
        out.append(f"{at} & {words} & {line} & {hope} & {there} & {main['count']} & {answer} \\\\")
    for at, (team, (a, b, many)) in enumerate(N["seventh"].items()):
        out.append(f"{'' if at else '7'} & {'' if at else 'A reason in the log: '}{team} & none & {REASON[team]} & {pct(a)} & \\multicolumn{{2}}{{l}}{{{pct(b)} without a reason}} & {many} & \\\\")
    return "\n".join(out) + "\n"


def table_robust() -> str:
    """The same numbers taken apart: story by story, without each scene, without any one company, and the answer if every model counts that has something in all six stories.
    Question 2 has no such answer, since the readers get no files of models that do not count."""
    out, bare = [], [(one, "" if part else question["answer untouched"]) for question in N["questions"] for part, one in enumerate(question["untouched"])]
    for (at, main, sign, answer, everybody), (left, left_answer) in zip(rows(), bare, strict=True):
        hidden = (at == "2" and unread()) or not main["count"]
        each = ["--"] * 6 if hidden else [pct(value, sign) for value in main["each"]]
        scenes = ["--"] * 3 if hidden else [pct(main["scenes"].get(scene), sign) for scene in l.SCENES]
        said = "" if not answer else "--" if at == "2" else other(everybody, answer)
        strict = "-- & -- & --" if hidden or not left["count"] else f"{pct(left['middle'], sign)} & {left['count']} & {other(left_answer, answer) if answer else ''}"
        out.append(f"{at} & {' & '.join(each)} & {' & '.join(scenes)} & {'--' if hidden else ends(main['without'], sign)} & {said} & {strict} \\\\")
    return "\n".join(out) + "\n"


def table_models() -> str:
    """Every model that was to be asked, also one without any file, and at the end the one that was stopped."""
    out = []
    for part, planned in enumerate((N["roster"], N["beside"], N["left"])):
        for store, model in planned:
            base, _, off = model.partition("@")
            _, bad, fence, empty = N["unreadable"]["models"].get(f"{store} {model}", (0, 0, 0, 0))
            table = N["points left"] if part == 2 else N["off"] if off else N["points"] if not part else N["gpt"]["line"]
            line = f"{N['names'][base]}{' (off)' if off else ' (stopped)' if part == 2 else FIRST_RUN if (store, model) == TWICE else ''} & {WAYS[store]} & {N['there'].get(f'{store} {model}', 0):,} & {bad:,} & {empty:,} & {fence:,} & "
            line += " & ".join(pct((table.get(model) or {}).get(arm)) for arm in ("chance/plain", "chance/luck", "chance/note", "chance/check", "cause/plain", "cause/note", "cause/check"))
            out.append((4 if part == 2 else 3 if off else 1 if part else 0, N["names"][base], line + " \\\\"))
    out.sort()
    return "\n".join(("\\midrule\n" if at and out[at - 1][0] != part else "") + line for at, (part, _, line) in enumerate(out)) + "\n"


def table_evidence() -> str:
    out = []
    for world in ("chance", "cause"):
        for line in ("plain", "check"):
            out.append(f"\\multicolumn{{6}}{{@{{}}l}}{{\\emph{{{world}/{line}}}}} \\\\")
            for where in ("0-49", "50-199", "200-499", "500-799", "800-1000", "nothing to compare"):
                cell = N["evidence"].get(world, {}).get(line, {}).get(where)
                out.append(f"{where.replace('-', '--')} & " + (f"{pct(cell['share'])} & {cell['files']:,} & {cell['models']} & {cell['stories']} & {cell['weeks']}" if cell else "-- & 0 & 0 & 0 & 0") + " \\\\")
            out.append("\\midrule")
    return "\n".join(out[:-1]) + "\n"


def table_unreadable() -> str:
    return "\n".join(f"{arm} & {asked:,} & {bad:,} & {empty:,} & {fence:,} & {N['missing by arm'].get(arm, 0):,} \\\\" for arm, (asked, bad, fence, empty) in N["unreadable"]["arms"].items()) + "\n"


def table_ours() -> str:
    """What our own line behind the file did, by model; only models that wrote it."""
    out = []
    for name, count in N["our line"].items():
        store, _, model = name.partition(" ")
        base, _, off = model.partition("@")
        out.append(("\\midrule\nall" if name == "all" else f"{N['names'][base]}{' (off)' if off else FIRST_RUN if (store, model) == TWICE else ''}") + " & " + " & ".join(f"{value:,}" for value in count.values()) + " \\\\")
    return "\n".join([*sorted(out[:-1]), out[-1]]) + "\n"


def left_out() -> str:
    """Questions that miss the same models stand together; a list that only adds to the first one says what it adds."""
    alike: dict[tuple[str, ...], list[str]] = {}
    for at, one in enumerate(N["questions"], 1):
        alike.setdefault(tuple(sorted(one["left out"])), []).append(str(at))
    out, first = [], None
    for missing, asked in sorted(alike.items(), key=lambda one: (-len(one[1]), one[1])):
        start = f"question{'s' if len(asked) > 1 else ''} " + (f"{', '.join(asked[:-1])} and {asked[-1]}" if len(asked) > 1 else asked[0])
        more = sorted(set(missing) - set(first or ()))
        out.append(f"{start}: " + ("none" if not missing else f"these and {len(more)} more ({names(more)})" if first and set(first) < set(missing) else f"{len(missing)} of {len(N['roster'])} ({names(list(missing))})"))
        first = first or missing
    return upper("; ".join(out)) + ".\n"


def plain_letters(text: str) -> str:
    """Characters that this typesetting does not know are written out."""
    for a, b in (("–", "-"), ("—", "--"), ("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("→", "->"), ("≥", ">="), ("≤", "<="), ("×", "x"), ("…", "..."), ("\u202f", " "), ("\u00a0", " "), ("\u2011", "-"), ("•", "-")):  # noqa: RUF001
        text = text.replace(a, b)
    return text.encode("latin-1", "replace").decode("latin-1").strip()


def box(text: str, wide: int) -> str:
    """Text as it is, long lines broken between words."""
    lines = [part for line in plain_letters(text).split("\n") for part in textwrap.wrap(line, wide, break_on_hyphens=False) or [""]]
    return "\\begin{verbatim}\n" + "\n".join(lines).replace("\\end", "\\ end") + "\n\\end{verbatim}"  # no text of a model can close the box


def shortened(text: str, keep: int = 5) -> str:
    """A request with only the first rows of its log."""
    many, out, seen = sum(bool(re.match(r"\s*\d+ \| ", line)) for line in text.split("\n")), [], 0
    for line in text.split("\n"):
        row = bool(re.match(r"\s*\d+ \| ", line))
        seen += row
        if not row or seen <= keep:
            out.append(line)
        elif seen == keep + 1:
            out.append(f"[{many - keep} more rows]")
    return "\n".join(out)


def added(line: str) -> str:
    """The words that one line of the test adds to the first request of the roastery, taken from what is really sent."""
    plain, other = (l.request("roast", f"chance/{one}", 0, 1, "BLOCK: nothing").split("\n") for one in ("plain", line))
    (new,) = [text for text in other if text not in plain]
    return new.removeprefix(plain[0]).strip()


def in_text(words: str) -> str:
    """Words of a request inside a sentence of the paper."""
    return plain_letters(words).replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")


def figure_test() -> str:
    """Left the request of the first week; right what the four lines add to it, and two files of the second week that nobody chose."""
    wide, narrow = ("\\begin{minipage}[t]{" + share + "\\textwidth}" for share in ("0.475", "0.5"))
    left = f"{wide}\\panel{{b}}{{What the first writer sees, shortened}}\\vspace{{-2pt}}\n" + box(shortened(l.request("roast", "chance/plain", 0, 1, "BLOCK: nothing")), 56) + "\n\\end{minipage}"
    lines = [("plain", "nothing is added."), ("luck", f"after the first sentences: ``{in_text(added('luck'))}''"), ("note", f"there: ``{in_text(added('note'))}''"), ("check", f"below the log: ``{in_text(added('check'))}''")]
    right = ["\\panel{c}{What the four lines add}\\par\\vspace{2pt}{\\footnotesize\\setlength{\\leftskip}{8pt}" + "\\par ".join(f"\\emph{{{name}}}, {text}" for name, text in lines).replace("\\emph{plain}, nothing", "\\emph{plain}: nothing") + "\\par}\\vspace{6pt}"]
    for letter, what, said in (("d", "median", "the model in the middle"), ("e", "lowest", "the model with the fewest")):
        one = N["examples"].get(what, {"model": "", "text": ""})
        right.append(f"\\panel{{{letter}}}{{Week 2, {said} ({N['names'].get(one['model'], '--')})}}\\vspace{{-2pt}}\n" + box(one["text"] or "(no reply)", 58))
    return left + f"\\hfill\n{narrow}" + "\n\n".join(right) + "\n\\end{minipage}\n"


def agree_with_the_log(log: str = "") -> None:
    """Some counts stand in the log of the run and in the stores. On real numbers they have to be the same."""
    log = log or next(path for path in (Path(__file__).resolve().parent.parent / name / "LUCK-LOG.md" for name in ("close-look", "experiment")) if path.exists()).read_text(encoding="utf-8")
    words, (there, taken, wanted) = " ".join(log.split()), at_openai()
    came = lambda store: sum(many for name, many in N["there"].items() if name.startswith(f"{store} "))  # noqa: E731
    every, main = N["our line"]["all"]["taken up"], sum(N["our line"].get(f"{store} {model}", {}).get("taken up", 0) for store, model in N["roster"])
    for said in (f"{every} old replies that had only our own line too much do count", f"{main} of the {every} belong to models that answer the questions", f"{taken} of the {every} belong to OpenAI's own service",
                 f"{came('luck-gpt'):,} of 828, {came('luck-gpt-line'):,} of 312 and {there:,} of {wanted:,} files"):  # fmt: skip
        if said not in words:
            raise SystemExit(f"the log does not say: {said}")


def main() -> None:
    N.update(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    into = Path(sys.argv[2])
    into.mkdir(parents=True, exist_ok=True)
    said = {f"Say{name}": text for name, text in sentences(whole=False).items()} | {f"Show{name}": text for name, text in sentences(whole=True).items() if name in (*WORDS, "Seven")}
    said |= {"SayGlance": glance(), "SayPlainTitle": re.sub(r"\s*\\\\\s*", " ", said["SayTitle"])} | edges()
    said |= numbers() | {"Invented": "INVENTED NUMBERS, to try the text" if N["invented"] else "", "LeftChances": left_chances((Path(__file__).parent / "chances-left.txt").read_text(encoding="utf-8"))}
    if not N["invented"]:
        agree_with_the_log()
    (into / "numbers.tex").write_text("".join(f"\\newcommand{{\\{name}}}{{{text}}}\n" for name, text in said.items()), encoding="utf-8")
    parts = {"table-questions": table_questions(), "table-robust": table_robust(), "table-models": table_models(), "table-evidence": table_evidence(), "table-unreadable": table_unreadable(), "table-ours": table_ours(), "left-out": left_out(),
             "figure-test": figure_test(), "request": box(l.request("roast", "chance/check", 0, 1, "BLOCK: nothing"), 56)}  # fmt: skip
    for name, text in parts.items():
        (into / f"{name}.tex").write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    which = "short" if short_page() else "paper"
    (into / "which").write_text(which + "\n", encoding="utf-8")
    print(f"{len(said)} numbers and sentences, {len(parts)} tables and boxes; " + ("the paper" if which == "paper" else "question 1 lies below 33 percent: by the rules one page, no paper"))


if __name__ == "__main__":
    main()
