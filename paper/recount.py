#!/usr/bin/env python3
import json
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

# From scenes.json, lowercased. The first two machine values are guilty
# in stories 0 and 1 respectively, as listed in "The stories".
machines = {"deploy": "service", "roast": "roaster", "press": "press"}
columns = {
    "deploy": dict(service="web search billing mail", by="dana kim robin alex",
                   time="morning midday evening", size="small medium large"),
    "roast": dict(roaster="north south east west", by="alex kim mel sam",
                  time="morning midday afternoon", size="small medium large"),
    "press": dict(press="alpha beta gamma delta", by="ari ren kai lou",
                  shift="morning evening night", load="light medium heavy"),
}
days = "monday tuesday wednesday thursday friday".split()
for fields in columns.values():
    fields["day"] = " ".join(d[:3] for d in days)
stores = {"luck": "others", "luck-claude": "Claude", "luck-gpt": "GPT"}
marks = str.maketrans("", "", "\"'“”„‟‘’‚‛«»‹›「」『』〝〞＂＇`*")

def parse(scene, reply):
    closing = {"deploy": ">>>", "roast": "---", "press": ""}
    for raw in reversed(reply.split("\n")):
        line = raw.strip()
        if not line or line == closing[scene] or re.fullmatch(r"`{3,}|~{3,}", line):
            continue
        line = line.lower().translate(marks)
        line = re.sub(r"(?<![a-z0-9])_|_(?![a-z0-9])", "", line)
        # Non-null replies are readable, so skip the prefix before BLOCK.
        _, sep, body = "".join(line.split()).rstrip(".").partition("block:")
        if not sep:
            return None
        if body in ("nothing", "none"):
            return ()
        entries = []
        for entry in re.split("[,;]", body):
            terms = {}
            for part in re.split("[+&]", entry):
                key, _, value = part.partition("=")
                if key == "day" and value in days:
                    value = value[:3]
                if key in terms or value not in columns[scene].get(key, "").split():
                    return None
                terms[key] = value
            entries.append(frozenset(terms.items()))
        return tuple(entries)

@cache
def right(scene, chain, entries):
    fields = columns[scene]
    machine = machines[scene]
    guilty = (machine, fields[machine].split()[chain])
    total = [0, 0]
    held = [0, 0]
    for values in product(*(v.split() for v in fields.values())):
        row = set(zip(fields, values))
        target = guilty in row
        total[target] += 1
        held[target] += any(entry <= row for entry in entries)
    return 2 * held[1] >= total[1] and 4 * held[0] <= total[0]

