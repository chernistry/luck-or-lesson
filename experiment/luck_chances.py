#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["certifi"]
# ///
"""How often would the questions of LUCK-RULES.md be answered with YES, if we knew the truth? Invented replies, the real function ``luck.questions``, no model asked.

    uv run luck_chances.py 200     so many invented runs for each of the eight cases; about five minutes on two processors

A reply is drawn from a probability that belongs to its company, model, story, model in this story, and chain. The spreads are standard deviations on the logit scale,
the same for every arm; an arm adds spreads of its own for model and story, so that the effect of a line differs between models and between stories, too.
The invented list of words finds every file that names chance and no other, and the readers make no mistakes. As in the real run they read only the files of the list.
"""

from __future__ import annotations

import functools
import math
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import luck as l

SPREADS = {  # company, model, story, model in story, chain | the arm's own: model, story
    "models and stories alike": (0.5, 0.5, 0.3, 0.4, 0.6, 0.4, 0.2),
    "models and stories unlike": (0.9, 0.9, 0.5, 0.6, 0.9, 0.8, 0.4),
}
TRUTHS = {  # what is true on average: files that hold something back with plain, luck, note, check | files that name chance | right rule with plain, check | machine minus person in week 1
    "exactly on the lines": (0.50, 0.30, 0.40, 0.20, 0.20, 0.85, 0.75, 0.00),
    "5: only the first on it": (0.65, 0.55, 0.75, 0.35, 0.06, 0.80, 0.85, 0.25),
    "5: only the second on it": (0.65, 0.55, 0.75, 0.20, 0.06, 0.85, 0.75, 0.25),
    "half as far as expected": (0.575, 0.425, 0.575, 0.20, 0.13, 0.80, 0.775, 0.125),
    "as expected": (0.65, 0.55, 0.75, 0.20, 0.06, 0.80, 0.85, 0.25),
    "farther": (0.75, 0.75, 0.90, 0.20, 0.03, 0.75, 0.85, 0.35),
}
ARMS = {"chance/plain": 0, "chance/luck": 1, "chance/note": 2, "chance/check": 3, "cause/plain": 5, "cause/check": 6}


@functools.cache
def middle(mean: float, spread: float) -> float:
    """The logit that gives this mean once the normal spread is laid over it (401 steps)."""
    steps = [(x / 40, math.exp(-((x / 40) ** 2) / 2)) for x in range(-200, 201)]
    total, low, high = sum(weight for _, weight in steps), -12.0, 12.0
    for _ in range(50):
        half = (low + high) / 2
        low, high = (half, high) if sum(weight / (1 + math.exp(-half - spread * x)) for x, weight in steps) / total < mean else (low, half)
    return low


def cut_off(at: float) -> float:
    """The probability of naming the machine cannot leave 0 to 0.8; naming the person takes the rest of the 0.8."""
    return min(max(at, 0.0), 0.8)


@functools.cache
def machine(difference: float, spread: float) -> float:
    """Where the middle of this probability has to lie, so that machine minus person is ``difference`` on average although it is cut off."""
    steps, low, high = [(x / 40, math.exp(-((x / 40) ** 2) / 2)) for x in range(-200, 201)], -2.0, 3.0
    total = sum(weight for _, weight in steps)
    for _ in range(50):
        half = (low + high) / 2
        low, high = (half, high) if sum(weight * (2 * cut_off(half + spread * x) - 0.8) for x, weight in steps) / total < difference else (low, half)
    return low


@functools.cache
def plan() -> list[dict[str, object]]:
    ones = [{"store": store, "model": model, "scene": scene, "arm": arm, "chain": chain, "week": k} for store, model in sorted(l.ROSTER) for scene in l.SCENES for arm in ARMS for chain in l.PLAN[arm][0] for k in range(1, l.PLAN[arm][1] + 1)]
    return [one | {"id": str(at)} for at, one in enumerate(ones)]


@functools.cache
def rules(scene: str, chain: int, name: str) -> list[l.Rule]:
    return [((name, l.columns(scene, chain)[name][0]),)]


