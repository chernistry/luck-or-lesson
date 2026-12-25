#!/usr/bin/env python3
"""The simulation of ``luck_chances.py`` once more, with the files that are really there: how often would each question be answered with YES, if we knew the truth and exactly these files were missing?

    python -B chances_left.py STORES 300 OUT [--rest-comes]

STORES is the folder that holds ``luck/replies.jsonl`` and the others. Of each stored row it reads the model, the place, whether there is a reply, and how often it was unreadable; never
what a reply says. With ``--rest-comes``, places that can still come and stores that have not begun count as there. The replies of the simulation are invented, as in ``luck_chances.py``.
Writes the table to OUT.txt and every run to OUT-runs.csv.
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

LOOK = next(path for path in (Path(__file__).resolve().parent.parent / name for name in ("close-look", "experiment")) if path.is_dir())  # its name in the study, and in the published repository
sys.path.insert(0, str(LOOK))

import luck as l  # noqa: E402
import luck_chances as c  # noqa: E402

ALL = c.plan()  # every file of the 28 models, before anything is taken away


def places(stores: Path, rest_comes: bool) -> set[tuple[str, str]]:
    """(model, place) of the files that are there. A chain ends at the first place without a reply."""
    last: dict[tuple[str, str], dict[str, object]] = {}
    begun = set()
    for store in sorted({store for store, _ in l.ROSTER}):
        path = stores / store / "replies.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else ():
            row = json.loads(line)
            last[row["model"], row["place"]] = {"there": row.get("reply") is not None, "dead": row.get("reply") is None and row.get("unreadable", 0) >= 3}
            begun |= {row["model"]} if row.get("reply") is not None else set()
    out, ended = set(), set()
    for one in ALL:
        model, chain = one["model"], (one["model"], one["scene"], one["arm"], one["chain"])
        place = f"{one['scene']} {one['arm']} {one['chain']} {one['week']}"
        row = last.get((model, place), {"there": False, "dead": False})
        if chain in ended or row["dead"] or not (row["there"] or rest_comes):
            ended.add(chain)
        else:
            out.add((model, place))
    if rest_comes:
        assert not {model for _, model in l.ROSTER} - begun - set(l.GPT), "a model outside the GPT store has not begun"  # noqa: S101
    return out


def ready(there: set[tuple[str, str]]) -> None:
    """In every process: the plan without the missing files, and the short ways of the simulation."""
    left = [one for one in ALL if (one["model"], f"{one['scene']} {one['arm']} {one['chain']} {one['week']}") in there]
    c.plan = lambda: left
    c.faster()


def main() -> None:
    stores, many, out, rest = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3]), "--rest-comes" in sys.argv
    assert_off = not __debug__  # luck_chances.one_run asserts that every question has an answer; here one may have none, so it runs under -O
    if not assert_off:
        sys.exit("Start it with python -O: a question without a verdict is an answer here.")
    there = places(stores, rest)
    ready(there)
    ones = [one | {"new": [], "word": False} for one in c.plan()]
    count = {at: numbers[0][1].count for at, (_, numbers, *_) in enumerate(l.questions(ones, {one["id"]: 0 for one in ones}, {one["id"] for one in ones}), 1)}
    lines = [f"{len(there)} of {len(ALL)} files of the lines that the questions need" + (", if all that can still come does come" if rest else ""), "models that count, questions 1 to 6: " + " ".join(str(count[n]) for n in range(1, 7)),
             f"answers YES in percent of {many} invented runs, questions 1 to 6 | answers without a verdict, questions 1 to 6"]  # fmt: skip
    cases = [(truth, spread, seed) for spread in c.SPREADS for truth in c.TRUTHS for seed in range(many)]
    yes, none, rows = Counter(), Counter(), []
    with ProcessPoolExecutor(2, initializer=ready, initargs=(there,)) as pool:
        for (truth, spread, seed), (_, _, answers, middles) in zip(cases, pool.map(c.one_run, cases, chunksize=5), strict=True):
            for n, said in enumerate(answers, 1):
                yes[spread, truth, n] += said == "YES"
                none[spread, truth, n] += said.startswith("NO VERDICT")
            rows.append([spread, truth, seed, *answers, *(round(value, 5) for value in middles)])
    for spread in c.SPREADS:
        lines.append(spread)
        lines += [f"  {truth:24}" + "".join(f"{100 * yes[spread, truth, n] / many:5.0f}" for n in range(1, 7)) + "  |" + "".join(f"{100 * none[spread, truth, n] / many:5.0f}" for n in range(1, 7)) for truth in c.TRUTHS]
    text = "\n".join(lines) + "\n"
    out.with_name(out.name + ".txt").write_text(text, encoding="utf-8")
    with out.with_name(out.name + "-runs.csv").open("w", encoding="utf-8", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["spread", "truth", "seed", *(f"answer {n}" for n in range(1, 7)), "mean 1", "mean 2", "mean 3", "mean 4", "mean 5", "mean 5b", "mean 6", "mean 6b"])
        w.writerows(rows)
    print(text)


if __name__ == "__main__":
    main()