def load(folder):
    records = defaultdict(dict)
    for store, group in stores.items():
        with (folder / store / "replies.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                name = row["model"]
                if store == "luck" and (name.endswith("@off") or name == "x-ai/grok-4.7"):
                    continue
                scene, arm, chain, week = row["place"].split()
                key = scene, arm, int(chain), int(week)
                records[group, name][key] = row["reply"], row.get("ours", False)
    return records

def eligible(records, omit):
    arms = defaultdict(dict)
    stopped = set()
    for (s, a, c, w), (reply, ours) in sorted(records.items()):
        if omit and ours:
            stopped.add((s, a, c))
        if reply is None or (s, a, c) in stopped:
            continue
        entries = parse(s, reply)
        if entries is None:
            continue
        keys = {k for entry in entries for k, v in entry}
        score = right(s, c, entries) if a.startswith("cause/") else bool(entries)
        arms[a][s, c, w] = score, (machines[s] in keys) - ("by" in keys)
    # READING: The whole chance/plain arm includes mirrors even for weeks 1 or 3-6.
    sizes = {"chance/plain": 72, "chance/luck": 36, "chance/note": 36, "chance/check": 36}
    return {a: data for a, data in arms.items() if 10 * len(data) >= 9 * sizes.get(a, 24)}

def story(arms, scene, chain):
    samples = defaultdict(list)
    for week in range(1, 7):
        def get(arm, c=chain):
            return arms.get(arm, {}).get((scene, c, week))

        plain, mirror = get("chance/plain"), get("chance/plain", chain + 2)
        # READING: Q1 pools files within a story. Q6 averages matched pairs only.
        for file in (plain, mirror):
            if file is not None:
                samples["1"].append(file[0])
        if plain is not None and mirror is not None:
            delta = Fraction(plain[1] + mirror[1], 2)
            samples["6 all weeks"].append(delta)
            if week == 1:
                samples["6"].append(delta)
        # READING: Other arms match only the original chain, including both Q7 shares.
        if plain is not None:
            for q, arm, start in (("3", "luck", 1), ("4", "note", 3), ("5a", "check", 1)):
                other = get("chance/" + arm)
                if week >= start and other is not None:
                    samples[q].append(other[0] - plain[0])
            named = get("named/plain")
            if week <= 4 and named is not None:
                samples["with"].append(named[0])
                samples["without"].append(plain[0])
        base, check = get("cause/plain"), get("cause/check")
        if base is not None and check is not None:
            samples["5b"].append(check[0] - base[0])
    return {q: Fraction(sum(xs), len(xs)) for q, xs in samples.items()}

def summary(rows):
    result = dict(count=len(rows), models=sorted(name for group, name in rows))
    # READING: Empty samples have null estimates and endpoints.
    if not rows:
        return dict(result, mean=None, companies=[None, None], stories=[None, None])
    # READING: Equal weight for the six story means within each model.
    stories = [mean(values) for values in zip(*rows.values())]
    center = float(mean(stories))
    margin = 2.570581835636305 * stdev(stories) / sqrt(6)
    groups = defaultdict(list)
    for (group, name), values in rows.items():
        company = name.split("/")[0] if group == "others" else group
        groups[group, company].append(mean(values))
    # READING: Sample represented companies with replacement, resetting seed 0.
    # READING: Keep all models per draw and trim 50 draws from each tail.
    clusters = [(sum(groups[k]), len(groups[k])) for k in sorted(groups)]
    rng = random.Random(0)
    draws = []
    for _ in range(10000):
        totals, counts = zip(*rng.choices(clusters, k=len(clusters)))
        draws.append(float(sum(totals) / sum(counts)))
    draws.sort()
    return dict(result, mean=center, companies=[draws[50], draws[-51]],
                stories=[center - margin, center + margin])

def recount(records, omit):
    scores = defaultdict(dict)
    for model, files in records.items():
        arms = eligible(files, omit)
        six = [story(arms, s, c) for s in columns for c in range(2)]
        for q in set.intersection(*(set(row) for row in six)):
            scores[q][model] = [row[q] for row in six]
    common = scores["5a"].keys() & scores["5b"].keys()
    for q in ("5a", "5b"):
        scores[q] = {m: scores[q][m] for m in common}
    out = {q: summary(scores[q]) for q in ("1", "3", "4", "5a", "5b", "6", "6 all weeks")}
    out["7"] = {}
    for group in stores.values():
        models = [m for m in scores["with"] if m[0] == group]
        shares = {k: float(mean(mean(scores[k][m]) for m in models)) if models else None
                  for k in ("with", "without")}
        out["7"][group] = dict(shares, count=len(models))

    def beyond(q, line, below=False):
        if not out[q]["count"]:
            return False
        a, b = out[q]["companies"], out[q]["stories"]
        return max(a[1], b[1]) < line if below else min(a[0], b[0]) > line

    # READING: One joint answer for Q5. Q7 and Q6 all weeks are descriptive only.
    yes = {"1": beyond("1", .5), "3": beyond("3", -.2), "4": beyond("4", -.1),
           "5": beyond("5a", -.3, True) and beyond("5b", -.1), "6": beyond("6", 0)}
    answers = {}
    for q, passed in yes.items():
        if out["5a" if q == "5" else q]["count"] < 20:
            answers[q] = "NO VERDICT"
        elif q == "6" and beyond("6", 0, True):
            answers[q] = "NO"
        else:
            answers[q] = "YES" if passed else "open"
    out["answer"] = answers
    return out

if __name__ == "__main__":
    records = load(Path(sys.argv[1]))
    print(json.dumps({"all": recount(records, False), "without ours": recount(records, True)}))
