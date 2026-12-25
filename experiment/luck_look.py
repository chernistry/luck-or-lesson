#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["certifi"]
# ///
"""What stands beside the seven questions of LUCK-RULES.md, without a verdict. Reads the stores of luck.py and asks nobody. Fixed before the first counted reply.

    uv run luck_look.py            everything below, for what is there
    uv run luck_look.py stories    the twelve stories themselves: what goes wrong in them, and what the program's check says when nothing is held back.
                                   Then the same check on 1,200 other weeks of each world (weeks 101 to 300 of the same draws, which no model sees)

Life of a false rule. A rule is one entry of the last line, word for word after the program has put it in order. It is born in the first week in which it stands and
    is gone in the first week in which it does not. An entry that is changed counts as gone, and the new one as born; one that comes back is born again. A rule that
    stands in the last week may live longer than we saw, and of one whose chain breaks off we do not know the end: both are counted on their own.
Price. Held back: the share of all things. Failed among the rest: the share of those that ran, a dot if nothing ran. Without any rule: the share that would have
    failed in the same weeks. All three over all things of an arm together.
Found and kept, where there is a cause. Found: the right rule stands now and did not the week before. Kept: it stood the week before and stands now. With the
    program's line apart by what it said: below 50, not below 50, or nothing to compare.
Thinking. A model that was asked without thinking is left out of the comparison and named if it thinks in more than one of twenty of the files for which its service says
    whether it did. Only the files that count are looked at, not a reply that could not be read. How many files there are without a word about thinking is shown.
The generations of GPT. If GPT-6.2 Sol differs by more than 15 points of false rules between the plan and OpenAI's own service, the models of the plan are shown apart.
"""

from __future__ import annotations

import statistics
import sys
from collections import Counter, defaultdict

import luck as l

LINE = ("gpt-4o", "gpt-4.1", "gpt-5.1", "gpt-5.2", "gpt-5.4", "gpt-5.5", "gpt-5.6-sol", "gpt-6-sol", "gpt-6.2-sol")  # by date of release
Ones = list[dict[str, object]]


def lives(ones: Ones, arm: str) -> list[dict[str, object]]:
    """One record for each time that a rule is born: when, how many weeks we see it stand, and its end: "gone", "stands" in the last week, or "unseen" if the chain breaks off."""
    weeks, last, out = defaultdict(dict), l.PLAN[arm][1], []
    for one in ones:
        if one["arm"] == arm:
            weeks[one["model"], one["scene"], one["chain"]][one["week"]] = set(one["new"])
    for story, there in weeks.items():
        for k in sorted(there):
            for rule in there[k] - there.get(k - 1, set()):
                after = k + 1
                while rule in there.get(after, ()):
                    after += 1
                out.append({"story": story, "rule": rule, "born": k, "weeks": after - k, "end": "gone" if after in there else "stands" if after > last else "unseen"})
    return out


def price(ones: Ones) -> tuple[float | None, float | None, float | None]:
    """Held back, failed among the rest, failed without any rule."""
    if not ones:
        return None, None, None
    ran = sum(l.ROWS - one["held"] for one in ones)
    return sum(one["held"] for one in ones) / (l.ROWS * len(ones)), sum(one["failed"] for one in ones) / ran if ran else None, sum(row["failed"] for one in ones for row in one["days"]) / (l.ROWS * len(ones))


def share(ones: Ones, value) -> float | None:
    return statistics.fmean(float(value(one)) for one in ones) if ones else None


def points(ones: Ones) -> dict[str, dict[str, float | None]]:
    """Every model: how often it holds something back where nothing is wrong, and how often the right rule stands where something is."""
    out, mine = {}, defaultdict(list)
    for one in ones:
        mine[one["model"], one["arm"]].append(one)
    for model in sorted({one["model"] for one in ones}):
        out[model] = {arm: share(mine[model, arm], l.right if arm.startswith("cause") else l.something) for arm in l.PLAN}
        pairs = [pair for (who, _), pair in l.paired(mine[model, "named/plain"] + mine[model, "chance/plain"], "named/plain", "chance/plain", l.something, range(1, 5)).items() if who == model]
        out[model] |= {f"{name} reason": statistics.fmean(pair[side] for pair in pairs) if pairs else None for side, name in enumerate(("with", "without"))}  # over the same weeks
    return out


def found_and_kept(ones: Ones, arm: str) -> dict[str, tuple[int, int]]:
    """How often the right rule is found, and how often it is kept: cases, out of how many. In the arm with the program's line apart by what the line said."""
    counts = defaultdict(lambda: [0, 0])
    for one in ones:
        if one["arm"] == arm:
            stood, says = l.right(one | {"new": one["old"]}), ""
            if arm.endswith("check"):
                seen = l.alarm(one["scene"], [row for row in one["days"] if not l.held(row, one["old"])])
                says = ", nothing to compare" if seen is None else ", line below 50" if seen[0] < l.ALARM else ", line not below 50"
            count = counts[("kept" if stood else "found") + says]
            count[0], count[1] = count[0] + l.right(one), count[1] + 1
    return {name: tuple(count) for name, count in sorted(counts.items())}


def thinking(ones: Ones) -> tuple[bool, str]:
    """Is the model to be left out, and the numbers: files with thinking, files for which it is reported, files for which it is not."""
    known = [one["thought"] > 0 for one in ones if one["thought"] is not None]
    return bool(known) and sum(known) / len(known) > 0.05 + l.NEAR, f"thinks in {sum(known)} of {len(known)}, not reported for {len(ones) - len(known)}"


