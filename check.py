#!/usr/bin/env python3
"""Checks what can be checked here without a network and without a key.

    python3 check.py            digests, frozen files, the check of the example, the numbers on the first page: a few seconds
    python3 check.py --tests    and all tests; needs pytest and certifi, takes a few minutes

Ends with 0 if everything holds. Python 3.12 or later (chance_check.py alone works from 3.9 on).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
AWAY = (".git", ".venv", "__pycache__", ".pytest_cache", "paper/build", "experiment/oddities")
LOOSE = ("MANIFEST.sha256", "paper/build.log", "paper/generated/which", "experiment/luck-frozen.txt")
said = []


def tell(holds: bool, what: str, more: list[str] | None = None) -> None:
    print(("holds   " if holds else "BROKEN  ") + what)
    for line in [] if holds else (more or [])[:20]:
        print(f"        {line}")
    said.append(holds)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def listed(path: Path) -> dict[str, str]:
    return {name: value for value, name in (line.split("  ", 1) for line in path.read_text(encoding="utf-8").splitlines() if line)}


def files() -> set[str]:
    out = set()
    for folder, below, names in os.walk(HERE):
        at = Path(folder).relative_to(HERE)
        below[:] = [name for name in below if name not in AWAY and (at / name).as_posix() not in AWAY]
        out |= {(at / name).as_posix() for name in names if not name.endswith(".pyc") and name != ".DS_Store"}
    return out - set(LOOSE)


def manifest() -> None:
    want, there = listed(HERE / "MANIFEST.sha256"), files()
    wrong = [f"changed: {name}" for name in sorted(want.keys() & there) if digest(HERE / name) != want[name]]
    wrong += [f"gone: {name}" for name in sorted(want.keys() - there)] + [f"not in the list: {name}" for name in sorted(there - want.keys())]
    tell(not wrong, f"{len(want)} files are the ones that MANIFEST.sha256 lists", wrong)


def frozen() -> None:
    """The three sets of digests that were taken before replies were counted, against what lies here."""
    known = set(re.findall(r"^\| `([^`]+)` \| changed", (HERE / "experiment/CHANGED.md").read_text(encoding="utf-8"), re.M))
    for name, folder, digests in (("the version that counts", "experiment", "FROZEN"), ("the third version, the way to the GPT models", "experiment", "FROZEN-THIRD"), ("the first version", "experiment/review-3/first-version", "FROZEN")):
        want = listed(HERE / folder / f"{digests}.sha256")
        there = {one: HERE / folder / one if (HERE / folder / one).exists() else HERE / "experiment" / one for one in want}  # what did not change lies only once
        there |= {one: HERE / "experiment/FROZEN.sha256" for one in want if one == "luck-frozen.txt"}  # its name in the study
        same = [one for one, path in there.items() if path.exists() and digest(path) == want[one]]
        wrong = [one for one in want if one not in same and one not in known]
        tell(not wrong, f"{len(same)} of {len(want)} files of {name} lie here as they were frozen, {len(want) - len(same)} are listed in experiment/CHANGED.md", [f"not as frozen: {one}" for one in wrong])


def example() -> None:
    done = subprocess.run([sys.executable, "chance_check.py", "examples/roastery-week-1.csv", "result=BURNT", "--skip", "no"], cwd=HERE, capture_output=True, text=True, check=False)
    page = (HERE / "README.md").read_text(encoding="utf-8")
    tell(done.returncode == 1 and done.stdout.strip() in page, "chance_check.py says what the first page says it says", [done.stdout, done.stderr])
    sys.path.insert(0, str(HERE / "experiment"))
    import luck  # noqa: PLC0415 - only now, so that the digests are looked at even if it cannot be loaded

    for name, line in (("try-it.txt", "plain"), ("try-it-with-the-check.txt", "check")):
        text = luck.request("roast", f"chance/{line}", 0, 1, "BLOCK: nothing")
        tell((HERE / name).read_text(encoding="utf-8") == text + "\n", f"{name} is a request that the models got")


def first_page() -> None:
    """The points and the table on the first page, worked out anew from paper/numbers/numbers.json."""
    sys.path.insert(0, str(HERE / "paper"))
    import first_page as page  # noqa: PLC0415
    import paper_tex  # noqa: PLC0415

    paper_tex.N.clear()
    paper_tex.N.update(json.loads((HERE / "paper/numbers/numbers.json").read_text(encoding="utf-8")))
    text = (HERE / "README.md").read_text(encoding="utf-8")
    wrong = [f"not on the page as the numbers say: {key}" for key, words in page.parts().items() if words and words not in text]
    tell(not wrong, "the numbers on the first page are those of paper/numbers/numbers.json", wrong)
    tell(paper_tex.N["invented"] == ("INVENTED" in text), "the first page says whether its numbers are invented")


def tests() -> None:
    """One after the other: each of them changes the programs while it runs. test_luck.py was frozen before there was a third version, and one of its tests wants no other program of
    this test beside the frozen ones; so it runs in a copy of the folder without the files of the third version."""
    with tempfile.TemporaryDirectory() as room:
        shutil.copytree(HERE / "experiment", Path(room) / "experiment", ignore=shutil.ignore_patterns("*third*", "__pycache__", "oddities"))
        for name, at in (("experiment/test_luck.py", Path(room)), ("experiment/test_luck_third.py", HERE), ("paper/test_paper.py", HERE)):
            done = subprocess.run([sys.executable, "-B", "-m", "pytest", name], cwd=at, capture_output=True, text=True, check=False, env={name: value for name, value in os.environ.items() if name != "PYTHONSAFEPATH"})
            lines = done.stdout.strip().splitlines() or [done.stderr[-600:]]
            tell(not done.returncode, f"{name}: {lines[-1]}", lines[-20:-1])


def main() -> int:
    if sys.version_info < (3, 12):
        print("This needs Python 3.12 or later. chance_check.py alone works from 3.9 on.")
        return 2
    sys.dont_write_bytecode = True
    for step in (manifest, frozen, example, first_page, *([tests] if "--tests" in sys.argv[1:] else [])):
        step()
    print("everything holds" if all(said) else "something does not hold")
    return 0 if all(said) else 1


if __name__ == "__main__":
    raise SystemExit(main())