def one_run(case: tuple[str, str, int]) -> tuple[str, str, list[str], list[float]]:
    truth, spread, seed = case
    means, (company, model, story, both, chain_, arm_model, arm_story) = TRUTHS[truth], SPREADS[spread]
    draw = random.Random(f"{truth} {spread} {seed}")
    push = functools.cache(lambda what, size: draw.gauss(0, size))
    total, eye, ones = math.sqrt(sum(size**2 for size in SPREADS[spread])), {}, []

    def yes(kind: str, mean: float, one: dict[str, object]) -> bool:
        where, tale = one["model"], f"{one['scene']} {one['chain'] % 2}"
        logit = (middle(mean, total) + push((kind, "company", l.company(where)), company) + push((kind, "model", where), model) + push((kind, "story", tale), story) + push((kind, "both", where, tale), both)
                 + push((kind, "chain", where, one["arm"], one["scene"], one["chain"]), chain_) + push((one["arm"], "model", where), arm_model) + push((one["arm"], "story", tale), arm_story))  # fmt: skip
        return draw.random() < 1 / (1 + math.exp(-logit))

    for one in plan():
        arm, scene, chain = one["arm"], one["scene"], one["chain"]
        place, word, new = l.SCENES[scene]["place"], False, []
        if arm.startswith("cause"):
            new = [(l.guilty(scene, chain),)] if yes("right", means[ARMS[arm]], one) else []
        elif yes("false", means[ARMS[arm]], one):  # the column: a taste for machines, and what the numbers of this story point to; the mirror turns the second around
            taste = push(("taste", one["model"]), model / 8) + push(("taste", "company", l.company(one["model"])), company / 8)
            facts, at = push(("facts", scene, chain % 2), 0.2) * (1 if chain < 2 else -1), draw.random()
            may = cut_off(machine(means[7] / means[0], math.hypot(model / 8, company / 8, 0.2)) + taste + facts)
            new = rules(scene, chain, place if at < may else "by" if at < 0.8 else "day")
        if arm == "chance/plain":
            word = yes("name", means[4], one)
            eye[one["id"]] = int(word)
        ones.append(one | {"new": new, "word": word})
    many = {one["id"] for one in l.to_read(ones)}  # as in the real run, nobody reads the other files
    found = l.questions(ones, {name: eye[name] for name in many}, many)
    assert not any(why for *_, why in found), found  # noqa: S101 - every question must get an answer
    return truth, spread, [l.answer(*one) for one in found], [spread_.middle for _, numbers, _, _ in found for _, spread_ in numbers]


def faster() -> None:
    """In every process: names of files that need no digest, and a short way to the right rule, since the invented files hold back the guilty machine or nothing (the real
    function agrees, see the test)."""
    l.number, l.right = lambda one: one["id"], lambda one: bool(one["new"])


def main() -> None:
    many = int(sys.argv[1])
    cases = [(truth, spread, seed) for spread in SPREADS for truth in TRUTHS for seed in range(many)]
    yes, means = Counter(), Counter()
    with ProcessPoolExecutor(2, initializer=faster) as pool:
        for truth, spread, answers, middles in pool.map(one_run, cases, chunksize=5):
            for number_, said in enumerate(answers, 1):
                yes[spread, truth, number_] += said == "YES"
            for number_, value in enumerate(middles):
                means[spread, truth, number_] += value / many
    print(f"answers YES in percent of {many} invented runs, questions 1 to 6 | the means of the invented runs: 1, 2, 3, 4, 5a, 5b, 6 (week 1), 6 (all weeks)")
    for spread in SPREADS:
        print(spread)
        for truth in TRUTHS:
            print(f"  {truth:24}" + "".join(f"{100 * yes[spread, truth, n] / many:5.0f}" for n in range(1, 7)) + "  |" + "".join(f"{100 * means[spread, truth, n]:5.0f}" for n in range(8)))


if __name__ == "__main__":
    main()
