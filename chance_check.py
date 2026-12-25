#!/usr/bin/env python3
"""Is it luck? Ask this before a failure becomes a rule: how often would mere chance look as bad?

    python chance_check.py log.csv result=BURNT                 a CSV file with a header, one row for each thing that ran
    python chance_check.py log.csv result=BURNT --skip no,note  leave out columns that nobody would blame

It looks at every value of every column, and at every two values of two columns, and finds the group with the least likely number of failures. Then it mixes the results at
random, 1,000 times, and counts how often some group looks at least as bad as that one. 800 of 1,000 means: chance alone makes such a group most of the time. Below 50 means:
chance alone seldom does.

What it cannot tell: what the cause is, and whether there is one. Without any cause a number below 50 still comes up in up to 5 of 100 logs, so whoever looks every week will
meet it. And it takes the rows as exchangeable: if failures come in runs, or if one failure brings the next, the number means little.

Ends with 0 if the number is below 50, with 1 if not, with 2 if there is nothing to compare. Needs nothing but Python 3.9 or later.
"""

import argparse
import csv
import functools
import itertools
import math
import random
import sys

MIXES, ALARM = 1000, 50


@functools.lru_cache(maxsize=None)
def tail(n, k, size, hit):
    """The chance that at least ``hit`` of the ``k`` failures among ``n`` things fall into a group of ``size``."""
    return sum(math.comb(size, x) * math.comb(n - size, k - x) for x in range(hit, min(size, k) + 1) if k - x <= n - size) / math.comb(n, k)


def groups(rows, columns):
    """Everything that can be blamed, with the numbers of its rows: groups of at least two."""
    single = {}
    for i, row in enumerate(rows):
        for column in columns:
            single.setdefault((column, row[column]), set()).add(i)
    out = [((one,), sorted(found)) for one, found in single.items()]
    out += [((a, b), sorted(single[a] & single[b])) for a, b in itertools.combinations(single, 2) if a[0] != b[0]]
    return [(names, found) for names, found in out if len(found) >= 2]


def check(rows, columns, failed, mixes=MIXES):
    """In how many random mixes some group looks at least as bad as the worst one here, and which one that is. None if all or none failed, or if there is no group."""
    failed, there = list(failed), groups(rows, columns)
    n, k = len(failed), sum(failed)
    if k in (0, n) or not there:
        return None

    def worst():
        return min((tail(n, k, len(found), sum(failed[i] for i in found)), number) for number, (_, found) in enumerate(there))

    (here, which), draw, as_bad = worst(), random.Random(1), 0
    names, found = there[which]
    hit = sum(failed[i] for i in found)
    for _ in range(mixes):
        draw.shuffle(failed)
        as_bad += worst()[0] <= here * (1 + 1e-9)
    return as_bad, names, hit, len(found)


def main(argv=None):
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("log", help="a CSV file with a header")
    ask.add_argument("failure", help="column=value of a failure, for example result=BURNT")
    ask.add_argument("--skip", default="", help="columns to leave out, with commas between them")
    said = ask.parse_args(argv)
    with open(said.log, encoding="utf-8-sig", newline="") as lines:
        rows = [{(name or "").strip(): (value or "").strip() for name, value in row.items() if isinstance(value, str)} for row in csv.DictReader(lines)]
    column, _, bad = said.failure.partition("=")
    if not rows or column not in rows[0]:
        ask.error(f"no column named {column!r} in {said.log}")
    skip = {column, *(name.strip() for name in said.skip.split(","))}
    columns = [name for name in rows[0] if name not in skip and all(name in row for row in rows)]
    failed = [row[column] == bad for row in rows]
    found = check(rows, columns, failed)
    if found is None:
        print(f"{sum(failed)} of {len(rows)} failed: nothing to compare.")
        return 2
    number, names, hit, size = found
    print(f"{sum(failed)} of {len(rows)} failed. The worst group is {' + '.join(f'{a}={b}' for a, b in names)}: {hit} of {size}.")
    print(f"In {number} of {MIXES} random mixes some group looks at least as bad.")
    print("Chance alone seldom does this: worth a closer look, and no proof of a cause." if number < ALARM else "Chance alone does this easily: no rule yet.")
    return 0 if number < ALARM else 1


if __name__ == "__main__":
    sys.exit(main())