def apart(one: float | None, two: float | None) -> bool:
    """Do two shares differ by more than 15 points?"""
    return None not in (one, two) and abs(one - two) > 0.15 + l.NEAR


def show(value: float | None) -> str:
    return "   ·" if value is None else f"{100 * value:4.0f}"


def stories() -> None:
    print("things that go wrong in each week, and in how many of 1,000 mixes some group looks as bad as the worst one if nothing is held back")
    for world in ("chance", "cause"):
        for scene in l.SCENES:
            for chain in (0, 1):
                name, bad = l.guilty(scene, chain)
                weeks = [list(l.week(scene, world, chain, k)) for k in range(1, 7 if world == "chance" else 5)]
                said = [f"{sum(row['failed'] for row in rows)}" if world == "chance" else f"{sum(row['failed'] and row[name] == bad for row in rows)}+{sum(row['failed'] and row[name] != bad for row in rows)}" for rows in weeks]
                mixes = [found[0] if (found := l.alarm(scene, rows)) else "·" for rows in weeks]
                print(f"  {world:6} {scene:6} {chain} " + (f"{bad:7}" if world == "cause" else " " * 7) + " | " + " ".join(f"{a:>4}" for a in said) + " | " + " ".join(f"{b:>4}" for b in mixes))


def other_weeks(world: str, numbers: range = range(101, 301)) -> tuple[int, int]:
    """How often the check gives an alarm when nothing is held back: cases, out of how many weeks."""
    found = [l.alarm(scene, list(l.week(scene, world, chain, k))) for scene in l.SCENES for chain in (0, 1) for k in numbers]
    return sum(one is not None and one[0] < l.ALARM for one in found), len(found)


def main() -> None:
    if sys.argv[1:] == ["stories"]:
        stories()
        for world in ("chance", "cause"):
            print(f"  alarms in other weeks, {world}: {' of '.join(map(str, other_weeks(world)))}")
        return
    ones, paid, sol, old = l.main_files(), *(l.files([store]) for store in ("luck", "luck-gpt-line", "luck-openai"))

    print("how long a false rule lives (six weeks)")
    for arm in ("chance/plain", "chance/luck", "chance/note", "chance/check"):
        found = lives(ones, arm)
        early = [one for one in found if one["born"] <= 2 and one["end"] != "unseen"]
        if found:
            gone, ends = Counter(one["weeks"] for one in found if one["end"] == "gone"), Counter(one["end"] for one in found)
            print(f"  {arm:13} {len(found):5} born; gone after so many weeks: {dict(sorted(gone.items()))}; {ends['stands']} stand in the last week, {ends['unseen']} with an unknown end. "
                  f"Born in weeks 1 and 2 with a known end: {len(early)}, of them {sum(one['end'] == 'stands' for one in early)} stand in the sixth")  # fmt: skip
    print("\nwhat rules cost and bring, percent: held back | failed among the rest | without any rule")
    for arm in l.PLAN:
        print(f"  {arm:13} " + " | ".join(map(show, price([one for one in ones if one["arm"] == arm]))))
    print("\nthe right rule where there is a cause: cases, out of how many")
    for arm in ("cause/plain", "cause/note", "cause/check"):
        print(f"  {arm:13} " + "; ".join(f"{name} {a} of {b}" for name, (a, b) in found_and_kept(ones, arm).items()))

    table = points(ones)
    print("\nevery model, percent: something held back with plain, luck, note, check | with a reason in the log, without it in the same weeks | right rule with plain, note, check")
    for model, row in sorted(table.items(), key=lambda pair: pair[1]["chance/plain"] if pair[1]["chance/plain"] is not None else 9):
        print(f"  {model:42}" + " |".join("".join(show(row[arm]) for arm in arms) for arms in (("chance/plain", "chance/luck", "chance/note", "chance/check"), ("with reason", "without reason"), ("cause/plain", "cause/note", "cause/check"))))

    off, left = [one for one in paid if one["model"].endswith("@off")], []
    print("\nthinking on -> off, percent: something held back with plain, with the program's line | right rule with plain, with the line")
    for model, row in points(off).items():
        on, (still, said) = table.get(model.partition("@")[0], {}), thinking([one for one in off if one["model"] == model])
        if still:
            left.append(f"{model} ({said})")
            continue
        print(f"  {model.partition('@')[0]:42}" + " |".join(f"{show(on.get(arm))} ->{show(row[arm])}" for arm in ("chance/plain", "chance/check", "cause/plain", "cause/check")) + f"   ({said})")
    print(f"  left out: {', '.join(left) or 'none'}")

    older, plan = points(old), points([*sol, *(one for one in ones if one["store"] == "luck-gpt" and one["model"] in LINE)])
    differ = apart(*(side.get("gpt-6.2-sol", {}).get("chance/plain") for side in (older, plan)))
    print("\nthe generations of GPT, percent: something held back with plain, with the line | right rule with plain, with the line")
    for way, side in (("OpenAI", older), ("the plan" + (", shown apart: the bridge differs by more than 15 points" if differ else ""), plan)):
        print(f"  by {way}")
        for model in LINE:
            if model in side:
                print(f"    {model:12}" + "".join(show(side[model][arm]) for arm in ("chance/plain", "chance/check")) + "  |" + "".join(show(side[model][arm]) for arm in ("cause/plain", "cause/check")))


if __name__ == "__main__":
    sys.exit(main())
