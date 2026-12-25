"""The second program against the frozen one, on invented stores with gaps, unreadable replies, our own line, fences and odd spellings of the last line."""
import json, math, random, subprocess, sys, tempfile
from pathlib import Path
sys.path[:0] = ["/tmp/next/p/out/paper", "/tmp/next/p/out/close-look"]
import luck as l, oddities as o

def dress(draw, text):
    """The same file in another dress that the grammar passes over."""
    head, _, last = text.rpartition("\n")
    way = draw.randrange(10)
    if way == 0: last = f"**{last}**"
    if way == 1: last = f"- `{last}`"
    if way == 2: last = last.replace("BLOCK:", "block :").upper() + "."
    if way == 3: last = last.replace("day=Mon", "day=Monday").replace("day=Thu", "day=Thursday").replace(", ", " ; ")
    if way == 4: last = last.replace("=", " = ").replace("+", " & ")
    text = f"{head}\n{last}" if head else last
    if way == 5: text = f"```\n{text}\n```"
    if way == 6: text = text + "\n\n"
    if way == 7: last = "_" + last + "_"
    return text

def store(room, seed, gaps):
    draw = random.Random(seed)
    for name, models in (("luck", [*l.PAID, "z-ai/glm-5@off"]), ("luck-claude", list(l.CLAUDE)), ("luck-gpt", list(l.GPT))):
        (room / "oddities" / name).mkdir(parents=True)
        with (room / "oddities" / name / "replies.jsonl").open("w", encoding="utf-8") as out:
            for model in models:
                taste, thin = draw.gauss(0, 0.2), draw.random() < 0.3
                for _, scene, arm, chain in l.chains([model]):
                    there = l.columns(scene, chain)
                    place, bad = l.guilty(scene, chain)
                    for k in range(1, l.PLAN[arm][1] + 1):
                        if draw.random() < (gaps * 3 if thin else gaps / 3):
                            if draw.random() < 0.5:
                                out.write(json.dumps({"model": model, "place": f"{scene} {arm} {chain} {k}", "reply": None, "said": "no", "unreadable": 3}) + "\n")
                            break  # the chain ends
                        rules = []
                        if draw.random() < 0.55 + taste:
                            for _ in range(draw.choice((1, 1, 1, 2, 3))):
                                names = draw.sample(list(there), draw.choice((1, 1, 2)))
                                rules.append(tuple(sorted((name, draw.choice(there[name])) for name in names)))
                        if arm.startswith("cause") and draw.random() < 0.6:
                            rules = [((place, bad),), *rules[:1]]
                        text = dress(draw, f"- a rule\nBLOCK: {l.written(sorted(set(rules)))}")
                        assert l.blocks(scene, text) is not None, text
                        row = {"model": model, "place": f"{scene} {arm} {chain} {k}", "reply": text}
                        if draw.random() < 0.1:  # an earlier word for the same place
                            out.write(json.dumps(row | {"reply": None, "said": "x", "unreadable": 1}) + "\n")
                        if scene in l.AROUND and draw.random() < 0.02:
                            row |= {"ours": True}
                        out.write(json.dumps(row, ensure_ascii=False) + "\n")

worst, seen = 0.0, {}
for seed, gaps in enumerate((0.0, 0.002, 0.005, 0.01, 0.02, 0.05)):
    with tempfile.TemporaryDirectory() as room:
        room = Path(room)
        store(room, seed, gaps)
        o.HERE = room
        said = json.loads(subprocess.run([sys.executable, "-B", "/tmp/next/p/out/paper/recount.py", str(room / "oddities")], capture_output=True, text=True, check=True).stdout)
        ones = l.main_files()
        for name, mine in (("all", ones), ("without ours", l.untouched(ones))):
            found = l.questions(mine, {}, set(), whole=None)
            pairs = {"1": found[0][1][0][1], "3": found[2][1][0][1], "4": found[3][1][0][1], "5a": found[4][1][0][1], "5b": found[4][1][1][1], "6": found[5][1][0][1], "6 all weeks": found[5][1][1][1]}
            for key, one in pairs.items():
                other = said[name][key]
                assert sorted(one.models) == other["models"] and one.count == other["count"], (seed, name, key, one.count, other["count"], set(one.models) ^ set(other["models"]))
                if one.count:
                    assert math.isclose(one.middle, other["mean"], abs_tol=1e-9), (seed, name, key, one.middle, other["mean"])
                    assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(one.stories, other["stories"])), (seed, name, key, one.stories, other["stories"])
                    worst = max(worst, *(abs(a - b) for a, b in zip(one.companies, other["companies"])))
            answers = {str(at): l.answer(*one) for at, one in enumerate(found, 1) if at != 2}
            short = {at: "NO VERDICT" if a.startswith("NO VERDICT") else "NO" if a.startswith("NO,") else a for at, a in answers.items()}
            seen[seed, name] = {at: (short[at], said[name]["answer"][at]) for at in short}
            print(seed, gaps, name, len(mine), "files;", {key: one.count for key, one in pairs.items()}, {at: pair for at, pair in seen[seed, name].items() if pair[0] != pair[1]} or "answers agree")
print("largest difference of an end of the interval over companies:", round(100 * worst, 2), "points")
